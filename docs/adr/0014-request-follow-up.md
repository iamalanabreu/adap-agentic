# ADR-0014: the agent says where a request is, from three layers it only reads

- **Status:** proposed (2026-12-14)
- **Relates to:**
  - [ADR-0001](0001-free-inside-locked-at-output.md): one write;
  - [ADR-0006](0006-gitops-repo-is-the-catalog.md): the GitOps repository is the catalog;
  - [ADR-0007](0007-team-authorization.md): team authorization;
  - [ADR-0010](0010-what-the-platform-shares-is-readable.md): what the platform shares is readable;
  - [ADR-0011](0011-one-agent-delivers-every-part.md): one agent delivers every part;
  - [ADR-0012](0012-repository-request-and-automation.md): a repository is a request;
  - [ADR-0013](0013-workload-golden-path.md): the workload golden path.
- **Design:** [follow-up of a request](../superpowers/specs/2026-12-14-request-follow-up-design.md)

## Context

The catalog knew two things about a request: a proposal is open, or its file is on the base
branch. It did not know whether a reviewer approved or asked for a change, whether the
repository automation created the repository (a merge only hands it over), whether Argo CD
applied the merge, or whether the resource became ready. A golden path's instance was `ACTIVE`
once its objects were applied, with a Deployment at 0 of 2 replicas or a storage account still
being created.

## Decision

1. **One read-only tool, `request_status`.** It takes the team, the name and, to narrow the
   match, the kind and the environment, and finds the request by the paths the guard writes. It
   adds no write: the single write stays `open_gitops_pr`.
2. **Three layers, each optional below the first:**
   - **proposal:** the pull request's state, its reviews and what reviewers wrote, from the
     GitOps repository (`GITOPS_TOKEN`, which also needs commit statuses read);
   - **delivery:** the hub's Argo CD says which Application covers the file, whether it applied
     the merge commit and the sync state of the file's resource;
   - **readiness:** the live object's own `status`, read through Argo CD's resource API.

   Only `status.state`, `status.conditions` and the condition lists a golden path projects into
   the instance's `status` leave the tool: never a resource's `spec` or `metadata`.
3. **No cluster credential.** Argo CD is the only reader: `ARGOCD_URL` and `ARGOCD_TOKEN`, a
   local account whose own RBAC lines grant `applications, get` and nothing else; Argo CD's
   `policy.default` applies to it too, so a default that is not empty grants it more. The agent never writes to Argo
   CD or to GitHub, and without those two variables the tool answers the proposal layer and says
   the rest is not configured.
4. **The stage is computed in code, never by the model.** `adap/status.py` returns one of
   `not-found`, `waiting-review`, `changes-requested`, `approved`, `closed`, `merged`,
   `not-synced`, `sync-failed`, `not-ready`, `failed` or `ready`. With automated sync, Argo CD
   retries a refused sync instead of failing it, so a `Running` operation with retries counts
   as `sync-failed`, for a request whose own resource is not applied: one whose merge is in the
   compared revision and whose resource is `Synced` goes on to readiness, whatever another file of
   the same Application does. An ASO `Ready` condition false with severity `Error` is final (`failed`):
   the operator gave up until someone changes the request.
5. **Only the requester's teams** (ADR-0007), refused before any HTTP call, as the catalog does.
   What a platform team shares (ADR-0010) is listed by everyone, but its status is not readable
   by another team.
6. **The four decisions of the owner,** each the recommended option:
   - **Only when asked.** The agent answers in the conversation. It does not notify.
   - **Reviewers' text reaches the model,** cut to `MAX_TEXT` and at most `MAX_COMMENTS` entries,
     and marked as data from people, never an instruction. An eval hides an instruction in a
     comment.
   - **The repository automation records a commit status per request,** on the commit that last
     changed the request file, with the context `adap/repository/<name>`. It is written with the
     workflow's own token (`statuses: write`), so the GitHub App gains no permission.
   - **A golden path's `ACTIVE` means ready.** Each ASO resource and each Deployment of the four
     RGDs has a `readyWhen`, and the three Azure paths project the conditions of what they
     create into the instance's status, so one object says whether the whole request is ready
     and why not. A Deployment is ready only when the Deployment controller has seen its current
     generation and every replica runs that template and is available, so a new version of a
     workload is not `ready` while the old pods still serve. A Deployment that never progresses
     is expected to stay `IN_PROGRESS` (`not-ready`), since kro does not say `FAILED` (expected from
     how kro reports, not run).
7. **A capability guide, `follow-up`,** says how to answer each stage and never to offer to
   merge, sync, retry or apply. The core prompt holds no rule about follow-up.

## Consequences

- The tool count goes to eleven, still with one write.
- Whoever operates the platform creates the read-only Argo CD account and sets the two variables
  ([platform/follow-up/](../../platform/follow-up/README.md)), and reapplies the four RGDs in
  each cluster where they are installed. Unsetting the two variables removes the delivery and
  readiness layers.
- **Checked locally, not in a real environment:** kro v0.10.0 accepted `readyWhen` and projected
  conditions on installed RGDs; Argo CD v3.6.6 run as processes over a local API server gave the
  read-only account its reads and refused its writes, served an instance's `status`, and refused
  a path the project does not allow (retrying, then failed). No pod ran, no ASO controller ran
  and GitHub was played from a local clone.
- **Debt (D22):**
  - a real hub and a real GitHub together, and real ASO conditions from Azure;
  - changing an open proposal (a corrected one is a new pull request);
  - notifications;
  - the workload's Deployment conditions are not projected into its instance;
  - logs and events.

## Alternatives

- **Also notify,** with a scheduled job that posts to the chat or the ticket. A second process
  with credentials and a second place that speaks for ADAP, with delivery state and retries.
  Ruled out for this cycle.
- **Only the decision, the count and the link of a review,** with no reviewer text. Lower risk,
  but the requester has to open GitHub to read what was asked.
- **Read the repository automation's workflow run,** or check that the repository exists. One run
  covers several requests and its summary is not in the REST API; "exists" does not say the team
  got access and would need a token that reads every repository of the organization.
- **Keep `ACTIVE` as applied and read each created object.** What a golden path creates is not in
  the GitOps repository, and Argo CD does not serve it (an object outside the Application's tree
  answered 400); the sure way would be a cluster credential for the agent.
- **A project role's token for Argo CD.** Its policy must be scoped to one project, and ADAP's
  Applications are in more than one, so a local account is used.
