# Getting Started

Quick guide to using the Real Estate Report Processing System.

## Initial Setup

### 1. Install Python Dependencies
```bash
cd /home/user/Claude-Formulation-Project
pip install -r requirements.txt
```

### 2. Verify Installation
```bash
python -c "import fitz, openpyxl, yaml, pandas; print('All packages installed!')"
```

## Basic Workflow

### Processing a New Deal

**Step 1: Add Reports**
Drop your PDF reports into the `input/` folder:
```
input/
├── 123_Main_St_Appraisal.pdf
├── 123_Main_St_Phase_I.pdf
├── 123_Main_St_PCA.pdf
└── ...
```

**Step 2: Parse Reports**
Ask Claude:
> "Parse all the reports in the input folder for 123 Main Street"

Claude will:
- Identify each report type
- Extract key data fields
- Flag any issues found

**Step 3: Review Summary**
Ask Claude:
> "Give me a summary with flagged issues and next steps"

Claude will provide:
- Executive summary
- Per-report summaries
- Issues organized by severity
- Recommended actions

**Step 4: Generate Excel**
Ask Claude:
> "Generate the Excel file for 123 Main Street"

Output saved to: `output/excel/123_Main_Street_TPR_Summary_YYYYMMDD.xlsx`

**Step 5: Generate Memo Content**
Ask Claude:
> "Write the memo sections for 123 Main Street"

Output saved to: `output/memos/123_Main_Street_memo_sections_YYYYMMDD.md`

## Common Commands

| What You Want | What to Ask |
|---------------|-------------|
| Parse one report | "Parse the Phase I ESA for [property]" |
| Parse all reports | "Process all reports in input folder" |
| Get summary | "Summarize the reports for [property]" |
| See issues only | "What are the red flags for [property]?" |
| Generate Excel | "Create the Excel tables for [property]" |
| Get memo text | "Write memo content for the environmental section" |
| Check specific item | "What's the as-is value from the appraisal?" |

## Building Your Knowledge Base

### Add Past Reports
1. Copy past reports to `knowledge_base/report_examples/{type}/`
2. Ask Claude to parse them
3. Extracted data saved for future reference

### Add Table Templates
1. Copy your Excel templates to `knowledge_base/table_templates/`
2. Claude will match your formatting preferences

### Document Issue Patterns
When you encounter new issue types:
1. Tell Claude about the pattern
2. It updates `knowledge_base/issue_patterns/`

## Tips for Best Results

1. **Be specific about properties**: Use full addresses or clear deal names
2. **One deal at a time**: Process reports for one property before moving to next
3. **Review extractions**: Verify key values before generating final output
4. **Build the knowledge base**: Add past reports to improve accuracy
5. **Iterate on formatting**: Update templates as your preferences evolve

## Troubleshooting

**"Package not found" error**
```bash
pip install -r requirements.txt
```

**PDF won't parse**
- Ensure it's a text-based PDF, not a scanned image
- Try different PDF or check if file is corrupted

**Wrong report type detected**
Tell Claude the correct type:
> "This is a Phase I ESA, not a PCA. Please re-parse."

**Missing extracted fields**
Some reports have non-standard formats. Tell Claude where to find the data:
> "The as-is value is on page 5 in the Certification section"

## File Organization

Keep your workspace organized:

```
input/              # Current deal reports (clear after processing)
output/
  ├── excel/        # Generated Excel files
  ├── summaries/    # Markdown summaries
  └── memos/        # Memo section content
knowledge_base/     # Reference materials (grows over time)
```

## Next Steps

1. Run through the workflow with your first deal
2. Add past reports to the knowledge base
3. Customize table formats to match your standards
4. Provide feedback to improve extraction accuracy
