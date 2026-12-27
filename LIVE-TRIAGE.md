# Debug a real deployment without pasting the entire log

Use this when a build or function already failed. Start with [build logs for that deployment](https://vercel.com/docs/deployments/logs) or [runtime logs filtered to the affected route and time](https://vercel.com/docs/logs/runtime). Export one relevant log locally. Don't export account-wide logs, env files, or request bodies.

```sh
python evidence.py deployment.log --stats > evidence.json
```

Read the packet before giving it to an approved agent, then tell it which deployment and environment you are investigating. The packet includes up to four distinct known signatures in first-seen order, line references, suggested checks, and whether it saw a generic exit wrapper. It never prints excerpts or input filenames. It works on UTF-8 text up to 4 MiB, makes no network calls, and never changes a deployment.

> Read SKILL.md and evidence.json. Start with the first relevant signal but confirm it from the indicated lines. Request at most the smallest useful excerpt from one authorized log. Tell me what to verify locally before you propose a redeploy.

## Why one line beats another build

- **Frozen install fails:** `ERR_PNPM_OUTDATED_LOCKFILE` is a better anchor than an npm or shell exit wrapper. Verify the exact committed lockfile and package-manager version before deciding whether the next preview should build. [Vercel build troubleshooting](https://vercel.com/docs/deployments/troubleshoot-a-build)
- **Registry access fails:** check package scope and build-time authorization without printing credentials or caching an unverified success.
- **Preview builds the wrong app:** check root, preset, build command and actual output. A successful build and 200 at the homepage do not verify the intended route. [Build settings](https://vercel.com/docs/builds/configure-a-build)
- **A route hits 504:** match one Function invocation to the actual request. Time the awaited operations with a local stub before raising max duration or sending another paid request. [Function timeout guide](https://vercel.com/docs/errors/function_invocation_timeout)
- **A brand-new project has no prior deploy:** do not assume omitting `--prod` makes the first deployment a Preview. Verify the target and deployment history before committing, pushing, or deploying; stop if only Preview is authorized. [Vercel environments](https://vercel.com/docs/deployments/environments)

For an unrecognized signature, the reducer says so. An empty packet is not a passing build, and a known signature is not a definitive root cause. Match the line against status and context, especially if it comes from quoted code or application data. It is not a general secret scanner or a substitute for reviewing anything you share.

## What the size number means

`python evidence.py --demo --stats` reproduces the repository's **synthetic** 302-line example: 19,798 input bytes to 501 bytes of compact JSON. This is a context-size measurement, not an observed token count or billing reduction. Compare actual input tokens for your chosen model over the same task if you want a token-savings figure.
