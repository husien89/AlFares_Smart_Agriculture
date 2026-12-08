
cd /opt/alfaris/repo

mkdir -p docs/ai

if [ -e docs/ai/DATASET_CONTROL_REGISTER.md ]; then
    echo "الملف موجود مسبقاً؛ لن يتم استبداله."
else
cat > docs/ai/DATASET_CONTROL_REGISTER.md <<'EOF'
# Dataset Security and Governance Control Register

Project: Al-Fares Smart Agriculture
Policy: docs/ai/DATASET_POLICY.md
Register Version: 1.0

## 1. Status Definitions

- REQUIRED: Requirement documented, implementation not established.
- IMPLEMENTED: Implementation exists but has not passed verification.
- TESTED: Relevant tests passed.
- VERIFIED: Evidence reviewed and accepted.
- FAILED: Control does not satisfy its requirement.
- EXEMPTED: Approved, documented, time-limited exception.

Initial status for all controls: REQUIRED.

## 2. Original Image Integrity

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| IMG-001 | Preserve original image bytes unchanged | CRITICAL | REQUIRED |
| IMG-002 | Calculate SHA-256 on ingestion | CRITICAL | REQUIRED |
| IMG-003 | Verify checksum on retrieval | CRITICAL | REQUIRED |
| IMG-004 | Store derivatives separately | HIGH | REQUIRED |
| IMG-005 | Link derivatives to original identifiers | HIGH | REQUIRED |
| IMG-006 | Detect corrupted and incomplete uploads | HIGH | REQUIRED |
| IMG-007 | Prevent unauthorized original replacement | CRITICAL | REQUIRED |

## 3. Metadata and Privacy

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| META-001 | Validate image metadata schema | HIGH | REQUIRED |
| META-002 | Preserve original metadata | HIGH | REQUIRED |
| META-003 | Sanitize approved sharing derivatives | HIGH | REQUIRED |
| META-004 | Prevent unauthorized location disclosure | CRITICAL | REQUIRED |
| META-005 | Record metadata changes | HIGH | REQUIRED |
| META-006 | Apply data classification | HIGH | REQUIRED |

## 4. Annotation and Scientific Review

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| ANN-001 | Distinguish suspected and confirmed labels | CRITICAL | REQUIRED |
| ANN-002 | Record annotation source and reviewer | HIGH | REQUIRED |
| ANN-003 | Preserve annotation history | HIGH | REQUIRED |
| ANN-004 | Require expert review for confirmed diagnoses | CRITICAL | REQUIRED |
| ANN-005 | Preserve uncertainty and disagreement | HIGH | REQUIRED |

## 5. Licensing and Provenance

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| LIC-001 | Record image source | HIGH | REQUIRED |
| LIC-002 | Verify permitted usage rights | CRITICAL | REQUIRED |
| LIC-003 | Separate analysis and training permissions | CRITICAL | REQUIRED |
| LIC-004 | Block unauthorized redistribution | CRITICAL | REQUIRED |
| PROV-001 | Maintain image provenance | HIGH | REQUIRED |
| PROV-002 | Record custody events | HIGH | REQUIRED |
| PROV-003 | Preserve source verification status | HIGH | REQUIRED |

## 6. Dataset Quality and Integrity

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| DATA-001 | Validate image quality for intended task | HIGH | REQUIRED |
| DATA-002 | Detect exact duplicates | HIGH | REQUIRED |
| DATA-003 | Review near-duplicate leakage | HIGH | REQUIRED |
| DATA-004 | Validate train/validation/test separation | CRITICAL | REQUIRED |
| DATA-005 | Report class distribution | HIGH | REQUIRED |
| DATA-006 | Report geographic and environmental coverage | HIGH | REQUIRED |
| DATA-007 | Version dataset manifests | CRITICAL | REQUIRED |
| DATA-008 | Preserve dataset change history | HIGH | REQUIRED |

## 7. Quarantine and Incident Handling

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| QUAR-001 | Isolate suspicious images | CRITICAL | REQUIRED |
| QUAR-002 | Block quarantined data from training | CRITICAL | REQUIRED |
| QUAR-003 | Require authorized quarantine release | HIGH | REQUIRED |
| QUAR-004 | Track affected datasets and models | HIGH | REQUIRED |
| INC-001 | Record security and data incidents | HIGH | REQUIRED |

## 8. Transfer and API Security

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| TRANS-001 | Use authenticated encrypted transfers | CRITICAL | REQUIRED |
| TRANS-002 | Verify transferred checksums | CRITICAL | REQUIRED |
| TRANS-003 | Prevent incomplete uploads becoming available | HIGH | REQUIRED |
| API-001 | Authenticate protected endpoints | CRITICAL | REQUIRED |
| API-002 | Enforce object-level authorization | CRITICAL | REQUIRED |
| API-003 | Apply rate and resource limits | HIGH | REQUIRED |
| API-004 | Restrict bulk exports | HIGH | REQUIRED |

## 9. Storage, Database, and Secrets

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| DB-001 | Enforce database access restrictions | CRITICAL | REQUIRED |
| DB-002 | Enforce relational integrity | HIGH | REQUIRED |
| DB-003 | Version database migrations | HIGH | REQUIRED |
| SEC-001 | Keep production secrets outside source code | CRITICAL | REQUIRED |
| SEC-002 | Restrict key access | CRITICAL | REQUIRED |
| SEC-003 | Support credential revocation | HIGH | REQUIRED |
| SEC-004 | Scan repository for exposed secrets | HIGH | REQUIRED |

## 10. Backup, Monitoring, and Recovery

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| BACK-001 | Back up original images and metadata | CRITICAL | REQUIRED |
| BACK-002 | Verify backup integrity | CRITICAL | REQUIRED |
| BACK-003 | Test restoration | CRITICAL | REQUIRED |
| MON-001 | Record critical security events | HIGH | REQUIRED |
| MON-002 | Detect checksum mismatches | CRITICAL | REQUIRED |
| MON-003 | Alert on unauthorized exports | HIGH | REQUIRED |
| REC-001 | Document recovery objectives | HIGH | REQUIRED |
| REC-002 | Test recovery procedures | HIGH | REQUIRED |

## 11. Model and Release Governance

| Control ID | Requirement | Priority | Status |
|---|---|---|---|
| AI-001 | Trace each model to its dataset version | CRITICAL | REQUIRED |
| AI-002 | Maintain independent evaluation data | CRITICAL | REQUIRED |
| AI-003 | Evaluate per-class performance | HIGH | REQUIRED |
| AI-004 | Reject unsupported or unknown cases safely | CRITICAL | REQUIRED |
| REL-001 | Require release manifests | HIGH | REQUIRED |
| REL-002 | Verify release artifact integrity | HIGH | REQUIRED |
| REL-003 | Block releases with critical failed controls | CRITICAL | REQUIRED |
| REL-004 | Maintain rollback capability | HIGH | REQUIRED |

## 12. Evidence Register

For each control, record:

- Control ID.
- Implementation file or operational procedure.
- Test file and test identifier.
- Latest test result.
- Evidence reference.
- Reviewer.
- Verification date.
- Outstanding work.
- Exception identifier and expiry, if applicable.

## 13. Governance Rules

- Do not change a control status without evidence.
- Code presence alone does not establish verification.
- A passing test does not prove every production configuration is secure.
- Critical failures block release.
- Exceptions require an owner, justification, scope, approval, and expiry.
- Review this register whenever the dataset policy or implementation changes.

## 14. Current Register Declaration

This register defines required controls.

No control is declared implemented, tested, or verified by this document alone.
EOF
fi
