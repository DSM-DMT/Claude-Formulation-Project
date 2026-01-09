# Syncing Your Knowledge Base

Your reference materials are located at:
```
S:\Dwight Securities\Bridge\Live Deals\1. Pipeline\Sizing Tracker\AI Model\Knowledge Base
```

This guide explains how to sync those files to this project.

## Quick Sync (Windows)

Open Command Prompt or PowerShell and run:

```powershell
# Navigate to your project folder (adjust path as needed)
cd "C:\path\to\Claude-Formulation-Project"

# Copy report examples
xcopy "S:\Dwight Securities\Bridge\Live Deals\1. Pipeline\Sizing Tracker\AI Model\Knowledge Base\*.pdf" "knowledge_base\report_examples\" /s /e /y

# Copy Excel templates
xcopy "S:\Dwight Securities\Bridge\Live Deals\1. Pipeline\Sizing Tracker\AI Model\Knowledge Base\*.xlsx" "knowledge_base\table_templates\" /s /e /y
```

## Organizing Files by Report Type

After copying, organize your reference reports into type-specific folders:

```
knowledge_base/
├── report_examples/
│   ├── appraisal/
│   │   ├── Deal1_Appraisal.pdf
│   │   └── Deal2_Appraisal.pdf
│   ├── phase_i_esa/
│   │   ├── Deal1_PhaseI.pdf
│   │   └── Deal2_PhaseI.pdf
│   ├── radon/
│   ├── tax_analysis/
│   ├── zoning/
│   ├── cost_to_complete/
│   ├── plan_cost_review/
│   └── pca/
├── table_templates/
│   ├── TPR_Summary_Template.xlsx
│   └── Deal_Analysis_Template.xlsx
└── issue_patterns/
    └── (issue reference docs)
```

## What to Include

### Report Examples (PDFs)
Include 2-3 examples of each report type from past deals. These help Claude:
- Learn your organization's typical report formats
- Understand what information is usually included
- Recognize common vendors/consultants

### Table Templates (Excel)
Include your standard Excel formats for:
- Third-party report summary tables
- Deal analysis spreadsheets
- Any specific formats you want outputs to match

### Issue Reference Docs
Include any written guidance on:
- How to evaluate specific issues
- Standard language for memos
- Threshold criteria for flagging

## File Naming Convention

Use consistent naming for easy identification:
```
[DealName]_[ReportType]_[Date].pdf

Examples:
MainStreet_Appraisal_2024.pdf
MainStreet_PhaseI_2024.pdf
MainStreet_PCA_2024.pdf
```

## Sync Script

For ongoing syncing, save this as `sync_kb.bat`:

```batch
@echo off
set SOURCE="S:\Dwight Securities\Bridge\Live Deals\1. Pipeline\Sizing Tracker\AI Model\Knowledge Base"
set DEST="knowledge_base"

echo Syncing knowledge base from %SOURCE%...

:: Sync PDFs to report_examples
xcopy %SOURCE%\*.pdf %DEST%\report_examples\ /s /e /y /d

:: Sync Excel files to table_templates
xcopy %SOURCE%\*.xlsx %DEST%\table_templates\ /s /e /y /d
xcopy %SOURCE%\*.xls %DEST%\table_templates\ /s /e /y /d

echo Done!
pause
```

## After Syncing

Once files are in place:

1. **Process an example deal**: Ask Claude to "Parse the reports in knowledge_base/report_examples/appraisal/"

2. **Learn your formats**: Ask Claude to "Review the table templates and note the formatting preferences"

3. **Test with new deal**: Drop new deal reports in `input/` and process

## Privacy Note

Keep sensitive deal information in your local knowledge base. The project structure is designed so you can:
- Keep reference materials local (not committed to git)
- Share the processing tools without sharing deal data

Add to your `.gitignore`:
```
knowledge_base/report_examples/**/*.pdf
knowledge_base/table_templates/**/*.xlsx
input/**/*.pdf
```
