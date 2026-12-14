# platform/follow-up/

What the platform's operator sets so the agent can say where a request is and why it is not ready
(the `request_status` tool). The tool only reads. It looks at three layers: the pull request and
the commit statuses on the GitOps repository, what the hub's Argo CD did with the merged files,
and the live object's own conditions, which Argo CD serves.

- **In:**
  - a read-only Argo CD account for the agent, and the two variables that point at it;
  - the GitHub permission the agent's `GITOPS_TOKEN` needs to read commit statuses;
  - the steps below.
- **Out:**
  - installing Argo CD;
  - any cluster credential: the agent holds none and never writes to Argo CD or to GitHub;
  - the commit status itself, which the repository automation writes
    ([platform/repositories/README.md](../repositories/README.md)).

## Install (once, in the hub)

1. **A local account that can only read Applications.** One token has to read the Applications of
   more than one Argo CD project (for example the `workloads` project of
   [`platform/workloads/applicationset.yaml`](../workloads/applicationset.yaml), and your own
   project for `instances/`). A project role's policy must be scoped to its own project, so use a
   local account and `argocd-rbac-cm` instead ([user management](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/),
   [RBAC](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/)).

   In `argocd-cm`:

   ```yaml
   accounts.adap-reader: apiKey
   ```

   In `argocd-rbac-cm`, one line per project that holds ADAP's Applications, and no other line
   for this account. The account also gets whatever your `policy.default` grants every account: if
   it is not empty (for example `role:readonly`), the token reads more than these lines say. The
   local check below used `policy.default: ""`.

   ```csv
   p, adap-reader, applications, get, workloads/*, allow
   ```

   Then generate the token. Argo CD shows it once; `--expires-in` is optional:

   ```bash
   argocd account generate-token --account adap-reader
   ```

   If all of ADAP's Applications are in one project, a project role is the documented
   alternative: `p, proj:my-project:read-only, applications, get, my-project/*, allow` and
   `argocd proj role create-token my-project read-only`
   ([projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/), "Project Roles").
   Not tried here.

2. **Give the agent the address and the token**, in AgentOS's environment (names in
   [`example.env`](../../example.env)), as a secret, never in git:

   ```text
   ARGOCD_URL=https://argocd.example.com
   ARGOCD_TOKEN=<the token from step 1>
   ```

3. **GitHub.** The agent's `GITOPS_TOKEN` needs "Commit statuses: read" on the GitOps repository,
   on top of what it has. Nothing is added to the GitHub App: the repository automation writes
   each request's status with the workflow's own token (`statuses: write` in
   [`workflow.yaml`](../repositories/workflow.yaml)).

## Validate

Checked locally against Argo CD v3.6.6 run as processes (repo server, application controller and
API server) over a local Kubernetes API server, with an account set up as in step 1. Not checked
in a real hub.

- With the token: listing Applications and reading one answer 200, and so does reading a live
  object that is part of an Application's tree
  (`GET /api/v1/applications/{name}/resource`).
- With the same token: a sync, a delete and a resource patch answer 403.
- With the same token, a read outside these lines shows nothing: `GET /api/v1/projects` answers
  200 with no items.
- An object outside the Application's tree answers 400, so the agent reads the instance's own
  `status` (its conditions), which is all Argo CD serves for it.

In your hub, repeat the three sides: a `GET` of an Application answers 200, a `POST` to its
`/sync` answers 403, and `GET /api/v1/projects` lists no project (with a `policy.default` that is
not empty it lists some: the token reads more than step 1 grants). Then ask the agent for the
status of a merged request.

## Rollback

- Unset `ARGOCD_URL` and `ARGOCD_TOKEN`. The tool answers the proposal layer and the repository
  automation's status, and the delivery and readiness layers come back as
  `{"configured": false}`.
- To revoke the access, delete the token
  (`argocd account delete-token --account adap-reader <token id>`,
  [command reference](https://argo-cd.readthedocs.io/en/stable/user-guide/commands/argocd_account_delete-token/))
  or remove the `accounts.adap-reader` entry and its policy line.
