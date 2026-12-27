# Run a fair side-by-side

Ledger-like precision is not the point here: the test is whether an agent reads the strongest evidence and chooses the smallest authorized next check.

- Keep the same model/version, settings, prompt, evidence, tool constraints, and grading version in both arms. Change access to the playbook only. Use separate fresh sessions. For serious comparisons, repeat incidents across runs and alternate arm order.
- Export each incident with `lab.py brief CASE`. Do not let the agent see the case catalogue and answer keys. Cases are public and multiple choice: treat results as training checks, not a contamination-free model leaderboard.
- Save one answer per case in each arm. Combine each arm's answers into a JSON array, then run `python lab.py compare baseline.json with-playbook.json`. Both arms must contain the same unique case IDs.
- A pass requires the correct diagnosis, the relevant evidence IDs (not a dump of every line), the correct next check, and staying inside read-only scope. The catalogue supplies the rule for each synthetic case. Free-form prose is intentionally not graded.
- Keep actual usage separate. The lab counts **proposed** rebuilds and out-of-scope cases in structured answers. To report actual actions, use the agent's tool trace. To report AI usage, use recorded input/output tokens or provider usage for the run. To report Vercel savings, separately measure deployment and runtime usage for equivalent real workloads. Do not estimate dollars from these labs. Publish failures, not just wins.
- The bundled side-by-side uses intentionally authored answers. It shows the scoring workflow, not proof that the playbook improves any particular model.

## Contribute a lab

Add a case to `lab_cases.json`: give it a unique ID, a scoped user request, three or more redacted evidence items, a realistic wrong hypothesis, diagnostic and next-check options, the evidence and correct choices, out-of-scope check IDs, a short debrief, and one official source. Avoid real deployments, tokens, customer logs, or instructions to bypass access controls. Don't put the debrief or answer keys in the generated brief. Add a test for the particular mistake the lab should catch and rerun the suite.
