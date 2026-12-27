---
title: Lab Infrastructure & Deployment
description: Virtualization, Linux, Docker, Containerlab, router images, inventory, deployment and validation of the Multicarrier ISP lab.
---

# Lab Infrastructure & Deployment

The complete network runs in one Linux virtual machine. Docker runs each router as a container, Containerlab connects them, and an inventory file defines what has to exist.

| Layer | Component | Responsibility |
|---|---|---|
| Virtualization | VMware Workstation | Dedicates CPU, memory and disk to the lab |
| Operating system | Linux | Kernel, network namespaces and resource limits |
| Container runtime | Docker | Images and container lifecycle |
| Orchestration | Containerlab | Topology, virtual links and management network |
| Network | cRPD, XRd, IOL | Routing control plane and CE routers |
| Source of truth | Inventory | Nodes, links, addressing and profiles |

## Physical Host and Virtualization

VMware Workstation hosts one virtual machine that contains all 36 nodes and their 50 links. Traffic between routers never leaves the VM, so the physical network cannot affect a test. Keeping everything in one VM also makes it simple to stop the whole environment or take a copy of it.

Memory is the resource to plan first, followed by the CPU load when many routers start at the same time. In a pilot of the previous lab release, on December 23, 2026, Docker reported about 86.8 GiB of memory available to containers and this consumption:

| Container | Memory in use | Memory limit | CPU |
|---|---:|---:|---:|
| ISP1-P1, XRd | 1,754 MiB | 2 GiB | 16.23% |
| ISP1-PE1, cRPD | 878 MiB | None | 0.62% |

This is a single sample of two idle routers without routing protocols. It shows the difference between the platforms, not the load of the full topology.

## Linux Environment

The routers share the kernel of the VM. A kernel parameter or a missing module affects every node, so the host is part of the lab configuration.

### XRd host requirements

XRd is the most demanding platform. Cisco's [XRd data sheet](https://www.cisco.com/c/en/us/products/collateral/routers/ios-xrd/ios-xrd-ds.html) lists these requirements for XRd Control Plane, and [XRdocs](https://xrdocs.io/virtual-routing/) has tutorials for preparing a host:

- Linux kernel 5.10 or newer, with the `dummy` and `nf_tables` modules.
- 4000 inotify user instances and 4000 watches for each XRd instance.

The [Containerlab guide for XRd](https://containerlab.dev/manual/kinds/xrd/) suggests 64000 for both inotify parameters. With 11 XRd nodes, Cisco's figure gives 44000, so 64000 leaves some margin.

These are vendor and project recommendations. This is how to read the values the host is using:

```bash title="Linux host"
uname -r
cat /etc/os-release
sysctl fs.inotify.max_user_instances fs.inotify.max_user_watches
lsmod | grep -E 'dummy|nf_tables'
```

And this is how to set them so that they survive a restart:

```bash title="Linux host"
printf 'fs.inotify.max_user_instances=64000\nfs.inotify.max_user_watches=64000\n' | sudo tee /etc/sysctl.d/90-xrd.conf
sudo sysctl --system
```

A file in `/etc/sysctl.d/` keeps the lab settings separate from those of the distribution. MPLS forwarding with cRPD also depends on kernel modules, as I explain in [BGP-LU Troubleshooting](lab/sapphire/bgp-lu/troubleshooting.md#case-1-mpls-was-not-enabled-in-the-crpd-namespaces).

## Docker

Docker is the container runtime. It stores the images, starts each node in its own network namespace and applies the CPU and memory limits. It does not know about the topology; that is Containerlab's job.

The installation depends on the distribution, so the reference is the [Docker Engine guide](https://docs.docker.com/engine/install/) for the one in use. To check the result:

```bash title="Linux host"
docker version
docker info
docker images
docker ps
```

`docker version` has to show both client and server. `docker info` shows the kernel, the cgroup version and the total memory, which are the values that matter for XRd.

## Containerlab

Containerlab reads a topology file and turns it into a network. For each node it starts a container from the right image, with its startup configuration and management address. For each link it creates a pair of virtual Ethernet interfaces, one in each container. A separate Docker network connects the management interfaces.

It is installed as a package or with a script, as described in the [installation guide](https://containerlab.dev/install/). To check it and list the running labs:

```bash title="Linux host"
containerlab version
sudo containerlab inspect --all
```

## Network Platforms and Images

| Platform | Version | Nodes | Used for |
|---|---|---:|---|
| Juniper cRPD | 26.2R1.7 | 16 | P, PE, RR and ASBR routers, plus one management node |
| Cisco XRd Control Plane | 24.2.11 | 11 | P, PE, RR and ASBR routers |
| Cisco IOL | 17.12.01 | 8 | CE routers |
| Linux automation node | Custom | 1 | Management and automation |

Each platform has a characteristic that affects how I work with it:

- **cRPD** is the Junos routing stack on top of the Linux network. Interfaces are Linux interfaces, named `eth1` and not `ge-0/0/0`, and forwarding is done by the kernel.
- **XRd Control Plane** is IOS XR in a container, with the same CLI and configuration model as a hardware router. It is designed for control-plane functions, and it needs the host settings described above.
- **IOL** is IOS running as a Linux process. It is light, which suits the CE role.

None of them reproduces the forwarding ASIC, buffers, QoS scheduling or scale of a hardware platform.

The Cisco and Juniper images are licensed software and are not distributed here. They have to come from each vendor under a valid entitlement.

## Inventory and Directory Structure

The lab is driven by one JSON inventory. Nothing else defines a node, a link or an address.

| Section | Contents | Used for |
|---|---|---|
| `operators` | ASN and architecture of each operator | Documentation and diagrams |
| `nodes` | Role, platform, image, ASN, management address, loopbacks and ports | Node definitions and startup configuration |
| `nodes.*.ports` | Interface, Containerlab alias, peer, link, role, IPv4 and IPv6 | Interfaces and addressing |
| `links` | Link ID, both ends, role and domain | Virtual links and the topology diagrams |
| `profiles` | List of nodes in each deployment | Topology files for each profile |
| `images` | Image and tag for each platform | Version control |

Every link has a permanent ID, from `L001` to `L050`. The same ID appears in the inventory, in the [topology](lab/topology.md) and in the link tables of each operator, so an interface can be followed from the design to a capture. All the topology diagrams on this site are generated from the inventory.

The previous release, with 22 nodes, kept this structure:

```text title="Lab project, 22-node release"
inventory.json            nodes, links, addressing and profiles
build.py                  generates topologies and startup configurations
check.py, audit.py        check the generated files
labctl                    wrapper for daily operations
validate.py               checks the running lab
pilot.clab.yml            one Containerlab topology per profile
core.clab.yml
multicarrier.clab.yml
pilot/  core/  multicarrier/    startup configuration of each node
results/                  validation output
```

## Deployment Profiles

Most work does not need all 36 nodes. A protocol test inside SAPPHIRE has no use for GARNET or EMERALD, which would only take memory and add noise. The inventory defines seven profiles, and each one includes the two management nodes.

| Profile | Nodes | Scope | Typical use |
|---|---:|---|---|
| `pilot` | 5 | One P, one PE and one CE from SAPPHIRE | Check images, startup configuration and host settings |
| `isp1` | 17 | SAPPHIRE | Unified MPLS |
| `isp2` | 12 | GARNET | Traditional MPLS |
| `isp3` | 11 | EMERALD | Segment Routing |
| `isp1-isp3` | 26 | SAPPHIRE and EMERALD | Intercarrier work over L049 and L050 |
| `isp1-isp2` | 27 | SAPPHIRE and GARNET | Intercarrier work over L047 and L048 |
| `multicarrier` | 36 | Complete topology | Transit through SAPPHIRE and end-to-end services |

A smaller profile keeps the names, interfaces and addresses of the full topology, so a configuration tested in `isp1` is valid in `multicarrier`.

## Deployment Workflow

I do not write topology files by hand. The process I built for the 22-node release generates them from the inventory and deploys in stages:

1. **Generate.** `build.py` creates one Containerlab topology per profile and a startup configuration per node, with names, addresses and SSH access.
2. **Check.** The generated files are compared with the inventory: counts, interfaces, address pairs and templates.
3. **Seal.** A SHA-256 manifest records every generated file. The launcher refuses to deploy if a file changed or if an image is not the expected one.
4. **Deploy in stages.** `pilot` first, then a larger profile, then the complete topology. Each stage has to pass validation before the next one starts.
5. **Validate.** The checks in the next section run once every node accepts SSH connections.

`labctl` groups the daily operations:

| Command | Function |
|---|---|
| `labctl deploy <profile>` | Deploys a profile through the launcher |
| `labctl validate <profile>` | Runs the validation checks on every node |
| `labctl stats <profile>` | Records container state, CPU and memory |
| `labctl backup <profile>` | Saves the running configuration of every node |
| `labctl ssh-test <profile>` | Tests SSH access from the management node |
| `labctl pause <profile> <operator>` | Freezes the containers of one operator. `unpause` resumes them |

I will update this section with the launcher of the current 36-node release.

## Initial Validation

Infrastructure comes before protocols. If a link is connected to the wrong interface, the time to find out is before IS-IS is running on it.

| Check | How | What it proves |
|---|---|---|
| Container count and state | `docker ps`, `containerlab inspect` | Every node in the profile is running |
| SSH port and banner | TCP connection to port 22 | The SSH service is listening, not that a login works |
| Authenticated SSH | Login over IPv4 and IPv6 | Credentials, management addressing and the vendor CLI |
| Software version | `show version` | The node runs the expected image |
| Identity | Hostname in the configuration | The right configuration is on the right node |
| Interfaces and addresses | Interface status compared with the inventory | The configuration matches the design |
| Links | Ping to the neighbor on each /31 and /127 | Each link reaches the right neighbor |
| Resources | `docker stats --no-stream` | CPU and memory are inside their limits |
| Restarts and OOM | `docker inspect` | No node was restarted or killed by the kernel |

The last check needs a specific query, because a container that ran out of memory can look healthy after a restart:

```bash title="Linux host"
docker inspect -f '{{.Name}} restarts={{.RestartCount}} oom={{.State.OOMKilled}} status={{.State.Status}}' $(docker ps -aq)
```

The nodes also have to agree on the MTU of each link. In the pilot of December 23, the two ends of link L001 did not match: 9500 on the cRPD side and 9000 on the XRd side. Small packets do not reveal it.

So far, the IS-IS work confirms authenticated CLI access to nine SAPPHIRE routers. The checks across the whole 36-node release, covering versions, links, resources and restarts, still have to be completed and documented.

## Operational Lifecycle

| Stage | Practice |
|---|---|
| Deploy | Remove the previous profile first. Profiles share the management network and cannot run together |
| Inspect | `containerlab inspect` for nodes and addresses, `labctl stats` for consumption |
| Health check | Run `labctl validate` after each deployment and before a new test |
| Save | `commit` on IOS XR and Junos, `write memory` on IOL. Then `labctl backup` for a copy outside the containers |
| Pause | `labctl pause` stops the CPU load of an operator, but its memory stays allocated |
| Shut down | `containerlab destroy` with the topology file. Without `--cleanup`, the lab directory is kept |
| Recover | Redeploy the profile and restore from the last backup |

Two details matter for recovery. In the 22-node release, Containerlab applied the cRPD interface addresses with Linux commands when it created the container, so restarting that container directly with Docker does not restore them. And the backups are CLI transcripts that can contain sensitive data: they are private and need a review before being restored.
