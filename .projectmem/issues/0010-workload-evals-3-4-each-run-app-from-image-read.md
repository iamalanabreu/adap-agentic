# #0010 Workload evals 3/4 each: "run <app> from <image>" read as a new service (RepositoryRequest added); new-version needed a 4th write for choice sources

- 2026-12-14T02:31:34Z `issue`: Workload evals 3/4 each: "run <app> from <image>" read as a new service (RepositoryRequest added); new-version needed a 4th write for choice sources [plugins/new-service/SKILL.md]
- 2026-12-14T02:31:36Z `attempt`: new-service decision: a published image means the service exists, propose only its Workload; workload guide: cite kept values as source "house standard" (commit 48ff314). Rerunning both 4x. [plugins/.blueprints/new-service.json] (partial)
- 2026-12-14T02:38:20Z `fix`: new-version 4/4 after the guide fix (48ff314). workload-alone 4/4 with fresh service names; its 2 remaining fails came from the model gateway's own cross-request memory (claimed an earlier draft PR, tried memory_save, invented a PR URL), not ADAP state. [plugins/new-service/SKILL.md]
