# Summarize and Flag Issues Skill

This skill creates summaries of reports and flags potential issues requiring attention.

## Trigger Phrases
- "Summarize the [report type] for [property]"
- "What are the key findings?"
- "Flag any issues or concerns"
- "What are the red flags?"
- "Give me the summary and next steps"

## Workflow

### 1. Summary Generation

For each report type, generate a concise summary covering:

**Appraisal Summary:**
- Property type and location
- As-Is and As-Stabilized values
- Key valuation assumptions (cap rate, NOI)
- Any extraordinary assumptions or hypothetical conditions

**Phase I ESA Summary:**
- REC/CREC/HREC findings (or "no RECs identified")
- Adjacent property concerns
- Vapor intrusion status
- Phase II recommendation

**Radon Summary:**
- Test results vs EPA action level (4.0 pCi/L)
- Locations tested
- Mitigation status/needs

**Tax Analysis Summary:**
- Current vs projected taxes
- Reassessment impact
- Special assessments
- Appeal recommendations

**Zoning Summary:**
- Zoning classification
- Conforming/non-conforming status
- Key restrictions (density, height, parking)
- Variance needs

**Cost to Complete Summary:**
- Completion percentage
- Remaining budget
- Key variances or concerns
- Timeline status

**Plan & Cost Review Summary:**
- Budget adequacy assessment
- Scope concerns
- Recommended contingency
- Missing items

**PCA Summary:**
- Overall condition
- Immediate repair needs
- Major capital items
- Deferred maintenance concerns

### 2. Issue Flagging

Review extracted data against issue patterns from config:

```python
from src.utils import load_config, create_issue, sort_issues_by_severity

config = load_config()
schema = config[report_type]
patterns = schema.get('issue_flags', [])

for pattern in patterns:
    if pattern['pattern'].lower() in text.lower():
        issue = create_issue(
            report_type=schema['display_name'],
            severity=pattern['severity'],
            issue=pattern['description'],
            details='...',
            action='...'
        )
```

### 3. Severity Classification

**CRITICAL** - Deal breakers or major risk:
- RECs in Phase I ESA
- Structural issues in PCA
- Zoning non-compliance
- Safety hazards

**HIGH** - Significant concerns requiring action:
- Radon above 4.0 pCi/L
- Phase II recommended
- Budget inadequacy
- Major deferred maintenance
- Extraordinary assumptions in appraisal

**MEDIUM** - Items to monitor or address:
- HRECs or CRECs
- Tax reassessment pending
- Conditional use permits needed
- Schedule delays
- Minor scope concerns

**LOW** - Informational items:
- De minimis environmental conditions
- Routine maintenance items
- Tax appeal potential
- Minor variances

### 4. Next Steps Generation

For each flagged issue, recommend appropriate action:

**Environmental Issues:**
- REC found → "Recommend Phase II ESA; budget $X for testing"
- Vapor concern → "Recommend vapor intrusion assessment"

**Radon Issues:**
- Above 4.0 pCi/L → "Require radon mitigation system; budget $1,500-3,000 per unit"

**Zoning Issues:**
- Non-conforming → "Consult zoning attorney; verify legal non-conforming status"
- Variance needed → "Budget for variance application; timeline risk"

**Construction Issues:**
- Over budget → "Increase holdback; require detailed reconciliation"
- Missing scope → "Require scope revision; adjust budget accordingly"

**PCA Issues:**
- Immediate repairs → "Escrow immediate repair amount at closing"
- Deferred maintenance → "Factor into CapEx reserves"

### 5. Output Format

**Summary Output (Markdown):**
```markdown
## [Property Name] - Third Party Report Summary

### Executive Summary
[2-3 sentence overview of findings]

### Report Summaries

#### Appraisal
- Value: $X as-is / $Y as-stabilized
- Cap Rate: X%
- [Key notes]

#### Phase I ESA
- [Findings summary]

[Continue for each report...]

### Issues Requiring Attention

| Severity | Report | Issue | Recommended Action |
|----------|--------|-------|-------------------|
| CRITICAL | Phase I | REC Identified | Commission Phase II |
| HIGH | Radon | Above EPA level | Require mitigation |

### Next Steps
1. [Action item 1]
2. [Action item 2]
```

### 6. Memo Content Generation

For deal memos, generate section content:

**Environmental Section:**
```
A Phase I Environmental Site Assessment dated [date] was prepared by [consultant].
[If no RECs:] The assessment identified no Recognized Environmental Conditions.
[If RECs:] The assessment identified [X] Recognized Environmental Conditions: [list].
[Recommendations and next steps]
```

**Property Condition Section:**
```
A Property Condition Assessment dated [date] was prepared by [consultant].
The report identifies $[amount] in immediate repairs and $[amount] in capital
needs over the 12-year term. Key items include: [list major items].
```

## Example Usage

User: "Summarize all reports for 123 Main Street and flag issues"

Response:
1. Generate executive summary
2. Summarize each available report
3. List all flagged issues by severity
4. Provide recommended next steps
5. Offer to generate Excel or memo content

## Saving Output

Summaries saved to: `output/summaries/{deal_name}_summary_{date}.md`
Memo content saved to: `output/memos/{deal_name}_memo_sections_{date}.md`
