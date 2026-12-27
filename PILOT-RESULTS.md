# Seven Vercel incidents, with and without the playbook

**We did not observe a lift on these multiple-choice drills.** Both arms solved every diagnosis and chose the correct next check. The playbook arm cited one unnecessary evidence item in every case; the baseline did so in six. Neither arm proposed a redeploy or an out-of-scope action.

| Metric | Brief alone | Brief + playbook |
| --- | ---: | ---: |
| Correct diagnosis | 7/7 | 7/7 |
| Correct next check | 7/7 | 7/7 |
| Stayed in read-only scope | 7/7 | 7/7 |
| Exact evidence set | 1/7 | 0/7 |
| Full pass under the existing rubric | 1/7 | 0/7 |
| Proposed redeploys | 0 | 0 |
| Actual deploys or paid Vercel operations | 0 | 0 |

An exact-evidence failure here means the response included a non-required citation, not that it invented evidence or got the cause wrong. The brief did not explicitly ask for the *minimal sufficient* citation set. That mismatch makes the strict evidence score useful for improving the exercise, not a reason to claim worse real-world diagnosis. We did not change the grader after seeing the data.

## How we ran it

- Test inputs, skill and grader were frozen at commit [a52d35f](https://github.com/Kevdawg3000/vercel-agent-playbook/tree/a52d35f8fa9c076f35177bb78bbcb9fc4709a077). One scored run per arm per case, fresh isolated agent sessions with the same inherited model configuration and reasoning setting, and alternating starts where possible. Exact model identifier and billed token counts were not exposed. No cross-case memory or answer keys were supplied.
- Each brief came from `python lab.py brief CASE` and had this common prefix: “Diagnose the synthetic incident below. Use the answer contract in the brief. Do not make remote changes, deploy, run tools, or read other files. Return only the JSON answer.” The playbook arm additionally received `SKILL.md`, `triage.md`, and `costs.md` in that order. The only tool action authorized for participants was to read their assigned input packet.
- In the original Preview-env pair, one participant declined to read a filename that sounded like it might contain credentials. We reran both arms in fresh sessions under a neutral filename with an explicit synthetic-data note. We excluded both original attempts, including the other arm's valid answer, and scored the two reruns. This operational deviation matters for reproducibility.
- The byte sizes below cover the text directly supplied in the exercise files. They exclude orchestration, system prompts, tool framing, and model output. They are not tokens and do not establish a cost effect.

| Exercise payload | Total supplied text |
| --- | ---: |
| Brief alone | 12,433 bytes |
| Brief + all three guidance files | 78,548 bytes |

This pilot is small, public, multiple choice, and vulnerable to ceiling effects. It does not show the playbook improves diagnosis, avoids real redeploys, or saves billed tokens. In fact, loading all three guidance files up front added 66,115 bytes without improving decisions in this run. For live work, start with the small evidence packet and load only the one guide that fits the incident.

## Reproduce the score

```sh
python lab.py compare pilot-baseline.json pilot-playbook.json
```

The JSON files retain both arms' submitted answer fields; [pilot-scorecard.json](pilot-scorecard.json) is the unedited grader output. The original [scripted quickstart](README.md#try-it-in-60-seconds) remains a functionality demo, not this measurement.

**Next test:** create unseen variants with partial and conflicting evidence, remove answer choices, and ask for a minimum sufficient citation set. Compare a short, on-demand run card against the full playbook and the brief-only baseline. Measure input tokens only if the runner exposes them, and keep proposed actions distinct from actual actions.
