# Website quality loop (v1)

Use for website improvement requests. This extends WEBSITE_TEAM.md, not a replacement. No service runs continuously. GitHub Actions runs a deterministic check on PRs; the working assistant performs the correction loop when asked.

## Start
Read AGENTS.md, WEBSITE_TEAM.md, this file (including Lessons at the end), current source and deployment configuration. Apply every lesson in the brief before work is split. Take a baseline of the affected journey. Record:
- objective, approved facts, exact permitted files (including generated files), out-of-scope work;
- acceptance criteria and baseline observations;
- source commit, time budget, and relevant manual tests.

Use a separate branch. Do not expand the agreed scope to make tests pass. If extra files or a commercial decision are required, report why and obtain approval.

## Execution graph
1. Lead defines brief and scope.
2. Researcher establishes evidence; technical inspection can run in parallel if separately delegated agents are available. Otherwise use separate review passes. No false claims of independence.
3. Writer proposes wording from evidence. Builder implements only accepted changes, regenerates homepage prerender when required, and checks actual diff.
4. Reviewer starts from the brief, evidence and diff, not the builder's verdict. Run the gate and manual checks below.
5. On failure: reproduce it and return only the failing unit to its owner, never the whole batch, with unit, verdict, reason, evidence (file:line or check output) and scope ("fix this file only"). Passing work is not redone. Correct only within scope, rerun affected checks and the gate. Maximum three correction attempts per task; stop earlier if a missing fact, permission or external service prevents verification. Never delete or weaken tests, alter scope or mark unknowns passed to force a result.
6. Lead presents draft PR, actual tests and blockers. Owner alone decides whether to publish. No automatic merge, deployment, payment or external communications.

## Automated gate
From a committed task branch:
    python3 .github/website_quality.py --self-test
    python3 .github/website_quality.py --base "$(git merge-base main HEAD)" --allow index.html

Repeat --allow for each permitted file. For PRs to main, include one exact repository-relative path per line of the PR body, for example:
    Scope: index.html
    Scope: about/index.html

The PR workflow checks changed paths against that declaration; it also detects newly introduced literal tracking parameters (absolute URLs, and relative links in href/src/action) in changed web source and malformed matching JSON-LD blocks. Existing tracking parameters are not grandfathered as acceptable; they are simply not new regressions. The gate does not parse every possible dynamically constructed URL. The declared scope is a transparency check, not proof of owner approval. Inspect the diff against the original brief independently. The workflow runs the copy of the gate on main, so a PR's edits to the gate are self-tested but do not decide that PR's result. Changes to the gate or workflow itself still require explicit scrutiny. No secrets or write permissions are needed for this workflow.

## Required manual acceptance checks
For relevant changes, record PASS, FAIL, NOT TESTED or NOT APPLICABLE, with evidence:
- Scope: actual diff matches original owner request, including generated changes.
- Claims: no invented testimonials, qualifications, guarantees, outcomes or psychometric validity; trace new factual claims to approved evidence.
- Commercial: verify approved current prices, payment terms, destinations, privacy and contact journey; never make a real booking or payment as a test without permission.
- Technical: run prerender check when index copy/layout changes; verify routes, console, links, assets, mobile/desktop and keyboard as relevant; preserve security headers, CDN integrity and configuration.
- Editorial: British English, approved voice and factual specificity; avoid generic claims.
- Final: no known blockers and no mandatory check left untested. If checks cannot run, mark not ready and state what the owner needs to verify.

## Failure-to-learning rule
Record a short public-safe PR note: failure, cause (confirmed or suspected), correction, retest and proposed reusable lesson. Only promote a recurring or consequential confirmed failure to a new rule/test after owner review. A promoted rule is added to Lessons below (or to the gate if a program can check it), so every later brief starts from it. Do not record client information, private conversations, credentials, internal employer material or private business plans in this public repository.

## Measure value
For the first three real tasks record elapsed active time, owner correction count, automated and manual failures, and whether the original acceptance criteria were met. Compare with comparable prior tasks if available; do not invent baselines. If the loop adds time without quality improvement, simplify it.

## Limits
The script is a small deterministic regression gate, not an AI judge or autonomous agent. It does not verify copy quality, factual truth, rendered functionality, actual payment, link availability, branch protection or deployment. A passing check is not publication permission. Review workflow changes separately: a PR can still edit the workflow file itself, and the check only blocks merging if branch protection requires it. No paid service, API key or additional model subscription is required.

## Lessons
Owner-approved constraints from confirmed failures. One line each: date, rule, the failure it came from (PR number). The Lead applies all of them when writing the brief.

(None yet.)
