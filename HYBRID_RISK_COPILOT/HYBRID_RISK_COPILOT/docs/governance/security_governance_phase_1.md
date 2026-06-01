# Security and Governance Controls - Phase 1

## Purpose
Set non-negotiable controls before advanced agentic automation.

## 1) RBAC baseline

| Role | SQL | Graph | Vector docs | Model score | PII access | Rule approval |
|---|---|---|---|---|---|---|
| Analyst | read scoped | read scoped | read scoped | yes | masked | no |
| Senior Analyst | read broader | read broader | read broader | yes | partially unmasked | propose |
| Risk Manager | read broad | read broad | read broad | yes | controlled reveal | approve |
| Admin | operational | operational | operational | operational | controlled | approve |
| Auditor | evidence replay only | replay | replay | replay | masked by default | review only |

## 2) PII masking policy
- Mask by default:
  - name, phone, email, national IDs, exact address
- Allow controlled reveal only with role + purpose code + audit event.
- Response layer must redact PII in model explanations unless policy allows.

## 3) Audit logging minimum
Every request/tool call must log:
1. user_id, role, session_id
2. timestamp and request id
3. tools invoked and query payload fingerprints
4. evidence ids retrieved (sql rows, node ids, doc ids)
5. model id/version + feature snapshot hash
6. final response hash and policy decision

## 4) Hallucination prevention
- No claim without evidence id.
- Deterministic retrieval path for high-stakes workflows.
- If evidence missing/inconsistent: abstain with reason code.
- LLM output post-check against retrieved fields before response.

## 5) Governance workflows
- Rule lifecycle: draft -> evaluate -> approve -> activate.
- Model lifecycle: train -> validate -> register -> deploy -> monitor -> retire.
- Exception workflow for manual overrides with maker-checker control.

## 6) Failure cases and mitigations
1. PII leakage in narrative:
- Mitigation: output redaction middleware + unit tests.
2. Unauthorized tool usage:
- Mitigation: role-based tool policy + deny-by-default.
3. Non-reproducible decision trail:
- Mitigation: immutable audit schema + retention policy.

## Tradeoffs
- Strong controls increase latency and friction.
- Benefit: regulatory safety, incident traceability, and trust in deployment.
