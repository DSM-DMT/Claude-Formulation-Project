# Generate Excel Skill

This skill generates formatted Excel workbooks from extracted report data.

## Trigger Phrases
- "Generate the Excel tables for [deal name]"
- "Create the [report type] table"
- "Export to Excel"
- "Build the spreadsheet for [deal name]"

## Workflow

### 1. Gather Extracted Data
Ensure all report data has been extracted first. If not, use the parse_report skill first.

Data should be structured as:
```python
report_data = {
    'appraisal': {...},
    'phase_i_esa': {...},
    'radon': {...},
    # etc.
}
```

### 2. Gather Issues
Compile all flagged issues:
```python
issues = [
    {
        'report_type': 'Phase I ESA',
        'severity': 'critical',
        'issue': 'REC Identified',
        'details': '...',
        'action': '...'
    },
    # ... more issues
]
```

### 3. Generate Workbook
```python
from src.excel_generator import generate_full_report_workbook
from src.utils import get_project_paths, generate_output_filename

paths = get_project_paths()
filename = generate_output_filename(deal_name, "TPR_Summary", "xlsx")
output_path = paths['excel'] / filename

generate_full_report_workbook(
    deal_name=deal_name,
    property_address=property_address,
    report_data=report_data,
    issues=issues,
    output_path=output_path
)
```

### 4. Sheet Structure

The generated workbook includes:

1. **Deal Summary** - Cover sheet with deal info and report status checklist
2. **Appraisal** - Valuation summary table
3. **Environmental** - Phase I ESA findings
4. **Radon** - Radon test results
5. **Tax Analysis** - Tax assessment details
6. **Zoning** - Zoning compliance summary
7. **Cost to Complete** - Construction cost tracking
8. **Plan Cost Review** - Budget review summary
9. **PCA** - Property condition assessment
10. **Issues Summary** - All flagged issues color-coded by severity

### 5. Formatting Standards

**Headers:**
- Dark blue background (#1F4E79)
- White bold text
- Center-aligned

**Data Cells:**
- Currency: `$#,##0`
- Percentage: `0.00%`
- Numbers: `#,##0`
- Text: Left-aligned

**Issue Colors:**
- Critical: Red (#FF6B6B)
- High: Orange (#FFB347)
- Medium: Yellow (#FFFF99)
- Low: Light Green (#B4EEB4)

### 6. Output Location
Files are saved to: `output/excel/{deal_name}_TPR_Summary_{date}.xlsx`

## Example Usage

User: "Generate the Excel for Riverside Apartments"

Response:
1. Check that reports have been parsed
2. Compile all extracted data and issues
3. Generate the workbook with all applicable sheets
4. Return confirmation: "Created: output/excel/Riverside_Apartments_TPR_Summary_20240115.xlsx"
5. List any sheets that couldn't be created due to missing data

## Custom Tables

For creating individual report tables:
```python
from src.excel_generator import create_workbook, create_appraisal_sheet

wb = create_workbook()
create_appraisal_sheet(wb, appraisal_data)
wb.save(output_path)
```

## Template Matching

Reference templates in `knowledge_base/table_templates/` for:
- Matching existing organizational formats
- Consistent column ordering
- Standard width settings
