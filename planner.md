# Offline planner input v1

Input is a single JSON object with five required fields. Values are coarse status flags; no log, URL, token, or user data is required.

| Field | Allowed values |
| --- | --- |
| `target_verified` | JSON boolean; true only for verified project, team, and environment |
| `deployment` | `unknown`, `building`, `build_failed`, `ready` |
| `response` | `not_checked`, `ok`, `blocked`, `not_found`, `server_error`, `stale` |
| `cost_focus` | `none`, `builds`, `hosting`, `inference`, `agent` |
| `evidence` | Array of observed flags: `build_error`, `request_log`, `cache_headers`, `routing_info`, `protection_info`, `cost_baseline` |

Do not mix different deploys in one packet. A known alias response combined with an unready immutable deployment is inconsistent until the observations are pinned to the same deployment. `check` means read-only evidence collection, not permission to probe an endpoint that could write or spend credits. The result always keeps redeploy out of the default path and never decides whether production changes are authorized.
