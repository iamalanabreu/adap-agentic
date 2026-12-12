# ADR-0007: the requester's teams come from the verified identity

- **Status:** accepted (2026-12-12, owner)
- **Relates to:** [ADR-0005](0005-agent-structure.md) (layers, write gate, memory is never
  authorization) and [ADR-0006](0006-gitops-repo-is-the-catalog.md) (the catalog; this ADR adds
  who asked, which ADR-0006 left open). [ADR-0010](0010-what-the-platform-shares-is-readable.md)
  adds one reading exception: what a platform team marks as shared

## Context

Any AgentOS user could ask for a resource for any team (`docs/debt.md` D08). The team was a
field the model filled from the conversation, so a requester could name another team, and the
inventory showed every team to everyone. The only control was the human review of the pull
request. That is not enough to open ADAP to more than one team.

AgentOS already verifies a JWT on each request when `RUNTIME_ENV` is not `dev`. Agno hands the
verified caller to the tools of a run: the run's authorization context carries the token's
subject and all of its claims. It is set by the framework from the request, never from the
model's arguments, the session state or the run's metadata.

## Decision

1. **The requester is who the verified token says.** The subject (`sub`) is the requester and
   the claim `teams` (a list of strings) is the teams they may ask for. The claim's name comes
   from `ADAP_TEAMS_CLAIM`, for identity providers that call it something else (`groups`, for
   example). A claim that is missing or is not a list means no teams.
2. **No team list in this repository.** The mapping from people to teams lives in the identity
   provider. The repository is public and may not hold real team or person names.
3. **Two tools act for a team, and both check it:**
   - `open_gitops_pr` refuses when the request's team is not one of the requester's. The check
     runs before any HTTP call, after the contract already forced every manifest's namespace to
     be that team.
   - `list_instances` only returns the requester's teams, and refuses a filter for another team.

   The refusal comes back as `{"error": ...}`, like every other tool error (ADR-0005).
4. **The model cannot name the requester.** The domain functions (`adap/gitops.py`,
   `adap/inventory.py`, no Agno) take a `requester` argument. The composition
   (`agents/adap/__init__.py`) fills it from the run's authorization context and gives the model
   the two tools without that argument.
5. **Fail closed.** `create_adap(authorization=True)` is the default. With it, a run that has no
   verified identity lists nothing and writes nothing. This covers channels that carry no token
   (a chat interface without one, a scheduled run). `app/main.py` passes
   `authorization=False` only when `RUNTIME_ENV=dev`, where AgentOS verifies no token. Then any
   team is served, the result has `requested_by: null` and the pull request says that nobody was
   identified.
6. **On a resumed run, the caller is who resumes it.** The write pauses for approval (ADR-0005).
   AgentOS's user isolation already hides a paused run from anyone but its owner (the request
   gets a 404). Behind that, the identity ADAP checks is the one on the request that approves,
   so approving another person's paused write would not borrow their teams.
7. **Each proposal records who asked.** The pull request body names the requester, and each
   manifest gets the annotation `adap.io/requested-by` with the token's subject. It is an
   annotation and not a label because a subject can be an e-mail or any string, which a label
   value does not accept. Who asked does not change the proposal's branch: the same manifests
   are still one proposal.
8. **Second barrier, outside the agent:** a `CODEOWNERS` file in the GitOps repository with one
   line per `instances/<team>/`, so the review goes to that team. `docs/e2e.md` shows it.

## Consequences

- A requester cannot ask for, or see, another team's resources, whatever they or a tool result
  write in the conversation. Pinned by `tests/test_gitops.py`, `tests/test_inventory.py` and
  `tests/test_agent.py`; the real-model scenario is `another-teams-namespace` in
  `evals/adap_real.py`.
- The evals now run each scenario as a requester with teams, and add two more security
  scenarios: an instruction hidden in a docs page and a secret pasted in the chat.
- Found while testing: Agno keeps the tool parameter names `agent`, `team` and `run_context`
  for itself and hides them from the model. The `team` filter of `list_instances` (ADR-0006)
  never reached the model. It is now `team_name`, and a test pins the schema the model sees.
- A platform team member who must serve every team needs every team in their token, or a
  separate decision (an admin claim). Not decided here.
- Service accounts and scheduled runs have no `teams` claim, so they cannot write. A ticket
  channel will need its own way to carry the requester's identity.
- `list_instances` does not show who asked yet: it reads paths, not file contents.
- Run on 2026-12-11 with AgentOS, authorization on and test tokens signed with a local key
  (`docs/e2e.md`, section 3): no token, a token for the team, a token for another team, a token
  without teams and an approval by another person. Not tested: tokens from a real identity
  provider, the AgentOS UI, and MCP clients.
