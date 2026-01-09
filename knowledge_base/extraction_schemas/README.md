# Extraction Schemas

This folder contains extraction patterns and examples for each report type.

## Purpose
- Store successful extraction patterns from past reports
- Provide examples of extracted data formats
- Help Claude learn organization-specific terminology and formats

## Structure

```
extraction_schemas/
├── appraisal/
│   ├── example_1.yaml       # Extracted data from past appraisal
│   └── patterns.yaml        # Regex patterns that worked
├── phase_i_esa/
│   ├── example_1.yaml
│   └── patterns.yaml
├── radon/
├── tax_analysis/
├── zoning/
├── cost_to_complete/
├── plan_cost_review/
└── pca/
```

## Adding Examples

When you successfully parse a new report, save the extracted data here:

```yaml
# Example: appraisal/riverside_apartments.yaml
property_address: "123 Riverside Drive, Austin, TX 78701"
effective_date: "2024-01-15"
as_is_value: 15000000
as_stabilized_value: 17500000
cap_rate: 0.055
noi: 825000
property_type: "Multifamily"
total_units: 120
year_built: 1985
appraiser: "Smith Appraisal Group"

# Notes on extraction:
# - Value found on page 3 in "Certification" section
# - Cap rate in "Income Approach" section page 45
# - Used label "As-Is Market Value:" to locate value
```

## Custom Patterns

If standard extraction doesn't work for certain report formats, document working patterns:

```yaml
# Example: appraisal/patterns.yaml
value_patterns:
  - label: "As-Is Market Value"
    pattern: 'As-Is Market Value[:\s]*\$?([\d,]+)'
  - label: "Market Value As Is"
    pattern: 'Market Value As Is[:\s]*\$?([\d,]+)'

cap_rate_patterns:
  - label: "Overall Cap Rate"
    pattern: 'Overall (?:Cap|Capitalization) Rate[:\s]*([\d.]+)%?'
```

## Best Practices

1. **Be specific**: Include page numbers and section names where data was found
2. **Note variations**: Different consultants format reports differently
3. **Track failures**: Note what didn't work so patterns can be improved
4. **Include context**: Note any unusual aspects of the report
