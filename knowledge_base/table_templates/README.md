# Table Templates

This folder contains Excel table format references to ensure consistency with your organization's standards.

## Purpose
- Store example Excel files showing preferred table formats
- Define standard column widths, headers, and formatting
- Ensure generated tables match organizational expectations

## How to Use

1. **Add reference tables**: Drop Excel files showing your preferred table formats
2. **Claude will learn**: When generating tables, Claude will reference these formats
3. **Update as needed**: Add new examples when formats change

## Expected Files

Place Excel files here showing your standard formats for:

- `appraisal_summary_template.xlsx` - Appraisal summary table format
- `environmental_summary_template.xlsx` - Phase I ESA summary format
- `pca_summary_template.xlsx` - Property condition table format
- `deal_summary_template.xlsx` - Overall deal summary format
- `full_tpr_template.xlsx` - Complete third-party report workbook template

## Format Specifications

If you don't have Excel templates, Claude will use these defaults:

### Standard Formatting
- **Header row**: Dark blue (#1F4E79) background, white bold text
- **Column widths**: Auto-adjusted based on content type
- **Currency**: $#,##0 format
- **Percentages**: 0.00% format
- **Borders**: Thin black borders on all cells

### Issue Severity Colors
- **Critical**: Red (#FF6B6B)
- **High**: Orange (#FFB347)
- **Medium**: Yellow (#FFFF99)
- **Low**: Light green (#B4EEB4)

## Customization

To customize table formats, you can:

1. Drop an example Excel file showing your preferred format
2. Ask Claude to modify the formatting in `src/excel_generator.py`
3. Update the style constants at the top of the generator module
