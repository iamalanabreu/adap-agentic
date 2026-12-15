# platform/repositories/

What carries out a merged repository request ([ADR-0012](../../docs/adr/0012-repository-request-and-automation.md)).
The agent only proposes `requests/repositories/<team>/<name>.yaml` in the draft GitOps pull request;
after a human merges it, this workflow creates the repository. There is no portal and no form: the
merged file is the only input.

- **In:** `workflow.yaml` (copied into the GitOps repository), `create.py` (what it runs, from ADAP's
  checkout at a pinned commit, validating with the same `contracts/repository-request.schema.json`
  the agent's guard uses), `requirements.txt` (pinned, the same versions as ADAP's) and
  `templates/` (two generic template repositories, `domain-api` and `worker`, that `read_template`
  answers from when no organization is configured).
- **Out:** deleting, renaming or changing a repository ADAP did not create; public or internal
  repositories; secrets of the new repository (the template or the organization's rulesets carry
  those).

## What a run does, per request file added or changed

1. Validates it against the contract, and checks that its path is
   `requests/repositories/<metadata.namespace>/<metadata.name>.yaml`.
2. Checks that `<org>/<ADAP_TEMPLATE_PREFIX><spec.template>` exists and is a template repository.
3. Checks that the team `<ADAP_TEAM_PREFIX><metadata.namespace>` exists in the organization.
4. If `<org>/<metadata.name>` exists with the topics `adap` and `team-<namespace>` **and** was
   generated from the requested template, ADAP created it: it only gives the team access again.
   Topics alone prove little, since any admin of a repository can set them; the template narrows
   that, but a member who generates the same name from the same template and copies the topics
   still passes (see D20 in `docs/debt.md`). A repository with the topics but another template
   fails with both templates named: changing a repository's template is not a request. Any other
   existing repository is a collision: the run fails and changes nothing.
5. Otherwise it creates the repository from the template, **private**, sets the topics `adap` and
   `team-<namespace>`, then gives the team `push`.

The organization is the GitOps repository's owner. A failed request fails the run, with a table in
the run summary saying which file and which repository to look at. A deleted request file
changes nothing. A renamed file is read as a new one: a plain move fails on its path, and a file
with a new name asks for a new repository; the old one is never renamed or deleted. When the
push's previous commit is not in the clone (a force-push), every request file is read again, as
in a manual run: a request already carried out is never created twice, but its team gets `push`
again, which undoes access someone removed or changed by hand.

## Install (whoever operates the platform, once per organization)

1. **Create a GitHub App** owned by the organization, with no webhook and these permissions only:

   | Permission | Level | For |
   | --- | --- | --- |
   | Repository creation (organization) | write | creating from the template |
   | Administration (repository) | write | creating, topics, team access |
   | Contents (repository) | read | creating, reading the template |
   | Members (organization) | read | team lookup and team access |
   | Metadata (repository) | read | existence checks |

   The workflow does not narrow the token with `permission-*` inputs: `create-github-app-token`
   has no input for repository creation, so the token carries exactly what the App was given.
   The App writes no commit status: the outcome of each request is recorded by the workflow's own
   token (`statuses: write` in `workflow.yaml`), one commit status per request on the GitOps
   repository only, with the context `adap/repository/<name>`.
2. **Install the App** on the organization, on all repositories (it creates new ones).
3. In the GitOps repository, **create the environment `adap-repositories`** with deployment branches
   limited to the base branch, so only a merged change can use the key.
4. In that environment, **set the secret** `ADAP_APP_PRIVATE_KEY` (the App's private key) and the
   **variables**:
   - `ADAP_APP_CLIENT_ID`: the App's client id;
   - `ADAP_REF`: the full ADAP commit SHA to run (update it to update the automation);
   - `ADAP_TEMPLATE_PREFIX` (optional, default `template-`, also when set but empty; the agent's
     `read_template` reads it the same way) and `ADAP_TEAM_PREFIX` (optional,
     default empty, so the GitHub team slug is the team name in the identity token, ADR-0007);
   - `ADAP_REPOSITORY` (optional): your fork of ADAP, if you run one.
5. **Copy `workflow.yaml`** to `.github/workflows/adap-repositories.yaml` in the GitOps repository.
   Change `branches: [main]` if the base branch has another name.
6. **Keep Argo CD on `instances/`**: the Application's path must not include `requests/`, which is
   not a Kubernetes manifest.
7. **Review like `instances/`**: give `requests/repositories/<team>/` the same CODEOWNERS entry as
   `instances/<team>/`.
8. **Templates:** each kind of code is a repository named `<prefix><kind>` in the same organization,
   marked as template, with a description the agent reads. The agent reads them with a separate
   read-only token (`ADAP_TEMPLATE_ORG`, `ADAP_TEMPLATE_TOKEN`: Contents and Metadata read).
9. **Reading the outcome:** the agent's `GITOPS_TOKEN` also needs "Commit statuses: read" on the
   GitOps repository, so `request_status` can say whether a merged request was carried out.

## Check

`pytest -q tests/test_repositories_automation.py` runs `create.py` against a fake GitHub (every
outcome, the file selection and the workflow's trigger, environment, permissions and pins).
A run in a real organization is in [docs/e2e.md](../../docs/e2e.md).
