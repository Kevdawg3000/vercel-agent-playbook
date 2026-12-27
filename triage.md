# Vercel incident triage

## Read-only starting points

Use already authorized Vercel tooling scoped to the exact team/project. If you're using the CLI and lack access, say so; do not substitute another team. Read the installed command help to confirm syntax, particularly for older CLI versions. Do not paste deployment tokens, protection cookies, or values from `.env` files into a transcript.

```sh
vercel inspect "$DEPLOYMENT"
vercel inspect "$DEPLOYMENT" --logs
vercel logs --help
# For CLI versions with the documented --deployment / --since flags:
vercel logs --deployment "$DEPLOYMENT" --since 30m --limit 20
```

Use [inspect](https://vercel.com/docs/cli/inspect) for build evidence, [logs](https://vercel.com/docs/cli/logs) for requests/runtime; consult the installed help when flags differ. Keep only timestamps, sanitized error categories, status, and an authorized request identifier. Don't attach a log dump to an issue. Existing authorized preview requests can still trigger metered functions, writes, or inference; use a safe route or local stub when permission or side effects are uncertain.

| Observation | First discriminating check | Common mistake |
| --- | --- | --- |
| Build fails before framework compiles | First install error: root directory, lockfile, package-manager and Node versions, private dependency access | Deleting the lockfile or repeatedly clearing the cache |
| Framework build fails | Match root/install/build commands and environment names, then reproduce one failure locally | Assuming omitted env vars are global or exposing their values |
| Ready deploy, routes 404 | Compare immutable deployment and alias; verify route casing, output directory, rewrites and base path | Assuming a Ready deployment proves a particular route exists |
| 401/403 received | Determine whether response is project deployment protection or the app's own access policy. Use an authorized session | Disabling protection; retrying with copied or exposed bypass secrets |
| Runtime 500/timeout | Choose one existing failing request by route, timestamp and deployment; check function logs and dependency timeouts | Reading the last lines of build output as if they were runtime logs |
| Correct artifact, old data | Compare sanitized response/cache headers and data source against origin; check the cache layer before invalidating | Flushing everything or redeploying solely to refresh data |
| Setting changed, old deployment unaffected | Check when the deployment was created and whether the intended environment/branch had the variable set; rebuild only when necessary and approved | Assuming environment changes rewrite already built artifacts |
| Team/project uncertain, logs inaccessible, or evidence contradictory | Stop mutation; ask only for the missing target/access or observation | Guessing a scope or reporting an invented root cause |

Vercel [build configuration](https://vercel.com/docs/builds/configure-a-build), [project settings](https://vercel.com/docs/project-configuration/project-settings), [environment variables](https://vercel.com/docs/environment-variables), [deployment protection](https://vercel.com/docs/deployment-protection), [runtime debugging](https://vercel.com/docs/observability/debug-production-errors), and [rollback](https://vercel.com/docs/deployments/rollback-production-deployment).
