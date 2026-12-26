# Repository security

What the repository does on its own, and what the owner has to turn on in GitHub. The state below
was read on 2026-12-26. Nothing here has been changed on GitHub.

## Workflows

| Workflow | Purpose | Runs on |
|---|---|---|
| `site-checks.yml` | Checks the website and the compiled documentation on every push | GitHub-hosted |
| `ccie-sp-change-pipeline.yml` | Checks the change data and renders the configurations | GitHub-hosted |
| `ccie-sp-lab-ci.yml` | Builds and checks the lab facts | GitHub-hosted |
| `ccie-sp-lab-operations.yml` | Lab and production stages. Reference only, disabled | Self-hosted, none registered |
| `deploy-pages.yml` | Former GitHub Pages deployment. Disabled on GitHub | GitHub-hosted |

Actions are pinned by commit SHA, tokens are read-only, and checkouts do not keep the token.

## Self-hosted runners

This repository is public, so do not register a self-hosted runner in it. GitHub gives the same
advice in its
[secure use reference](https://docs.github.com/en/actions/reference/security/secure-use).

Every job in `ccie-sp-lab-operations.yml` is skipped unless the repository variable
`CCIE_SP_RUNNERS_ENABLED` is `true`. Leave that variable undefined. It prevents accidental runs, but
it is not an access control: anyone with write access can edit the workflow. The real protection is
having no runner registered.

To work on the lab, run the same playbooks from the automation host. If the stages ever need to run
from GitHub, move them to a private repository with an ephemeral runner.

## Settings to turn on

All of these are under **Settings** in the repository.

1. **Secret scanning.** Under "Security and quality", open **Advanced Security**. Next to "Secret
   Protection", select **Enable** and confirm.
2. **Push protection.** On the same page, in the "Secret Protection" section, select **Enable** next
   to "Push protection".
3. **Dependabot.** On the same page, enable **Dependabot alerts** and then **Dependabot security
   updates**. Monthly version updates come from `.github/dependabot.yml` and start once that file is
   on `main`.
4. **Protect `main`.** Open **Rulesets**, then **New ruleset** and **New branch ruleset**.
   - Enforcement status: Active. Target: the default branch.
   - Select **Restrict deletions** and **Block force pushes**. Leave the bypass list empty.
   - Requiring a pull request is optional for a single maintainer. If you require status checks, use
     only **Site**, from Site Checks. Do not make the CCIE SP workflows required checks: they only run when lab files change, so other pull requests would wait forever.
5. **Production environment.** Open **Environments**, then **Production**. Add yourself under
   **Required reviewers**. Without a reviewer, the approval named in the workflow does not exist.
6. **Actions (optional).** Under **Actions**, then **General**, require actions to be pinned to a
   full-length commit SHA.

7. **Repository details.** On the main page, open the settings of **About**:
   - Website: `https://danielfonque.com/`. The current value is the former GitHub Pages address.
   - Suggested description: "Source of danielfonque.com: Service Provider engineering projects,
     multivendor labs, network automation and technical blog."

To check the result, open **Advanced Security** and **Rulesets** again and confirm each item shows as
enabled.

## Dependencies

- Documentation tools are fully pinned in `docs/multicarrier-isp/requirements.txt`. After updating
  them, rebuild with `integrate_site.py` and refresh the CSP hashes with `check_csp.py --write`.
- The CCIE SP lab has three files: `requirements-validate.txt` for public validation,
  `requirements.txt` for Ansible and `requirements-pyats.txt` for pyATS.
- `ansible-core` stays on 2.21, which is
  [maintained until November 2027](https://docs.ansible.com/ansible/latest/reference_appendices/release_and_maintenance.html).
  Version 2.22 needs Python 3.13. The playbooks have not been run with 2.21 yet: test them in the
  lab first.
- `setuptools` is held at 79.0.1 because pyATS 26.11 requires a version below 80. Its known
  advisories, [GHSA-h35f-9h28-mq5c](https://osv.dev/vulnerability/GHSA-h35f-9h28-mq5c) (moderate) and
  [GHSA-xmj3-9gf7-h52w](https://osv.dev/vulnerability/GHSA-xmj3-9gf7-h52w) (low), affect building
  packages on macOS and installing legacy packages on Windows. pyATS runs on Linux here. Public
  validation does not install it.
