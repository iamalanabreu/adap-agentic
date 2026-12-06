# ADR-0002: policy lock at the output, not a request catalog

- **Status:** accepted (2026-12-05, owner's choice)
- **Changes:** item 3 (requests as data) and item 4 (plugins) of [ADR-0001](0001-free-inside-locked-at-output.md). Items 1, 2 and 5 still hold.

## Context

v0.1.0 locks the agent at the **input**: each request type is a hand-written `demand.yaml`,
with a closed schema and a template. That is safe, but it does not scale: there are thousands
of resources and requests, and each one would need a folder that someone maintains.

Azure Service Operator already publishes the OpenAPI schema of every resource it supports (the
CRDs), and kro generates a CRD for each `ResourceGraphDefinition`. Each resource's schema
already exists; we do not need to rewrite it.

## Decision

1. **The agent builds the manifest.** With read-only tools, it lists the available types (ASO
   CRDs and installed RGDs), reads the type's schema and the platform knowledge, and proposes
   the Kubernetes objects as structured data (not text).
2. **The lock sits at the output.** `open_gitops_pr` receives the list of objects and, before
   any call to GitHub:
   - checks that `apiVersion/kind` is in the list of allowed groups (e.g. `*.azure.com`, `kro.run`);
   - validates each object against the CRD's `openAPIV3Schema` for that version;
   - evaluates the **platform policies**, written in CEL in the Kubernetes
     `ValidatingAdmissionPolicy` format (approved regions, required tags, minimum TLS,
     nothing public, size limits);
   - serializes with `yaml.safe_dump` and writes only under `instances/`.
   Any violation comes back as an error for the agent to fix.
3. **Same policy twice.** The same CEL rules are installed in the cluster as
   `ValidatingAdmissionPolicy`, so anything that slips past the tool is still blocked at apply.
4. **Plugins become optional golden paths.** An RGD with a guide is still useful for frequent
   requests (e.g. "standard AKS"), but it is no longer a condition for the agent to serve a request.

## Implementation (v0.2.0)

- `platform/crds.lock.json`: ASO v2.23.0, 293 CRDs, sha256 checked on download (`python -m adap.schemas`).
- `adap/schemas.py` (type index), `adap/guard.py` (guard), `platform/policies/` (CEL).
- Tools: `list_kinds`, `describe_kind`, `list_policies`, `validate_manifests` and the write `open_gitops_pr`.
- Plugins keep `SKILL.md` and the RGD; `repo-pipeline` left until a GitHub controller exists (debt D04).

## Consequences

- A new ASO resource is available without code or a new folder; a new guardrail is a CEL rule.
- The surface the agent can propose grows a lot; the human PR review and the policies carry
  more weight. Policies need their own tests (cases that must pass and fail).
- We have to version the CRDs used for validation (a pinned copy per ASO version) so the tool
  and the cluster agree.

## Alternatives

- **Curated catalog (v0.1.0):** predictable, does not scale.
- **`demand.yaml` generated from the CRDs, one plugin per family:** scales better, but still
  means deciding field by field what to expose; policies are still needed for the values.
