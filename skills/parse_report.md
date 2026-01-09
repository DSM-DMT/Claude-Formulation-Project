# Parse Report Skill

This skill parses real estate PDF reports and extracts structured data.

## Trigger Phrases
- "Parse the [report type] report"
- "Extract data from [filename]"
- "Process the reports in the input folder"
- "Read the [report type] for [deal name]"

## Workflow

### 1. Identify Report(s) to Process
- Check `input/` folder for PDF files
- Or use the specific file path provided by user
- Identify report type using `src/pdf_parser.py:identify_report_type()`

### 2. Extract Text from PDF
```python
from src.pdf_parser import extract_text_from_pdf, get_pdf_metadata

text = extract_text_from_pdf(pdf_path)
metadata = get_pdf_metadata(pdf_path)
```

### 3. Load Extraction Schema
```python
from src.utils import load_config, get_report_schema

config = load_config()
schema = get_report_schema(report_type, config)
```

### 4. Extract Key Fields
Using the schema's `key_fields`, extract each field from the text:

For each field:
1. Search for the field name or related labels in the text
2. Use regex patterns to extract values
3. Parse and format according to field type (currency, percentage, date, etc.)

**Extraction Tips by Report Type:**

**Appraisal:**
- Look for "As-Is Market Value" or "Market Value" in certification page
- Cap rate often in "Income Approach" section
- Property details in first few pages

**Phase I ESA:**
- Check "Executive Summary" for REC findings
- Look for "Recognized Environmental Condition" mentions
- "Recommendations" section for next steps

**Radon:**
- Test results usually in a table with pCi/L units
- EPA action level is 4.0 pCi/L
- Check for mitigation recommendations

**Tax Analysis:**
- Look for assessed values and tax amounts
- Check for special assessments
- Find tax rate/millage rate

**Zoning:**
- Current zoning classification early in report
- Look for "conforming" or "non-conforming"
- Check permitted uses section

**Cost to Complete:**
- Budget summary table with remaining costs
- Percentage complete
- Change orders section

**Plan & Cost Review:**
- Compare sponsor budget vs reviewer assessment
- Look for scope adequacy conclusions
- Hard cost per SF analysis

**PCA:**
- Immediate repairs (Year 1) costs
- 12-year capital needs table
- Deferred maintenance items

### 5. Output Extracted Data
Return structured dictionary matching the schema format:

```python
extracted_data = {
    'property_address': '...',
    'report_type': 'appraisal',
    # ... other fields
}
```

### 6. Save to Knowledge Base (Optional)
If this is a reference report, save extracted data:
```
knowledge_base/extraction_schemas/{report_type}/{deal_name}.yaml
```

## Example Usage

User: "Parse the Phase I ESA for 123 Main Street"

Response:
1. Read the PDF from input folder matching "Phase I" or "ESA"
2. Extract text and identify key sections
3. Find: RECs, CRECs, HRECs, recommendations
4. Return structured summary with all extracted fields
5. Flag any issues found (RECs, vapor intrusion, etc.)

## Error Handling
- If PDF cannot be read: Report the error clearly
- If report type unclear: Ask user to clarify
- If key fields missing: Note which fields couldn't be extracted
- If values ambiguous: Extract best match and flag for review
