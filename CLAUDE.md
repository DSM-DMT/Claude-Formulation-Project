# Real Estate Report Processing System

This project processes third-party real estate reports (PDFs), extracts key information, flags issues, generates summaries, and populates Excel tables for deal analysis.

## Report Types Supported

1. **Appraisal** - Property valuation reports
2. **Phase I ESA** - Environmental Site Assessments
3. **Radon Report** - Radon testing results
4. **Tax Analysis** - Property tax assessments and projections
5. **Zoning Report** - Zoning compliance and restrictions
6. **Cost to Complete** - Construction completion cost estimates
7. **Plan & Cost Review** - Development plan and budget analysis
8. **Property Condition Assessment (PCA)** - Physical condition reports

## Project Structure

```
├── CLAUDE.md                    # This file - project instructions
├── knowledge_base/              # Reference materials and examples
│   ├── report_examples/         # Past reports by type (PDFs)
│   ├── table_templates/         # Excel table formats by report type
│   ├── issue_patterns/          # Known issues and red flags
│   └── extraction_schemas/      # What to extract from each report
├── skills/                      # Claude Code skills
│   ├── parse_report.md          # PDF parsing and extraction skill
│   ├── generate_excel.md        # Excel table generation skill
│   └── summarize_flag.md        # Summary and issue flagging skill
├── src/                         # Python modules
│   ├── pdf_parser.py            # PDF text extraction
│   ├── excel_generator.py       # Excel file creation
│   ├── report_processors/       # Type-specific processors
│   └── utils.py                 # Shared utilities
├── input/                       # Drop reports here for processing
├── output/                      # Generated Excel files and summaries
│   ├── excel/                   # Excel outputs
│   ├── summaries/               # Markdown summaries
│   └── memos/                   # Generated memo content
├── config/                      # Configuration files
│   └── report_schemas.yaml      # Extraction schemas per report type
└── requirements.txt             # Python dependencies
```

## How to Use (Chat Commands)

### Processing Reports
- Drop PDF files into the `input/` folder
- Ask: "Process the reports in the input folder"
- Ask: "Parse the [Appraisal/Phase I/etc] report for [Deal Name]"

### Getting Summaries
- Ask: "Summarize the Phase I ESA for 123 Main Street"
- Ask: "What are the key findings from all reports for [Deal Name]?"

### Flagging Issues
- Ask: "Flag any issues or concerns from the reports"
- Ask: "What are the red flags in the environmental report?"

### Generating Excel Output
- Ask: "Generate the Excel tables for [Deal Name]"
- Ask: "Create the tax analysis table from the report"

### Generating Memo Content
- Ask: "Write memo content for the environmental section"
- Ask: "Generate deal summary memo text"

## Issue Flagging Criteria

The system flags issues based on:
- **Critical**: RECs in Phase I, structural issues, zoning non-compliance
- **High**: Radon above 4.0 pCi/L, significant deferred maintenance
- **Medium**: Minor environmental concerns, tax assessment appeals
- **Low**: Cosmetic issues, routine maintenance items

## Dependencies

All free/open-source Python packages:
- `pymupdf` (fitz) - PDF parsing
- `openpyxl` - Excel generation
- `pyyaml` - Configuration files
- `pandas` - Data manipulation

Install with: `pip install -r requirements.txt`
