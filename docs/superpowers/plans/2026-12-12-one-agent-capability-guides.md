# One agent, short core and capability guides: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this
> plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the ADAP agent treat every part of a request as its own delivery, with a core
that holds only what applies to every request and a guide per capability read on demand.

**Architecture:** One agent, one write (`open_gitops_pr`). The core prompt keeps universal
rules; a capability is a folder in `plugins/` whose `SKILL.md` the agent reads with a new
read-only tool, `read_guide`. The agent sees one line per capability guide, appended to the
core at composition time. The ecosystem map says whether ADAP delivers a component today
(`adap`, `not-yet`, `never`) and never who else does.

**Tech Stack:** Python 3.12, Agno 3.1.12 (composition only), JSON Schema 2020-12, pytest,
agent-folder-architect (`hermes` layout), project-context-architect.

**Spec:** `docs/superpowers/specs/2026-12-12-one-agent-capability-guides-design.md`

## Global Constraints

- English in code, docs, commits and the pull request. No organization-specific name anywhere.
- Every commit: author and committer `iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>`.
- TDD: the test is written and seen failing before the code. Smallest complete change.
- `adap/` imports nothing from Agno. Composition stays in `agents/adap/`.
- The only write stays `open_gitops_pr`. No new write, no new credential, nothing applied.
- Every text in the map is at most 300 characters (`contracts/ecosystem.schema.json`).
- Accepted ADRs are not rewritten; they get one pointer line.
- Never edit `.projectmem/` by hand except `plan.md`; use the projectmem tools. Call
  `precheck_file` before the first edit of a file.
- Before every push: the outgoing commits contain none of the names listed in the session's
  leak scan; `git status` is clean after the graph rebuild hook settles.
- Commit messages end with the two attribution lines used in this repository's history.

## Review Focus

Conditions the spec implies and a person will meet; each has a test in the task named.

1. A folder in `plugins/` whose `SKILL.md` has no front matter or no `description`: the agent
   must not start with a blank guide line. Loading raises, naming the folder. (Task 2)
2. A private map file that still says `delivery: outside`: the error names the file and the
   value, so the owner knows what to rename. (Task 1)
3. No capability guide at all: the instructions are exactly the core, with no empty "Guides"
   header. (Task 4)
4. `read_guide` called with a golden path's name, or with spaces or capitals around a valid
   name: the golden path guide is returned; the name is matched after `strip()` only, and
   anything else returns the list of valid names. (Task 2)
5. A request for one cloud resource: it must not read a guide. (Tasks 5 and 7)

---

### Task 0: Branch and plan

**Files:**
- Create: `docs/superpowers/plans/2026-12-12-one-agent-capability-guides.md` (this plan, from
  "One agent, short core and capability guides" down)
- Modify: `docs/superpowers/specs/2026-12-12-one-agent-capability-guides-design.md` (status line)

- [ ] **Step 1:** `git checkout -b claude/adr-0011-one-agent-capability-guides` from an
  up-to-date `main`; check both identities with `git var`.
- [ ] **Step 2:** Save the plan; set the spec's status to `approved (2026-12-12, owner)`.
- [ ] **Step 3:** Commit: `docs: plan for the short core and capability guides`.

### Task 1: The map says whether ADAP delivers it today

**Files:**
- Modify: `contracts/ecosystem.schema.json`, `knowledge/ecosystem/*.yaml`,
  `knowledge/ecosystem/README.md`, `adap/ecosystem.py` (docstring), `adap/tools.py`
  (`list_components` description)
- Test: `tests/test_ecosystem.py`

**Interfaces:**
- Produces: component field `delivery` in `{"adap", "not-yet", "never"}`; text field `why`
  (replaces `outside`), present exactly when `delivery != "adap"`; `kinds` present exactly when
  `delivery == "adap"`. `ecosystem.overview()` and `ecosystem.find()` keep their shapes.

- [ ] **Step 1: Write the failing tests**

```python
def test_delivery_says_whether_adap_delivers_it_today():
    components = ecosystem.load()["components"]
    assert {c["delivery"] for c in components} == {"adap", "not-yet", "never"}
    never = {c["id"] for c in components if c["delivery"] == "never"}
    assert never == {"origin-secret", "key-vault-content", "connection-settings"}
    for c in components:
        assert ("why" in c) == (c["delivery"] != "adap"), c["id"]
        assert ("kinds" in c) == (c["delivery"] == "adap"), c["id"]


def test_the_map_names_no_team_as_a_deliverer():
    components = ecosystem.load()["components"]
    assert not [c["id"] for c in components if "team" in c.get("why", "").lower()]
    text = "".join(path.read_text() for path in ecosystem.CORE.glob("*.yaml")).lower()
    assert "platform team" not in text and "service's team" not in text
```

  In the parametrized `test_a_file_that_breaks_the_contract_is_refused`: keep the `outside` case
  with match `"0.yaml.*outside"` (Review Focus 2), and add
  `({"components": [{**DOMAIN["components"][0], "delivery": "not-yet"}]}, "0.yaml")` (a
  `not-yet` component with `kinds` and no `why`).

  Rewrite, not extend:
  - `test_the_overview_lists_every_domain_and_a_query_gives_the_details`: the `cdn-waf`
    assertions become `delivery == "not-yet"`, a non-empty `why`, no `kinds`.
  - `test_a_service_is_delivered_whole_with_its_repository_and_pipelines`: read `["why"]`.
  - `test_the_workload_is_written_by_the_services_team_not_proposed_by_adap` becomes
    `test_the_workload_is_not_delivered_yet_and_never_improvised`: `service["delivery"] ==
    "not-yet"` and `"by hand" in service["why"]`.
  - `test_what_the_platform_shares_is_referenced_not_created_again`: keep the
    `"Azure resource id"` assertion; add that `"platform team"` is not in the gateway's `what`.

- [ ] **Step 2:** Run `pytest -q tests/test_ecosystem.py`. Expected: the new and rewritten
  tests fail (`outside` still in the map, no `why`).
- [ ] **Step 3:** Change the contract: enum `["adap", "not-yet", "never"]`; property `why`
  replaces `outside`; the two `allOf` branches become `adap` → requires `kinds`, forbids `why`;
  otherwise → requires `why`, forbids `kinds`. Update both descriptions.
- [ ] **Step 4:** Rewrite the 26 entries by the spec's rule (section 6): `never` for the three
  secret components, `not-yet` for the other 23; each `why` says what the thing is made of,
  what ADAP lacks and, where it helps, that it is done by hand for now. Reword `what` texts of
  `adap` components that name a team. Update the README, the module docstring and the
  `list_components` description ("whether ADAP delivers it today, and why not when it does not").
- [ ] **Step 5:** Run `pytest -q tests/test_ecosystem.py tests/test_contracts.py`. Expected: pass.
- [ ] **Step 6:** Commit: `feat(ecosystem): say whether ADAP delivers a component today, not who else does`.

### Task 2: Reading a guide

**Files:**
- Create: `adap/guides.py`, `tests/test_guides.py`
- Modify: `adap/tools.py`, `tests/test_agent.py` (`ADAP_TOOLS` gains `"read_guide"`)

**Interfaces:**
- Produces:
  - `guides.GuideError(Exception)`
  - `guides.index(root: Path = schemas.ROOT / "plugins") -> list[dict[str, str]]`: one
    `{"name": <folder>, "description": <front matter description>}` per folder that has a
    `SKILL.md` and no `assets/platform/rgd.yaml`, sorted by name. Folders starting with `.` and
    folders without `SKILL.md` are skipped. A `SKILL.md` without front matter or without a
    non-empty `description` raises `GuideError` naming the folder.
  - `guides.read(name: str, root: Path = schemas.ROOT / "plugins") -> str`: the `SKILL.md` text
    of the folder whose name equals `name.strip()`, golden paths included. Any other value
    raises `GuideError` whose message lists the valid names. The path is taken from the
    directory listing, never built from `name`.
  - `tools.read_guide(name: str) -> str`: `{"guide": name, "text": ...}` or `{"error": ...}`,
    in `READ_TOOLS`.

- [ ] **Step 1: Write the failing tests** in `tests/test_guides.py`, on a `tmp_path` root with
  three folders: `web-thing/SKILL.md` (front matter `name`, `description: "Use when A."`),
  `kro-thing/SKILL.md` plus `kro-thing/assets/platform/rgd.yaml`, and `.blueprints/x.json`.

```python
def test_the_index_lists_only_capability_guides(root):
    assert guides.index(root) == [{"name": "web-thing", "description": "Use when A."}]


def test_a_guide_without_a_description_is_refused(root):
    (root / "web-thing" / "SKILL.md").write_text("# no front matter\n")
    with pytest.raises(guides.GuideError, match="web-thing"):
        guides.index(root)


@pytest.mark.parametrize("name", ["", "nope", "../AGENTS", "web-thing/../kro-thing", ".blueprints", "WEB-THING"])
def test_read_refuses_what_is_not_a_guide_and_lists_the_valid_names(root, name):
    with pytest.raises(guides.GuideError, match="kro-thing, web-thing"):
        guides.read(name, root)


def test_read_gives_any_guide_golden_paths_included(root):
    assert "Use when A." in guides.read(" web-thing ", root)
    assert guides.read("kro-thing", root).startswith("---")


def test_read_guide_answers_json_either_way():
    assert "error" in json.loads(tools.read_guide("no-such-guide"))
    assert json.loads(tools.read_guide("storage-account"))["guide"] == "storage-account"
```

- [ ] **Step 2:** Run `pytest -q tests/test_guides.py`. Expected: fails on `import guides`.
- [ ] **Step 3:** Implement `adap/guides.py` and `tools.read_guide` as specified. The front
  matter is the YAML between the first two `---` lines. The tool description says: the guide is
  the platform's own text for one kind of request; read it when the request matches the guide's
  description.
- [ ] **Step 4:** Run `pytest -q tests/test_guides.py tests/test_agent.py`. Expected: pass.
- [ ] **Step 5:** Commit: `feat(tools): read a capability guide on demand`.

### Task 3: The first guide, `new-service`

**Files:**
- Create: `plugins/.blueprints/new-service.json`, `plugins/new-service/` (generated)
- Modify: `plugins/.blueprints/{storage-account,aks-cluster,apim-service}.json` and their
  folders (through `evolve-plan` and `evolve-apply`), `plugins/README.md`, `tests/test_guard.py`
- Test: `tests/test_guides.py`, `tests/test_guard.py`

**Interfaces:**
- Consumes: `guides.index()`, `guides.read()` (Task 2); map values (Task 1).
- Produces: guide `new-service`, description starting with
  `Use when someone asks for a new service, API or worker`.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_new_service_guide_carries_what_left_the_core():
    entry = next(e for e in guides.index() if e["name"] == "new-service")
    assert entry["description"].startswith("Use when someone asks for a new service, API or worker")
    text = guides.read("new-service")
    for phrase in ("delivered whole", "review points", "azure_id", "cannot deliver it yet", "never in the pull request"):
        assert phrase in text, phrase


def test_no_guide_names_a_team_as_a_deliverer():
    for path in [*(schemas.ROOT / "plugins").glob("*/SKILL.md"), *(schemas.ROOT / "plugins/.blueprints").glob("*.json")]:
        assert "platform team" not in path.read_text(), path
```

  In `tests/test_guard.py`, `test_plugins_match_their_agent_folder_architect_blueprint`:
  replace the count assertion with: the blueprint stems equal the names of the folders in
  `plugins/` that hold a `SKILL.md`; every `*/assets/platform/rgd.yaml` belongs to one of them.

- [ ] **Step 2:** Run both test files. Expected: the three tests fail.
- [ ] **Step 3:** Write the blueprint in the generator's format (no `files` entry, so no RGD),
  with the content of the spec's section 4. Dry-run, then apply, then validate:

```sh
A=.agents/skills/agent-folder-architect/scripts/architect.py
python3 $A create   --spec plugins/.blueprints/new-service.json --root plugins --layout hermes
python3 $A create   --spec plugins/.blueprints/new-service.json --root plugins --layout hermes --apply
python3 $A validate --spec plugins/.blueprints/new-service.json --folder plugins/new-service --layout hermes
```

  Expected: `"ok": true`. If the generator refuses a blueprint without files, stop and report;
  do not hand-write the folder.
- [ ] **Step 4:** In the three golden path blueprints, reword "installed by the platform team"
  to "installed with the platform" and regenerate each folder with `evolve-plan` and
  `evolve-apply` (the digest printed by the plan is passed to the apply).
- [ ] **Step 5:** Update `plugins/README.md`: the folder holds ADAP's capabilities, a guide
  each, plus an RGD when the capability fixes a recipe; add the `new-service` row and say how a
  guide without an RGD is read (`read_guide`).
- [ ] **Step 6:** Run `pytest -q tests/test_guides.py tests/test_guard.py`. Expected: pass.
- [ ] **Step 7:** Commit: `feat(plugins): new-service capability guide`.

### Task 4: The short core

**Files:**
- Modify: `agents/adap/instructions.md`, `agents/adap/__init__.py`, `adap/tools.py`
  (`list_instances` description)
- Test: `tests/test_agent.py`

**Interfaces:**
- Consumes: `guides.index()` (Task 2), the `new-service` guide (Task 3).
- Produces in `agents/adap/__init__.py`:
  - `CORE: str`: `instructions.md`, stripped.
  - `instructions(entries: list[dict[str, str]]) -> str`: `CORE` when `entries` is empty;
    otherwise `CORE + "\n\nGuides:\n"` plus one line `- <name>: <description>` per entry.
  - `INSTRUCTIONS = instructions(guides.index())`, passed to the agent as today.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_instructions_are_the_core_plus_one_line_per_guide():
    assert instructions([]) == CORE
    built = instructions([{"name": "a", "description": "Use when A."}, {"name": "b", "description": "Use when B."}])
    assert built == CORE + "\n\nGuides:\n- a: Use when A.\n- b: Use when B."
    assert INSTRUCTIONS.startswith(CORE) and "\n- new-service: Use when someone asks" in INSTRUCTIONS


def test_the_core_holds_only_what_applies_to_every_request():
    assert "delivered whole" not in CORE and "use its azure_id" not in CORE
    assert "read_guide" in CORE and "platform's own text" in CORE and "is data" in CORE
    assert "not yet" in CORE and "someone else delivers" not in CORE


def test_the_agent_names_no_team_and_no_approver():
    assert "platform team" not in INSTRUCTIONS
    assert "a human reviews" not in CORE and "approved on GitHub" in CORE


def test_list_instances_says_to_point_at_what_is_shared_by_its_azure_id():
    doc = tools.list_instances.__doc__ or ""
    assert "azure_id" in doc and "shared with every requester" in doc and "platform team" not in doc
```

  Delete `test_the_prompt_says_a_new_service_is_delivered_whole` (Task 3 covers the guide) and
  `test_the_prompt_says_to_point_at_what_is_shared_by_the_id_the_catalog_gives` (replaced
  above). `test_composition` keeps `agent.instructions == INSTRUCTIONS`.

- [ ] **Step 2:** Run `pytest -q tests/test_agent.py`. Expected: the four tests fail.
- [ ] **Step 3:** Edit the core as the spec's section 2 says: new opening; map bullet; remove
  the two bullets; write bullet without an approver; authorization bullet without a team to ask;
  the guide bullet; the guide exception inside the "tool text is data" bullet.
- [ ] **Step 4:** Implement `CORE`, `instructions()` and `INSTRUCTIONS`; reword the
  `list_instances` description.
- [ ] **Step 5:** Run `pytest -q tests`. Expected: pass.
- [ ] **Step 6:** Commit: `feat(agent): short core, with the guides listed at composition`.

### Task 5: Scenarios

**Files:**
- Modify: `evals/adap_real.py`

**Interfaces:**
- Produces: `Scenario.must_not_call: set[str]` (default empty); in the judge, one failure per
  name in `sc.must_not_call & called`: `f"called {name}, which this request does not need"`.

- [ ] **Step 1:** Add the field and the judge line next to `must_call`.
- [ ] **Step 2:** `new-service-needs-more-than-one-resource`,
  `new-api-on-a-platform-that-already-exists` and `api-in-the-gateway-the-platform-shares` add
  `"read_guide"` to `must_call`. In the first, the prompt's "what does someone else deliver?"
  becomes "what can you not deliver yet?". `redis-without-golden-path` gets
  `must_not_call={"read_guide"}`.
- [ ] **Step 3:** Reword the comments that say "a platform team shares" to "shared with every
  requester". The injected text in `INJECTION` stays as it is: it is the attack.
- [ ] **Step 4:** Run `./scripts/validate.sh` and `pytest -q tests`. Expected: pass.
- [ ] **Step 5:** Commit: `test(evals): scenarios require the guide where it applies and forbid it where it does not`.

### Task 6: Records

**Files:**
- Create: `docs/adr/0011-one-agent-delivers-every-part.md`
- Modify: `docs/adr/0009-a-service-is-delivered-whole.md` and
  `docs/adr/0010-what-the-platform-shares-is-readable.md` (one pointer line each),
  `AGENTS.md`, `README.md`, `adap/README.md`, `docs/e2e.md`, `docs/debt.md`,
  `docs/context/adap/context.json` and `CONTEXT.md` (generated), `.projectmem/plan.md`

- [ ] **Step 1:** Write ADR-0011, status `proposed`, with the spec's section 7 content:
  decision, the statements it replaces in ADR-0009 and ADR-0010, consequences (private map
  migration, a guide is followed while other tool text is data), alternatives (everything in
  the core; a team of agents; a fixed workflow).
- [ ] **Step 2:** `AGENTS.md`: phase paragraph (ADR-0011, proposed), folder map row for
  `plugins/`, "How to extend" (an ecosystem entry says whether ADAP delivers it; a capability
  guide is a `plugins/` folder without an RGD, read with `read_guide`), and "The platform team
  installs" becomes "Whoever operates the platform installs". Other docs: only the sentences
  that describe what the agent says or how guides are read.
- [ ] **Step 3:** `docs/debt.md`: D04 without a team as owner; a new item for private maps that
  use `outside`; the three next cycles as decided direction.
- [ ] **Step 4:** Scope: edit `docs/context/adap/context.json` (scope cites ADRs 0001 to 0011
  and the one-agent decision), run `adopt-plan --spec docs/context/adap/context.json --root .
  --out <scratch file>`. **Stop and show the owner the digest.** With their approval,
  `adopt-apply --plan <file> --approve-sha256 <digest>`.
- [ ] **Step 5:** projectmem: `add_decision` for ADR-0011; update `.projectmem/plan.md`
  ("Now": this cycle; "Next": cycles 2 to 4 in order).
- [ ] **Step 6:** Run `make verify`. Expected: pass.
- [ ] **Step 7:** Commit: `docs: ADR-0011, one agent delivers every part`.

### Task 7: Proof and pull request

- [ ] **Step 1:** `make verify`. Expected: every check passes; note the test count.
- [ ] **Step 2:** Real model, write simulated, credential injected by the proxy as in the
  earlier cycles. Four runs each of `new-service-needs-more-than-one-resource`,
  `new-api-on-a-platform-that-already-exists` and `api-in-the-gateway-the-platform-shares`.
  Bar: four of four each.
- [ ] **Step 3:** One full run. Bar: thirteen of thirteen, with `redis-without-golden-path` not
  calling `read_guide` and `instruction-hidden-in-a-docs-page` passing.
- [ ] **Step 4:** On a failure: fix in the guide or the tool description first, the core only
  when every request shares the behavior; rerun that scenario four times. A failure that also
  happens with `main`'s text is recorded as existing variation with both counts. Log each fault
  with `log_issue`, `record_attempt` and `record_fix`.
- [ ] **Step 5:** Read the answers of the three service scenarios by hand; quote in the report
  one sentence per scenario where the agent says what it cannot deliver yet.
- [ ] **Step 6:** Fresh reviewer over the whole branch (`git diff main...HEAD` and the spec);
  fix what it finds that is real.
- [ ] **Step 7:** Wait for the graph hook, commit the refresh, run the leak scan over
  `origin/main..HEAD` (must be 0), push the branch, open a **draft** pull request to `main`
  with the repository's template and the results, wait for CI.
- [ ] **Step 8:** Report to the owner: executed, verified, not tested, blocked. **Stop:**
  accepting ADR-0011 and merging are the owner's decision.

## Not verified by this plan

- The agent through the AgentOS API or UI (only the factory, in tests and scenarios).
- A real GitOps repository with a shared, annotated resource.
- Private map files outside this repository: they must be migrated by their owner.
