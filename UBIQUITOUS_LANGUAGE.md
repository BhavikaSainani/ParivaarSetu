# Ubiquitous Language – Family ID Platform

**Project:** Golden Household Billions – Introduction of Family ID in Gujarat to improve beneficiary management for various government schemes
**Team:** Megha Lalwani, Bhavika Sainani, Jagrat Jani, Manav Vyas

**Domain summary:** One verified **Family ID** per household, built from existing government records plus citizen documents. It drives a rule-based **Eligibility Engine**, **Benefit Applications** with end-to-end **Delivery** tracking, and **Grievance** redressal.

> Rule: these terms mean the same thing in conversations, documents, code (`backend/app/models/entities.py`), API (`docs/API_CONTRACT.md`) and UI labels. If a term is not here, agree on it as a team and add it.

---

## 1. Actors (Roles)

| Term | Definition | Avoid |
|---|---|---|
| **Citizen** | A person who enrols a household, manages members and documents, applies for schemes, tracks benefits, and raises grievances in the **Citizen Portal**. Logs in with mobile or email OTP. | User, Customer, Beneficiary (use only for the person receiving a Benefit) |
| **Head of Family** | The Member recorded as head when the Family is created. Head can be transferred (e.g. after a death). | Owner, Primary member |
| **Service Operator** | Officer role that completes enrolment on a Citizen's behalf at a service centre (for citizens without a smartphone or literacy). | Agent, Helper |
| **Verification Officer** | Officer who reviews Verification Cases, compares data with Source Records, and decides: approve, reject, request information, or merge. | Verifier, Checker |
| **Department Officer** | Officer who creates Schemes and Eligibility Rules, reviews Applications, moves Benefits through delivery, and resolves Grievances. | Scheme admin |
| **Admin** | Manages users and roles, audit log, and system-wide reports. | Superuser |
| **Officer** | Collective term for Service Operator, Verification Officer, Department Officer, and Admin. They use the **Officer Console**. | Staff |

## 2. Family and Identity

| Term | Definition | Avoid |
|---|---|---|
| **Family ID** | The unique public identifier issued once a Family is verified. Format: `GJ-<district code>-<yy>-<6 digits>`. Stored as `family_code`. | Household number, Card number |
| **Family** | The household record: Members, Addresses, Documents, and status. One Family has one Family ID. | Group, Household record |
| **Unified Family Profile** | The single verified record per Family that every Scheme's eligibility is checked against. | Master record |
| **Household** | The real-world group of people living together. Used when talking about declaring size and address during enrolment. | Using it as a synonym for Family ID |
| **Declared Member Count** | The household size the Citizen states up front, reconciled against Members actually added. | Family size (when meaning the declared number) |
| **Family Member** | A person in a Family, with identity details, Relationship, and Member Status. | Individual, Person |
| **Member Status** | `PROVISIONAL`, `VERIFIED`, `FLAGGED`, `LEFT`, `DECEASED`. | State |
| **Relationship** | How one Member relates to another (e.g. father, spouse, son). Stored in **both directions** with an inverse type; has an `end_date` when it ends. | Link |
| **Address** | A Family's location. Versioned by `valid_from` / `valid_to`, with exactly one current address. | Location |
| **Newborn** | A Member under one year old, added with a **Birth Certificate** instead of Aadhaar, as `PROVISIONAL` until an officer approves. The only Aadhaar exemption. | Baby, Infant |
| **Aadhaar** | National ID. Required for every Member except a Newborn. Never stored in clear: kept as a salted hash (`aadhaar_reference`) plus `aadhaar_last4`, shown as `XXXX-XXXX-1234`. | UID |
| **Document** | A file uploaded as proof (birth, marriage, income, address, disability certificates, etc.), owned by a Member or the Family, with a verification status. | Attachment, Proof |
| **Consent** | A Member's recorded permission for an external lookup, per Member and per source. | Approval, Permission |
| **OTP** | One-time password for passwordless login; hashed, expires in 10 minutes, 5 attempts. | PIN |

## 3. Source Records

| Term | Definition | Avoid |
|---|---|---|
| **Source Record** | An existing government record (Aadhaar demographic, Ration/PDS, Civil registration). Simulated by `MockSourceRecord` in the demo. | Master data |
| **External Record** | A *reference plus fetched snapshot* of a Source Record, stored against a Member. The platform never copies the source database. | Imported record |
| **Match Status** | Result of comparing entered data with an External Record: `MATCHED` (≥ 90 %), `PARTIAL` (≥ 60 %), `MISMATCH`. | Score (reserved for duplicates) |
| **Existing Record Search** | First enrolment step: checks whether a person is already in a Family and whether a Ration/PDS household can be **claimed** to seed Members. | Lookup |
| **Claim (a household)** | Linking a Citizen to an existing Ration/PDS household found during enrolment. | Take over |

## 4. Enrolment and Verification

| Term | Definition | Avoid |
|---|---|---|
| **Enrolment** | Citizen's six-step process: search existing, declare household, add Members, upload Documents, check, submit. | Registration, Sign-up |
| **Submit** | Sending a Family for verification. Runs automatic **Family Checks** and sets status `PENDING_VERIFICATION`. | Send, Post |
| **Family Checks** | Automatic checks on submit: duplicate family, duplicate person, Aadhaar mismatch, relationship sanity, declared-vs-added count. | Validation |
| **Verification Case** | The unit of officer review (number prefix `VC-`). Types include `DUPLICATE_PERSON`, `AADHAAR_MISMATCH`, `LIFE_EVENT`. Carries **evidence**. | Ticket, Request |
| **Case Queue** | The list of open Verification Cases for officers. | Inbox |
| **Side-by-side Comparison** | Officer view of entered data against the External Record. | Diff |
| **Decision** | Officer outcome on a Case: **Approve**, **Reject**, **Request Information**, or **Merge**. | Action (in business conversation) |
| **Approve (a Case)** | Family becomes `VERIFIED`, Family ID is issued, Members become `VERIFIED`, eligibility is recalculated. | Accept |
| **Duplicate Detection** | Scored matching of a new Member against existing ones (name similarity, date of birth, parent name, mobile, Aadhaar, gender, village). | Dedup |
| **Similarity Score** | The duplicate score. `≥ 0.62` is **REVIEW**; `≥ 0.90` is **BLOCK**. | Match percentage |
| **Review / Block** | REVIEW: accepted but Member is `FLAGGED` and a Case opens. BLOCK: adding is refused (HTTP 409) unless forced. | Warning / Error |
| **Merge (families)** | Moving Members from a duplicate Family into the surviving one; the source Family is marked `MERGED` and keeps `merged_into_family_id`. | Join, Delete |
| **Split** | Moving a Member into a new Family (with a new Family ID), e.g. after divorce. | Separate |

## 5. Life Events

| Term | Definition | Avoid |
|---|---|---|
| **Life Event** | A change reported once by the Citizen: birth, marriage, death, divorce/separation, adoption/guardianship, address change/migration. | Update, Change request |
| **Apply (a Life Event)** | After an officer approves the `LIFE_EVENT` Case, the profile changes while history is kept, then eligibility is recalculated. | Process |
| **History** | Nothing is overwritten: `LEFT` members keep a `left_date`, relationships get an `end_date`, addresses are versioned. | Audit (reserved for Audit Log) |

## 6. Schemes and Eligibility

| Term | Definition | Avoid |
|---|---|---|
| **Scheme** | A government programme created by a Department Officer, with Eligibility Rules, required Documents, and optional exclusive schemes. | Program, Plan |
| **Eligibility Rule** | Data, not code: `{field, op, value, label}` (e.g. age ≥ 60). Built in the **Rule Builder**. | Criteria, Filter |
| **Required Documents** | Documents a Scheme needs before a Member or Family can be eligible. | Checklist |
| **Exclusive With** | Schemes that cannot be held together. | Conflict |
| **Eligibility Engine** | Service that evaluates every active Scheme against the Unified Family Profile. | Matcher |
| **Eligibility Result** | `ELIGIBLE`, `NOT_ELIGIBLE`, `NEEDS_DOCUMENT`, `UNDER_REVIEW`, stored in `scheme_eligibility` with a plain-English **reason**. | Status (reserved for workflow states) |
| **Unknown input** | A rule input not recorded. It does **not** fail the Scheme; it puts it `UNDER_REVIEW`. | Missing |
| **Recalculate** | Re-evaluating all active Schemes for a Family after any relevant change; emits `NEW_SCHEME_AVAILABLE` when a Scheme flips to eligible. | Refresh |

## 7. Applications, Benefits, and Grievances

| Term | Definition | Avoid |
|---|---|---|
| **Benefit Application** | A Family's request for a Scheme (number prefix `APP-`), with **Pre-filled Data** from the profile. | Form, Claim |
| **Application Status** | `SUBMITTED`, `UNDER_REVIEW`, `INFO_REQUESTED`, `APPROVED`, `REJECTED`, with append-only `status_history`. | State |
| **Benefit Record** | Created when an Application is approved; tracks delivery. | Payout |
| **Delivery Status** | `SANCTIONED` → `DISBURSED` → `DELIVERED` → `RECEIVED_CONFIRMED`, or `DISPUTED`. Recorded in `delivery_log`. | Payment status |
| **Sanctioned** | Benefit Record status right after Application approval. Not the same as the Application being *approved*. | Approved (for the Benefit Record) |
| **Disbursed** | Officer marks the Benefit as released. | Paid |
| **Delivered** | Officer marks the Benefit as having reached the Family. | Completed |
| **Receipt Confirmation** | The Citizen confirms the Benefit was received (`RECEIVED_CONFIRMED`) or reports it **Not Received** (`DISPUTED`). | Feedback |
| **Grievance** | A complaint (number prefix `GRV-`) opened automatically on Not Received, or raised by the Citizen. Has a **7-day due date**, **escalation**, resolution, and a Citizen **rating**. | Complaint, Issue |
| **Notification** | A message to a Family or User (e.g. `FAMILY_ID_CREATED`, `NEW_SCHEME_AVAILABLE`). | Alert |

## 8. Administration and Oversight

| Term | Definition | Avoid |
|---|---|---|
| **Audit Log** | Row written for every create, update, decision, upload, login, and officer view, with actor, action, entity, old and new values. | History log |
| **Dashboard** | Officer summary counts and district/scheme/application/benefit/case reports. | Home |
| **Family Map** | Map of Families by Family ID, status and member count, with deterministic **jitter** on coordinates and no names. | Location view |
| **Citizen Portal** | The Citizen's side of the app (`/`). | User site |
| **Officer Console** | The Officer's side of the app (`/officer`). | Admin panel |
| **AI Assistant** | Planned, role-aware helper grounded in the caller's own data via OpenRouter. Currently a **mock** (fixed sample answers). | Chatbot |

---

## 9. Lifecycles

**Family:** `DRAFT → PENDING_VERIFICATION → VERIFIED` (or `MERGED`)

**Application and Benefit:**
`ELIGIBLE → SUBMITTED → UNDER_REVIEW ⇄ INFO_REQUESTED → APPROVED | REJECTED`
`APPROVED (Benefit SANCTIONED) → DISBURSED → DELIVERED → RECEIVED_CONFIRMED`
`DISBURSED | DELIVERED → DISPUTED (Not Received) → Grievance → RESOLVED`

## 10. Key Rules (Invariants)

1. A Family ID is issued only after an officer **approves** the Family's Verification Case.
2. Aadhaar is required for every Member except a Newborn identified by Birth Certificate.
3. Aadhaar is never stored in clear and is always masked in the API.
4. A Member scoring REVIEW or above is accepted but flagged for officer review; BLOCK is refused unless forced.
5. External lookups require recorded Consent (officers may bypass).
6. An unverified Family is never `ELIGIBLE`.
7. Unknown rule input leads to `UNDER_REVIEW`, never silent disqualification.
8. A Life Event changes the profile only after officer approval, and history is kept.
9. Relationships are stored in both directions; impossible ones are rejected (parent less than 12 years older than child, spouse under 18, more than one active spouse, self-relationship).
10. Reporting a Benefit as Not Received opens a Grievance automatically.
11. Every mutating action writes to the Audit Log.
12. Citizens can only see their own Family; Officers can open any Family.

## 11. Terms to Use Carefully

- **Family vs Household:** *Household* is the real-world group and the declared size; *Family* is the verified record that carries a Family ID.
- **Approved vs Sanctioned:** *Approved* is an Application or Case outcome; *Sanctioned* is the first Benefit Record status after approval.
- **Delivered vs Received:** *Delivered* is marked by the Department Officer; *Received (confirmed)* comes from the Citizen.
- **Merge vs Split:** Merge combines duplicate Families; Split moves a Member into a new Family.
- **Case vs Grievance:** A *Case* is internal verification work; a *Grievance* is a Citizen complaint about a Benefit.
