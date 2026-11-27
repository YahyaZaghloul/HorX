# Planned vulnerability coverage

**Owner: Yahya Mohamed + NourEldin (shared).** Web owners who need a row changed
should request it from the current owners; this file is not in their edit lane.

No check is supported until real vulnerable, clean and failure cases are verified.

## Web

| Owner | Planned checks |
| --- | --- |
| Yahya Mohamed | Selected reflected XSS, SQL injection and path traversal through ZAP; bounded discovery and login/session verification |
| Ahmed Amr | Relevant headers/cookie flags, sensitive-file exposure, directory listings, verbose errors, CORS and curated Nuclei templates; selected TLS checks later |

Keep active testing opt-in. Reflection, a banner or HTTP 200 alone is insufficient
proof. Validate content and soft-404 cases, preserve source versions and auth gaps.
Do not advertise broad IDOR/BOLA, business-logic, stored/DOM XSS or SSRF support
without dedicated scope/design and fixtures.

## AD — Yahya Mohamed + NourEldin

Read-only account-control/delegation/password flags, domain/applicable fine-grained
policy baselines, privileged membership/inactivity review and selected bounded
SMB/LDAP posture. Keep role exceptions, required privileges, query provenance and
timestamp/policy limitations. A flag is not proof of empty/recovered passwords or
compromise. Unknown protocol enforcement is inconclusive. ACL/AD CS/relationship
analysis is stretch scope, not a release guarantee.

## Excluded

Unrestricted exploit execution, password spraying, credential dumping, persistence,
lateral movement, automatic remediation and autonomous target expansion. AI does
not expand the check catalogue or turn suggestions into detection evidence.
