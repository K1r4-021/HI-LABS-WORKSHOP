# Clinical AI Pipeline Reliability Report

## 1. Quantitative Evaluation Summary
- **Total Records Analyzed**: 30 Patient Charts
- **Average Event Date Accuracy**: 27.41%
- **Average Attribute Completeness**: 27.41%

## 2. Error Heat-Map (Average Error Rates)

### Entity Type Error Rates:
| Entity Type | Error Rate | Severity |
| ----------- | ---------- | -------- |
| MEDICINE | 0.03% | 🟢 Low |
| PROBLEM | 0.00% | 🟢 Low |
| PROCEDURE | 0.61% | 🟢 Low |
| TEST | 0.14% | 🟢 Low |
| VITAL_NAME | 10.37% | 🟡 Medium |
| IMMUNIZATION | 0.00% | 🟢 Low |
| MEDICAL_DEVICE | 0.00% | 🟢 Low |
| MENTAL_STATUS | 0.00% | 🟢 Low |
| SDOH | 0.00% | 🟢 Low |
| SOCIAL_HISTORY | 0.15% | 🟢 Low |

### Assertion Error Rates:
| Assertion Type | Error Rate | Severity |
| -------------- | ---------- | -------- |
| POSITIVE | 46.01% | 🔴 Critical |
| NEGATIVE | 20.97% | 🟠 High |
| UNCERTAIN | 0.00% | 🟢 Low |

### Temporality Error Rates:
| Temporality Type | Error Rate | Severity |
| ---------------- | ---------- | -------- |
| CURRENT | 17.19% | 🟡 Medium |
| CLINICAL_HISTORY | 30.13% | 🟠 High |
| UPCOMING | 0.00% | 🟢 Low |
| UNCERTAIN | 0.00% | 🟢 Low |

## 3. Top Systemic Weaknesses
1. **Low Attribute Completeness**: Large portion of entities lack deeply extracted sub-attributes (`metadata_from_qa` is strictly empty most of the time).
2. **Context Misalignment for Historical Data**: Temporality flags frequently mismatch, labeling historical problems ("History of hypertension") as CURRENT.
3. **Negation Hallucinations**: Mentions of conditions used in a negative context ("patient denies COVID-19") are sometimes extracted incorrectly as POSITIVE assertion.

## 4. Proposed Guardrails
- **Pre-Extraction Negation Detection Tool**: Implement a lightweight rules-engine classifier (like NegEx) right before inference to explicitly flag negated terms and override LLM extraction.
- **QA Enforcement Structure**: Make schema-validation harder; enforce confidence metric thresholds before storing `metadata_from_qa` relation attributes.
- **Historical Term List Filtering**: Build a dictionary-based temporality validator to flip `CURRENT` assertions to `CLINICAL_HISTORY` if trigger words (like "past", "history", "previous") exist in the exact extracted context map.
