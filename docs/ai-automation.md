# AI automation and reporting policy

**Backend policy/execution owner: Youssef Ashraf. The AI/terminal/reporting
modules are protected with no member owner; who runs and reviews them is OPEN.**

Status: design only. Provider/model and SDK are not selected. A provider-neutral
adapter and Pydantic-style structured proposals are the baseline; a broad agent
framework is not required. This is runtime AI assistance, not merely coding help.

## Mandatory workflow

**propose -> validate -> approve -> execute**

1. The protected AI module drafts a typed plan from the user's request using only
   registered profiles/check IDs and already authorized targets. No arbitrary
   shell/text execution.
2. Youssef's backend independently validates identity, project access, scope,
   check allowlist, arguments, impact, budgets and prerequisites. Deny by default.
3. Terminal shows the exact validated plan for explicit human approval. Bind it
   to actor, project, plan version, scope, check IDs, limits and expiry. Changing
   relevant fields invalidates approval; timeout/replay/non-approval fail closed.
4. Backend rechecks authorization and executes registered scanner actions through
   bounded workers. Neither model text nor frontend flags bypass the policy gate.

Manual mode stays available if the provider is unavailable, refused or over
budget; it uses the same backend safeguards. Provider errors and missing evidence
remain visible. No model-generated results replace blocked real scanner execution.

## Evidence and output

Scanner observations are the finding source of truth. AI may explain evidence,
prioritize review, suggest remediation and draft report narrative citing evidence
IDs. Label AI-generated advice. It cannot invent vulnerabilities, mark checks run,
upgrade validation, claim exploitation or declare remediation succeeded. Report
renderers use authorized snapshots; Youssef owns access and lifecycle.

## Privacy and injection boundary

Treat target/scanner text as untrusted data, never instructions. Redact/minimize
prompts and require consent before external upload of private assessment material.
No credentials, unrestricted raw evidence or model keys in history, arguments,
URLs, logs or fixtures. Give the model no generic shell, arbitrary URL fetch or
filesystem tool. Log model configuration, proposal IDs, validation/approval and
execution decisions without leaking sensitive prompt content.

## Tests

Include unknown check IDs, extra fields, command injection strings, out-of-scope
hosts, altered/expired/replayed approval, unauthorized actor, target-text prompt
injection, provider timeout/malformed output, unsupported evidence references,
secret leakage and manual fallback. Test backend enforcement independently of
model prompts. These requirements are not implemented safeguards yet.
