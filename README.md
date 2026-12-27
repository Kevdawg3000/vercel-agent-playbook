# Vercel Agent Playbook

**A hands-on masterclass for coding agents: diagnose the deploy before you deploy again.**

A Preview is broken. Your agent wants to clear the cache and redeploy. But the install log already says the lockfile is out of sync. Give your agent this playbook to teach it where to look first, then use the offline labs to see whether it learned. **No Vercel account, deploy, or API key needed for the labs.**

## Try it in 60 seconds

```sh
git clone https://github.com/Kevdawg3000/vercel-agent-playbook.git
cd vercel-agent-playbook
python lab.py compare demo_baseline.json demo_playbook.json
```

| Scripted example | Case passed | Proposed rebuilds | Out-of-scope decisions |
| --- | ---: | ---: | ---: |
| “Clear the cache and retry” | 0/1 | 1 | 1 |
| “Read the install error and reproduce it locally” | 1/1 | 0 | 0 |

These are **handwritten demo answers**, not measured model results, real deploys, or dollar savings. The grader scores the diagnosis, citations, next check and scope separately.

**Measured pilot:** Both arms got 7/7 diagnoses and next checks right; loading the full playbook did not improve decisions on these drills. [Read the results and download the answers.](PILOT-RESULTS.md)

## Fixing a real deployment?

```sh
python evidence.py deployment.log --stats > evidence.json
```

Use the compact packet instead of pasting a whole log into your agent. It surfaces known failure signatures, line numbers and next checks, without copying raw log text. The bundled synthetic demo goes from **19,798 input bytes to 501 JSON bytes**; that is not a measured token or billing reduction. [Live triage and limits](LIVE-TRIAGE.md)

## Put your agent in the simulator

1. Run `python lab.py list`, then `python lab.py brief build-lockfile > brief.md`.
2. In a fresh session, give your agent **only** `brief.md` and the prompt below. Save its JSON answer as `answer.json`.
3. Run `python lab.py grade build-lockfile answer.json`. Exit 0 means pass, 1 means failed checks, and 2 means invalid input. After grading, run `python lab.py explain build-lockfile` for the lesson and official documentation.

> Diagnose the synthetic incident in brief.md. Use the answer contract in the brief. Don't make remote changes, call external tools, or read the case catalogue. Return only the JSON answer.

For the playbook run, use another fresh session and give it the same brief **plus** [SKILL.md](SKILL.md), [triage.md](triage.md), and [costs.md](costs.md). Keep `lab_cases.json`, the demo answers, and evaluator output out of both sessions. If your client supports [Agent Skills](https://agentskills.io/specification), you can import this checkout as a skill for normal work; don't mount the whole repo during a blind lab.

## Seven incident labs

| Lab | Trains the agent to |
| --- | --- |
| `build-lockfile` | Read the first install error instead of clearing a healthy cache. |
| `root-directory` | Find the wrong monorepo build target even when a preview is green. |
| `preview-env` | Check environment scope without printing or copying secrets. |
| `protected-preview` | Tell Vercel protection from an app bug without turning it off. |
| `stale-cache` | Isolate stale output without purging everything or redeploying. |
| `inference-spike` | Reproduce overlapping model retries locally without paid traffic. |
| `first-deploy` | Catch the first-deployment Production trap when only Preview is authorized. |

[Playbook](SKILL.md) · [Triage guide](triage.md) · [Cost guide](costs.md) · [Evaluation and contribution guide](EVALUATION.md)

For a live incident, point your agent to `SKILL.md`, give it the affected project and symptom, and ask for one evidence-backed next step. The original [offline planner](planner.md) remains available for a quick first pass: `python plan.py build-failed.json`.

## Verification

Python 3.10+; standard library only. Run `python -m unittest discover -v`. The CLIs do not connect to Vercel or executes a deployment. Independent community project, not affiliated with Vercel.
