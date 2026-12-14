# Close cycle 2: the deferred review minors of PR #21

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

## Context

The cycle 2 review of PR #21 deferred seven minor findings. The owner chose to close them before
cycle 3, on the same branch and pull request. Six become code, one (GitHub Enterprise) becomes
debt. Nothing here adds a portal or a form; the agent's only write stays the draft GitOps PR.
The merge, the acceptance of ADR-0012 and the end-to-end run in a test organization stay with the
owner.

---

**Goal:** Close the 7 deferred minors of the cycle 2 review so the repository automation and
`read_template` behave predictably at the edges, on branch `claude/repository-and-pipeline`.

**Spec:**
- `docs/superpowers/specs/2026-12-13-repository-and-pipeline-design.md`;
- the review findings recorded in the PR body and `docs/debt.md` D20.

## Global Constraints

- **One write:** the agent's only write stays the draft GitOps PR. `read_template` stays read-only.
- **Every check before any write in `create.py`:**
  - a new check goes before the generate call;
  - it never deletes or renames a repository.
- **AGENTS.md rules:**
  - English in the repo and generic names (`my-org`);
  - TDD;
  - the smallest complete change;
  - identity gate;
  - leak scan 0 before every push.

## Dependency graph

```
S1 prefix default ─┐
S2 force-push      ├─ independent, each touches one function
S3 template warnings (templates.py) ┘
S4 provenance check (create.py apply)  ── needs nothing; changes the "completed" rule
S5 hashed requirements (requirements.txt, workflow, test) ── independent
S6 records (ADR-0012, README, debt D20) ── after S1–S5 (documents their outcome)
S7 proof + review + push ── after all
```

## Tasks (vertical slices)

### - [ ] S1: Same template prefix on both sides
- **Change:** `adap/templates.py` `_config()` uses `getenv("ADAP_TEMPLATE_PREFIX") or "template-"`,
  the same rule as `create.py:134`.
- **Test:** `test_an_empty_prefix_means_the_default`. With `ADAP_TEMPLATE_PREFIX=""`, the fake org
  answers `template-worker` and the result is `["worker"]`.
- **Accept:** red before the change, green after.

### - [ ] S2: A push whose base commit is missing reads every request
- **Change:** in `platform/repositories/create.py`, `changed()` catches `CalledProcessError` from
  `git diff` and falls back to `ls-tree` of `after`. This is safe because a re-run only completes or
  refuses.
- **Test:** `test_an_unknown_before_commit_reads_every_request_file`, run in a temporary git repo
  with a random 40-hex `before`.
- **Accept:** the run summary lists the files and nothing crashes.

### - [ ] S3: `read_template` says when its answer is partial
- **Change:** in `adap/templates.py`:
  - `listing()` adds `"warning"` when `MAX_PAGES` pages were full;
  - `read()` adds `"warning"` when the README fetch is not a success, instead of a silent `""`.
- **Tests:**
  - `test_more_than_1000_repositories_warns`: a fake org with 10 full pages;
  - `test_a_template_without_readme_warns`: the README answers 404.
- **Accept:** a warning appears in both cases, and the current answers are unchanged otherwise.

### - [ ] S4: Topics are a claim, provenance decides
- **Change:** in `create.py` `apply()`, an existing repository counts as ADAP's (`completed`) only
  when:
  - its topics hold `adap` and `team-<ns>`, **and**
  - its `template_repository.full_name` equals `<org>/<prefix><template>`.

  Anything else is a collision. A repository admin can add topics but cannot set where a
  repository was generated from.
- **Tests:**
  - update `test_a_repository_adap_created_only_gets_its_team_access_completed`: the fake returns
    `template_repository`;
  - add `test_topics_alone_do_not_make_a_repository_adaps`: right topics, no
    `template_repository` or another one, so collision and no write.
- **Accept:**
  - the existing collision tests stay green;
  - Review Focus 2 still holds.
- **Risk:** that GitHub returns `template_repository` to an installation token is not verified
  without a real organization. Recorded in D20.

### - [ ] S5: Install with hashes
- **Change:**
  - Regenerate `platform/repositories/requirements.txt` with `uv pip compile --generate-hashes`
    (Python 3.14, the same versions as `requirements.txt`, from pypi.org).
  - The workflow runs `pip install --require-hashes -r …`.
- **Test:** `test_the_automation_installs_only_pinned_packages_the_platform_also_pins` parses
  `name==version` lines and checks that every requirement has at least one `--hash=sha256:`.
- **Accept:**
  - `actionlint` is clean;
  - a `pip install --require-hashes --dry-run` (or into a throwaway venv) in this session succeeds.
- **Fallback:** if uv or pypi is unreachable, this slice becomes a debt line. It does not ship
  half done.

### - [ ] S6: Records
- **ADR-0012:** one consequence. Ownership is topics plus the template the repository came from;
  install is hash-checked.
- **`platform/repositories/README.md`:**
  - step 4 explains ownership by provenance;
  - the empty prefix means the default.
- **`docs/debt.md` D20:**
  - remove the closed minors;
  - add "`template_repository` from an installation token not verified" and "GitHub Enterprise:
    the agent's three GitHub clients (`gitops.py`, `inventory.py`, `templates.py`) use
    api.github.com".
- **Accept:** `pytest -q tests/test_doc_links.py` passes.

## Checkpoints

1. **After S1–S3:**
   - run `pytest -q tests`;
   - run `./scripts/validate.sh` (exit 0).
2. **After S4–S5:**
   - run the suite;
   - run `actionlint` on the workflow;
   - the install check passes.
3. **After S6:** `make verify` exits 0.
4. **Before the push:**
   - **Real model:** `repository-alone` ×4, because the shape of `read_template` changes. Bar: 4/4.
     No full run: the prompt, the guide and the other tools are unchanged.
   - **Fresh reviewer:** one fresh whole-diff reviewer on these slices, and one fix pass for
     Critical and Important.
   - **Publish:** commit the graph refresh, run the leak scan (0), check identities, push to
     `claude/repository-and-pipeline`, update the PR #21 body (Proof section) and wait for CI to
     go green.

## Rulings in this plan (for the owner)

- **GitHub Enterprise stays debt, not code.**
  - Why: `gitops.py` and `inventory.py` hard-code api.github.com too. Fixing `templates.py` alone
    makes the three disagree.
  - Cost if wrong: an Enterprise organization still cannot use ADAP until a later change sets one
    base URL for all three.
- **S4 tightens the rule from the spec.** The spec said topics alone; this adds provenance.
  - Cost if wrong: if the API did not return `template_repository` to the App's token, every
    re-run of an existing ADAP repository would report a collision, and nothing is written. That is
    loud and safe, and it is caught by the end-to-end run in D20.

## Verification (end to end)

- `make verify` exits 0, with the new tests from S1–S5.
- CI is green on the PR #21 head: validate, gitleaks, commit-identity and PR title.
- Real model: `repository-alone` 4/4. The replayed write still gives only
  `requests/repositories/sales/invoice-worker.yaml`, with no label.
- `git status` is clean, the branch is pushed and the PR is still a draft.
