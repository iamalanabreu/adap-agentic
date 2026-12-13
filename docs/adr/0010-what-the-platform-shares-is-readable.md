# ADR-0010: what a platform team shares is readable by every requester, with its Azure id

- **Status:** accepted (2026-12-12, owner). [ADR-0011](0011-one-agent-delivers-every-part.md) replaces "a platform
  team" as the owner of what is shared; the mechanism stays.
- **Relates to:** [ADR-0006](0006-gitops-repo-is-the-catalog.md) (the GitOps repository is the
  catalog), [ADR-0007](0007-team-authorization.md) (a requester is served only for their own
  teams; this ADR adds one reading exception) and
  [ADR-0009](0009-a-service-is-delivered-whole.md) (what the platform shares is referenced, not
  created again)

## Context

A team's API goes into a gateway that already exists and belongs to the platform team. The
manifest has to point at that gateway by its Azure resource id, because an Azure Service
Operator resource can only name an owner in its own namespace.

The agent could not know that id. The catalog shows a requester only their own teams
(ADR-0007), so the gateway was not there. And the catalog read only file paths: even for the
owner, a manifest does not carry the subscription, so the id cannot be built from it. The agent
asked the requester for the id, and the requester usually does not have it.

## Decision

1. **A resource is shared when its owner says so, one resource at a time.** Two things must
   hold:
   - its team is listed in `ADAP_SHARED_TEAMS` by whoever operates ADAP (empty by default:
     nothing is shared without configuration);
   - its manifest, on the base branch of the GitOps repository, carries the annotation
     `adap.io/azure-id` with a well-formed Azure resource id.
2. **Every verified requester may list a shared resource**, marked `shared` and with its
   `azure_id`, through the same `list_instances` tool. Asking for a shared team by name is not
   refused: it returns only what that team shares.
3. **Only reading is shared.** Nothing else of the owning team is visible: not its other
   resources and not what it still waits for. The write is unchanged: nobody proposes anything
   for a team that is not theirs, a shared team included.
4. **The id comes from the owner, not from the model or the requester.** The agent points at a
   shared resource with the `azure_id` the catalog gives. It asks the requester for an id only
   when the catalog has none.
5. **The catalog reads the content of manifests only for shared teams**, only those the
   filter asks for, and at most 50 in one call, with a warning beyond that.

## Consequences

- A request that depends on the platform's gateway, cluster or registry no longer stops at a
  question the requester cannot answer, once the platform team has marked the resource.
- The platform team has two things to do: name its teams in `ADAP_SHARED_TEAMS` and add the
  annotation to each manifest it wants to share. The annotation is one more line in a manifest
  that is already reviewed like any other change.
- A malformed or missing id means the resource is not shared. Nothing is guessed.
- The id is in the GitOps repository, which already holds resource names and regions. It is
  not a secret, but it does show a subscription id to everyone who can talk to ADAP.
- Amends ADR-0007: reading has one exception, the shared resources. Writing has none.
- The guard, the contracts and the number of tools are unchanged.

## Alternatives

- **Show everything a platform team has:** simpler, but it exposes what the owner never chose
  to share, and still gives no id.
- **Names and kinds only:** the agent would still ask the requester for the id.
- **The organization writes the ids in its private ecosystem folder:** works with no code, but
  it is text kept by hand that drifts from what is deployed, and ADR-0008 keeps field values
  out of the map.
- **Read the id from the cluster:** the resource's status has it, but ADAP reads the GitOps
  repository, not a cluster (ADR-0006).
