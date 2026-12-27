# Vercel Agent Playbook

**Give your coding agent a Vercel runbook before it starts hitting Deploy.** Diagnose failed builds, 404s, protected previews, runtime errors, and stale output; measure the right kind of credit usage before changing anything.

An existing preview returns 403. An agent could roll back or redeploy; those actions won't fix a protection challenge. This playbook asks it to pin the deployment, distinguish app auth from Vercel protection, and verify using authorized access instead.

## Give it to your agent

Clone or download this repository. Open it with a file-reading agent and paste:

> Read `AGENTS.md` and `SKILL.md`. Use the playbook to diagnose [symptom]. Start read-only. Give me one specific next check and tell me what is unverified. Don't deploy, change settings, or run paid inference.

If your client supports the [Agent Skills](https://agentskills.io/) format, install the entire `vercel-agent-playbook/` checkout using that client's normal skill installation procedure. Review third-party instructions and scripts before use. Nothing here grants an agent credentials or permission.

## Try the offline planner

Requires Python 3.10+, no dependencies, Vercel account, billing, or API key.

```sh
python plan.py build-failed.json
python -m unittest discover -v
```

The fixture recommends reading the **first actionable error in existing build logs**, not redeploying. The planner ranks next steps from a small sanitized status packet. It doesn't ingest logs, connect to Vercel, execute shell commands, set budgets, or independently diagnose real incidents.

## What's inside

- [Triage](triage.md): choose the evidence that matches the failure.
- [Cost controls](costs.md): separate agent allowance, build CPU, hosting and inference.
- [Planner contract](planner.md): run a safe example or submit your own synthetic status flags.

Community project; not affiliated with Vercel. Pricing, flags and platform behavior change. The references link to official docs; live deployment and dollar savings were not tested in this repository.
