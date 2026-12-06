# knowledge/standards/

House standards: one note per resource kind, `<group>/<kind>.yaml` (e.g. `apimanagement.azure.com/service.yaml`), validated by [`contracts/standard.schema.json`](../../contracts/standard.schema.json).

- **In:** defaults, particularities and what to ask before proposing, for kinds that were already requested and reviewed.
- **Out:** notes written before a real request, anything the agent wrote without a human review, secrets or real organization values.
- **How (ADR-0003):** after an `adap/no-standard` PR is merged, a note is proposed in a PR from what the reviewer changed or asked; a human reviews it. With a note, `describe_kind` shows it and PRs for that kind no longer get `adap/no-standard`.
