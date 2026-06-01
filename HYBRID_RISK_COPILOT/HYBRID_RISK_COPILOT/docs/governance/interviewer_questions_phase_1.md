# Interviewer Questions - Phase 1

Use these during mock interviews or architecture reviews.

## A) Canonical modeling
1. Why is a canonical model required before graph/vector integration?
2. What is the cost of over-normalizing canonical entities?
3. How do you govern semantic changes to entity definitions?

## B) Entity resolution and ID crosswalk
1. Why can deterministic matching alone fail in banking datasets?
2. What confidence threshold policy would you choose and why?
3. How do you design reversible merge decisions?
4. How do you test false positive vs false negative merge risk?

## C) Data contracts and quality
1. Which data quality checks are mandatory before model scoring?
2. How do you set freshness SLA differently for payments vs analyst notes?
3. What happens when P0 contract checks fail during business hours?

## D) Governance and security
1. What fields are always masked and why?
2. How do you preserve explainability while masking PII?
3. What audit fields are needed to replay a decision 6 months later?

## E) Retrieval safety
1. Why enforce deterministic tool routing for high-stakes requests?
2. How does evidence-grounding reduce hallucination risk vs vanilla RAG?
3. How do you handle conflicting SQL and graph evidence in one response?

## F) Tradeoffs and failure handling
1. Which controls increase latency most and how do you offset that?
2. If policy blocks a response, what is the fallback UX for analysts?
3. What metrics prove Phase 1 actually improved downstream quality?

## Answer quality checklist
A strong answer should include:
- risk prevented
- tradeoff accepted
- monitoring metric
- fallback plan
