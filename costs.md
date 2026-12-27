# Control costs without guessing

Track spend by meter. A shorter conversation does not automatically mean lower Vercel hosting cost.

| Meter | Baseline | First low-risk experiment |
| --- | --- | --- |
| Coding agent allowance | Tool calls, context size, and the agent's reported usage, where exposed | Preserve one short incident checkpoint; read one relevant source span; use local tests rather than asking multiple agents to parse the same full logs |
| Build CPU | Build count, cache status, and time by install/build/upload phase, grouped by project and branch | Eliminate duplicate Git/CLI deploys for the same change; check root and lockfile; build only affected projects where the native monorepo integration supports it |
| Hosting | Requests, cache-hit ratio, bytes, active CPU/memory, and function invocations where available | Measure one hot route; reduce repeat work or response weight; cache only public or properly scoped data with verified invalidation |
| Model inference | Cost per successful task, input/output tokens, routing attempts, p95 latency and quality on the same small test set | Stub tests; remove repeated context; cap output; compare a cheaper model on existing fixtures; bound retries and inspect provider fallback rather than stacking retry layers |

**Builds.** Preserve a known-good configuration and cache. Test clean builds only when there is evidence for cache corruption or parity trouble. Vercel Git integration may build automatically after an authorized push, so do not also run the CLI by default. Prefer native unaffected-project skipping. If using an **Ignored Build Step**, exit **0 skips** and **1 builds**; unknown ancestry or impacted shared dependencies must build. Skips may still count against deployment quotas, so measure the right meter. Prebuilt output moves the build elsewhere, rather than making it free, and can differ in availability of build-time variables. Profile before changing build-machine tiers.

**Inference.** Keep user-specific content out of shared response caches; verify provider prompt-cache support and behavior separately from CDN/data caching. Track real fallback attempts and charges in authorized telemetry, including BYOK fallback behavior where applicable. Back off on transient errors and stop on explicit account/budget errors; don't blindly retry all 429s. Apply quality gates before changing model defaults. Never promise savings without before/after data. Budget controls differ by product and plan; read the current semantics before requesting or changing a limit.

**Official sources:** [Monorepos](https://vercel.com/docs/monorepos), [Managing Builds](https://vercel.com/docs/builds/managing-builds), [Deploy CLI / prebuilt](https://vercel.com/docs/cli/deploy), [Usage and Billing](https://vercel.com/docs/pricing), [AI Gateway pricing](https://vercel.com/docs/ai-gateway/pricing), [AI Gateway observability](https://vercel.com/docs/ai-gateway/observability-and-spend/observability).
