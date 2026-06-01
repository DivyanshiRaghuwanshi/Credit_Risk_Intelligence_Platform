# Canonical Entity Model - Phase 1

## Purpose
Create one consistent business definition layer across SQL, Neo4j, vector metadata, and ML features.

## Core Principle
One business concept must map to exactly one canonical entity definition, even if many source systems store variants.

## Canonical Entities

### 1) Customer
- Canonical key: `customer_gid`
- Source anchors: `SK_ID_CURR`, bureau-linked IDs, application IDs
- Core attributes:
  - demographics (age band, family count)
  - income and affordability attributes
  - segment and geography
- Why:
  - Central risk decision unit
  - Needed across SQL retrieval, graph traversal, and scoring

### 2) Loan
- Canonical key: `loan_gid`
- Source anchors: `SK_ID_PREV`, bureau account references
- Core attributes:
  - product type, principal, annuity, tenure
  - current state (active, closed, defaulted)
- Why:
  - Risk is often loan-level and then aggregated to customer-level

### 3) Application
- Canonical key: `application_gid`
- Source anchors: current + previous application records
- Core attributes:
  - requested amount, decision status, decision time
- Why:
  - Fraud and credit intent patterns often surface at application level

### 4) BureauRecord
- Canonical key: `bureau_record_gid`
- Source anchors: `SK_ID_BUREAU`
- Core attributes:
  - external debt, overdue days, active flags, end-date signals
- Why:
  - Independent external credit behavior signal

### 5) InstallmentEvent
- Canonical key: `installment_event_gid`
- Source anchors: installment payment row keys
- Core attributes:
  - due date, payment date, amount due/paid, delay days
- Why:
  - Behavior-level delinquency trajectory and payment stress

### 6) Device
- Canonical key: `device_gid`
- Source anchors: future connectors / fraud systems
- Core attributes:
  - device fingerprint hash, risk flags
- Why:
  - Multi-customer linkage and fraud-ring detection

### 7) Employer
- Canonical key: `employer_gid`
- Source anchors: organization normalization from application data
- Core attributes:
  - employer type, sector, stability indicators
- Why:
  - Macro + occupational risk context

### 8) Region
- Canonical key: `region_gid`
- Source anchors: home/registration/work regions
- Core attributes:
  - geography hierarchy, population/rating attributes
- Why:
  - Segment-level concentration and localized stress signals

### 9) AnalystDocument
- Canonical key: `doc_gid`
- Source anchors: note/report/case ids
- Core attributes:
  - text content, source type, created time, author role
- Why:
  - Unstructured evidence for semantic retrieval

## Canonical Naming Rules
1. IDs end with `_gid` for canonical keys.
2. Time columns are UTC and suffixed `_ts`.
3. Rates are decimal fractions (`0.13`) not percentages (`13`).
4. Feature columns use snake_case and unit-safe names.

## Storage Mapping Guidance
- PostgreSQL: strong normalized fact tables + materialized marts.
- Neo4j: node labels mirror canonical entities, relationship types from relationship schema.
- Vector index metadata: always include `customer_gid`, `loan_gid` (when present), `region_gid`, `segment`, `doc_type`, `event_ts`.

## Tradeoffs
- Benefit: consistent retrieval and lower hallucination risk.
- Cost: upfront modeling effort and governance overhead.

## Failure Cases if Not Enforced
- Incorrect joins between similarly named columns.
- Conflicting graph and SQL truths.
- Model feature drift due to inconsistent semantics.
