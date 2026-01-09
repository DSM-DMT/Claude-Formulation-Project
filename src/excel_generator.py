"""
Excel Generator Module for Real Estate Reports

Uses openpyxl for Excel file creation with formatting.
Generates standardized tables from extracted report data.
"""

from pathlib import Path
from typing import Any, Optional
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill, NamedStyle
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet


# Define standard styles
HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
SUBHEADER_FILL = PatternFill(start_color="D6DCE5", end_color="D6DCE5", fill_type="solid")
SUBHEADER_FONT = Font(bold=True, size=10)
DATA_FONT = Font(size=10)
CURRENCY_FORMAT = '$#,##0'
PERCENTAGE_FORMAT = '0.00%'
NUMBER_FORMAT = '#,##0'
DATE_FORMAT = 'MM/DD/YYYY'

THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

ISSUE_COLORS = {
    'critical': PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid"),
    'high': PatternFill(start_color="FFB347", end_color="FFB347", fill_type="solid"),
    'medium': PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type="solid"),
    'low': PatternFill(start_color="B4EEB4", end_color="B4EEB4", fill_type="solid"),
}


def create_workbook() -> Workbook:
    """Create a new workbook with standard setup."""
    wb = Workbook()
    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        del wb['Sheet']
    return wb


def add_header_row(ws: Worksheet, headers: list[str], row: int = 1, start_col: int = 1):
    """Add a formatted header row to a worksheet."""
    for col_idx, header in enumerate(headers, start=start_col):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER


def add_data_row(ws: Worksheet, data: list[Any], row: int, start_col: int = 1,
                 formats: Optional[list[str]] = None):
    """Add a data row with optional formatting."""
    for col_idx, value in enumerate(data, start=start_col):
        cell = ws.cell(row=row, column=col_idx, value=value)
        cell.font = DATA_FONT
        cell.border = THIN_BORDER
        cell.alignment = Alignment(vertical='center')

        if formats and col_idx - start_col < len(formats):
            fmt = formats[col_idx - start_col]
            if fmt:
                cell.number_format = fmt


def set_column_widths(ws: Worksheet, widths: list[int], start_col: int = 1):
    """Set column widths."""
    for idx, width in enumerate(widths, start=start_col):
        col_letter = get_column_letter(idx)
        ws.column_dimensions[col_letter].width = width


def create_deal_summary_sheet(wb: Workbook, deal_name: str, property_address: str) -> Worksheet:
    """Create a deal summary/cover sheet."""
    ws = wb.create_sheet("Deal Summary")

    # Title
    ws['A1'] = "Third-Party Report Summary"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:F1')

    # Deal info
    ws['A3'] = "Deal Name:"
    ws['B3'] = deal_name
    ws['A4'] = "Property Address:"
    ws['B4'] = property_address
    ws['A5'] = "Date Generated:"
    ws['B5'] = datetime.now().strftime("%m/%d/%Y")

    # Format labels
    for row in range(3, 6):
        ws.cell(row=row, column=1).font = Font(bold=True)

    # Report status section
    ws['A7'] = "Report Status"
    ws['A7'].font = SUBHEADER_FONT
    ws['A7'].fill = SUBHEADER_FILL
    ws.merge_cells('A7:F7')

    headers = ["Report Type", "Received", "Date", "Issues", "Status", "Notes"]
    add_header_row(ws, headers, row=8)

    set_column_widths(ws, [25, 10, 15, 15, 15, 40])

    return ws


def create_appraisal_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create an appraisal summary sheet."""
    ws = wb.create_sheet("Appraisal")

    headers = ["Property", "Effective Date", "As-Is Value", "As-Stabilized",
               "Cap Rate", "NOI", "Property Type", "Units/SF"]
    add_header_row(ws, headers)

    formats = [None, DATE_FORMAT, CURRENCY_FORMAT, CURRENCY_FORMAT,
               PERCENTAGE_FORMAT, CURRENCY_FORMAT, None, NUMBER_FORMAT]

    row_data = [
        data.get('property_address', ''),
        data.get('effective_date', ''),
        data.get('as_is_value', ''),
        data.get('as_stabilized_value', ''),
        data.get('cap_rate', ''),
        data.get('noi', ''),
        data.get('property_type', ''),
        data.get('total_units') or data.get('total_sf', '')
    ]

    add_data_row(ws, row_data, row=2, formats=formats)
    set_column_widths(ws, [35, 15, 18, 18, 12, 15, 15, 12])

    return ws


def create_environmental_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a Phase I ESA summary sheet."""
    ws = wb.create_sheet("Environmental")

    # Main summary table
    headers = ["Property", "Report Date", "RECs", "CRECs", "HRECs",
               "Phase II Needed", "Key Findings"]
    add_header_row(ws, headers)

    row_data = [
        data.get('property_address', ''),
        data.get('report_date', ''),
        'Yes' if data.get('recs_identified') else 'No',
        'Yes' if data.get('crecs_identified') else 'No',
        'Yes' if data.get('hrecs_identified') else 'No',
        'Yes' if data.get('phase_ii_recommended') else 'No',
        '; '.join(data.get('rec_details', [])) if isinstance(data.get('rec_details'), list) else data.get('rec_details', '')
    ]

    add_data_row(ws, row_data, row=2)

    # Highlight if RECs found
    if data.get('recs_identified'):
        ws.cell(row=2, column=3).fill = ISSUE_COLORS['critical']

    set_column_widths(ws, [35, 15, 10, 10, 10, 15, 50])

    # Add recommendations section if present
    if data.get('recommendations'):
        ws['A5'] = "Recommendations:"
        ws['A5'].font = Font(bold=True)
        ws.merge_cells('A5:G5')

        for i, rec in enumerate(data.get('recommendations', []), start=6):
            ws[f'A{i}'] = f"• {rec}"
            ws.merge_cells(f'A{i}:G{i}')

    return ws


def create_radon_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a radon report summary sheet."""
    ws = wb.create_sheet("Radon")

    headers = ["Property", "Test Date", "Test Type", "Avg Level (pCi/L)",
               "Max Level", "Exceeds EPA", "Mitigation Needed"]
    add_header_row(ws, headers)

    row_data = [
        data.get('property_address', ''),
        data.get('test_date', ''),
        data.get('test_type', ''),
        data.get('average_level', ''),
        data.get('max_level', ''),
        'Yes' if data.get('exceeds_epa_action') else 'No',
        'Yes' if data.get('mitigation_recommended') else 'No'
    ]

    add_data_row(ws, row_data, row=2)

    # Highlight if exceeds EPA action level
    if data.get('exceeds_epa_action'):
        ws.cell(row=2, column=6).fill = ISSUE_COLORS['high']

    set_column_widths(ws, [35, 15, 15, 18, 15, 12, 18])

    return ws


def create_tax_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a tax analysis summary sheet."""
    ws = wb.create_sheet("Tax Analysis")

    headers = ["Property", "Parcel ID", "Assessed Value", "Current Taxes",
               "Projected Taxes", "Tax Rate", "Special Assessments"]
    add_header_row(ws, headers)

    formats = [None, None, CURRENCY_FORMAT, CURRENCY_FORMAT,
               CURRENCY_FORMAT, PERCENTAGE_FORMAT, None]

    special = data.get('special_assessments', [])
    special_str = '; '.join(special) if isinstance(special, list) else str(special)

    row_data = [
        data.get('property_address', ''),
        data.get('parcel_id', ''),
        data.get('current_assessed_value', ''),
        data.get('current_tax_amount', ''),
        data.get('projected_tax_amount', ''),
        data.get('tax_rate', ''),
        special_str
    ]

    add_data_row(ws, row_data, row=2, formats=formats)
    set_column_widths(ws, [35, 20, 18, 18, 18, 12, 30])

    return ws


def create_zoning_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a zoning summary sheet."""
    ws = wb.create_sheet("Zoning")

    headers = ["Property", "Zoning", "Description", "Conforming",
               "Max Density", "Height Limit", "FAR", "Parking Req"]
    add_header_row(ws, headers)

    row_data = [
        data.get('property_address', ''),
        data.get('current_zoning', ''),
        data.get('zoning_description', ''),
        'Yes' if data.get('current_use_conforming') else 'No',
        data.get('density_allowed', ''),
        data.get('height_limit', ''),
        data.get('far', ''),
        data.get('parking_requirements', '')
    ]

    add_data_row(ws, row_data, row=2)

    # Highlight non-conforming
    if not data.get('current_use_conforming'):
        ws.cell(row=2, column=4).fill = ISSUE_COLORS['critical']

    set_column_widths(ws, [35, 12, 25, 12, 15, 15, 10, 20])

    return ws


def create_cost_to_complete_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a cost to complete summary sheet."""
    ws = wb.create_sheet("Cost to Complete")

    headers = ["Property", "Report Date", "Total Budget", "Spent to Date",
               "Remaining", "% Complete", "Est. Completion", "Holdback"]
    add_header_row(ws, headers)

    formats = [None, DATE_FORMAT, CURRENCY_FORMAT, CURRENCY_FORMAT,
               CURRENCY_FORMAT, PERCENTAGE_FORMAT, None, CURRENCY_FORMAT]

    row_data = [
        data.get('property_address', ''),
        data.get('report_date', ''),
        data.get('total_budget', ''),
        data.get('costs_to_date', ''),
        data.get('remaining_costs', ''),
        data.get('completion_percentage', ''),
        data.get('estimated_completion_date', ''),
        data.get('holdback_recommended', '')
    ]

    add_data_row(ws, row_data, row=2, formats=formats)
    set_column_widths(ws, [35, 15, 18, 18, 18, 12, 15, 15])

    return ws


def create_plan_cost_review_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a plan & cost review summary sheet."""
    ws = wb.create_sheet("Plan Cost Review")

    headers = ["Property", "Proposed Budget", "Reviewed Budget", "Variance",
               "Hard $/SF", "Scope OK", "Key Concerns"]
    add_header_row(ws, headers)

    formats = [None, CURRENCY_FORMAT, CURRENCY_FORMAT, CURRENCY_FORMAT,
               CURRENCY_FORMAT, None, None]

    concerns = data.get('scope_concerns', [])
    concerns_str = '; '.join(concerns) if isinstance(concerns, list) else str(concerns)

    row_data = [
        data.get('property_address', ''),
        data.get('proposed_budget', ''),
        data.get('reviewed_budget', ''),
        data.get('budget_variance', ''),
        data.get('hard_cost_psf', ''),
        'Yes' if data.get('scope_adequacy') else 'No',
        concerns_str
    ]

    add_data_row(ws, row_data, row=2, formats=formats)

    # Highlight if scope not adequate
    if not data.get('scope_adequacy'):
        ws.cell(row=2, column=6).fill = ISSUE_COLORS['high']

    set_column_widths(ws, [35, 18, 18, 18, 15, 10, 40])

    return ws


def create_pca_sheet(wb: Workbook, data: dict) -> Worksheet:
    """Create a PCA summary sheet."""
    ws = wb.create_sheet("PCA")

    headers = ["Property", "Year Built", "Immediate (Yr 1)", "Short-Term (2-5)",
               "Long-Term (6-12)", "Total 12-Year", "Condition", "Key Items"]
    add_header_row(ws, headers)

    formats = [None, None, CURRENCY_FORMAT, CURRENCY_FORMAT,
               CURRENCY_FORMAT, CURRENCY_FORMAT, None, None]

    items = data.get('deferred_maintenance', [])
    items_str = '; '.join(items[:3]) if isinstance(items, list) else str(items)  # First 3

    row_data = [
        data.get('property_address', ''),
        data.get('year_built', ''),
        data.get('immediate_repairs', ''),
        data.get('short_term_repairs', ''),
        data.get('long_term_reserves', ''),
        data.get('total_pca_cost', ''),
        data.get('overall_condition', ''),
        items_str
    ]

    add_data_row(ws, row_data, row=2, formats=formats)
    set_column_widths(ws, [35, 12, 18, 18, 18, 18, 12, 40])

    return ws


def create_issues_sheet(wb: Workbook, issues: list[dict]) -> Worksheet:
    """Create an issues summary sheet with flagged items from all reports."""
    ws = wb.create_sheet("Issues Summary")

    headers = ["Report Type", "Severity", "Issue", "Details", "Recommended Action"]
    add_header_row(ws, headers)

    for row_idx, issue in enumerate(issues, start=2):
        severity = issue.get('severity', 'low')
        row_data = [
            issue.get('report_type', ''),
            severity.upper(),
            issue.get('issue', ''),
            issue.get('details', ''),
            issue.get('action', '')
        ]
        add_data_row(ws, row_data, row=row_idx)

        # Color code by severity
        if severity in ISSUE_COLORS:
            ws.cell(row=row_idx, column=2).fill = ISSUE_COLORS[severity]

    set_column_widths(ws, [20, 12, 30, 45, 35])

    return ws


def generate_full_report_workbook(deal_name: str, property_address: str,
                                   report_data: dict, issues: list[dict],
                                   output_path: str | Path) -> Path:
    """
    Generate a complete Excel workbook with all report summaries.

    Args:
        deal_name: Name of the deal
        property_address: Property address
        report_data: Dictionary with report type keys and extracted data values
        issues: List of flagged issues
        output_path: Path to save the Excel file

    Returns:
        Path to the saved file
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = create_workbook()

    # Create summary sheet
    create_deal_summary_sheet(wb, deal_name, property_address)

    # Create individual report sheets based on available data
    if 'appraisal' in report_data:
        create_appraisal_sheet(wb, report_data['appraisal'])

    if 'phase_i_esa' in report_data:
        create_environmental_sheet(wb, report_data['phase_i_esa'])

    if 'radon' in report_data:
        create_radon_sheet(wb, report_data['radon'])

    if 'tax_analysis' in report_data:
        create_tax_sheet(wb, report_data['tax_analysis'])

    if 'zoning' in report_data:
        create_zoning_sheet(wb, report_data['zoning'])

    if 'cost_to_complete' in report_data:
        create_cost_to_complete_sheet(wb, report_data['cost_to_complete'])

    if 'plan_cost_review' in report_data:
        create_plan_cost_review_sheet(wb, report_data['plan_cost_review'])

    if 'pca' in report_data:
        create_pca_sheet(wb, report_data['pca'])

    # Create issues summary
    if issues:
        create_issues_sheet(wb, issues)

    wb.save(output_path)
    return output_path


if __name__ == "__main__":
    # Test with sample data
    sample_data = {
        'appraisal': {
            'property_address': '123 Main Street, City, ST 12345',
            'effective_date': '2024-01-15',
            'as_is_value': 15000000,
            'as_stabilized_value': 17500000,
            'cap_rate': 0.055,
            'noi': 825000,
            'property_type': 'Multifamily',
            'total_units': 120
        },
        'phase_i_esa': {
            'property_address': '123 Main Street, City, ST 12345',
            'report_date': '2024-01-10',
            'recs_identified': True,
            'rec_details': ['Former dry cleaner adjacent to property'],
            'phase_ii_recommended': True
        }
    }

    sample_issues = [
        {
            'report_type': 'Phase I ESA',
            'severity': 'critical',
            'issue': 'REC Identified',
            'details': 'Former dry cleaner adjacent to property may have impacted soil/groundwater',
            'action': 'Recommend Phase II ESA'
        }
    ]

    output = generate_full_report_workbook(
        "Sample Deal",
        "123 Main Street, City, ST 12345",
        sample_data,
        sample_issues,
        "/tmp/test_output.xlsx"
    )
    print(f"Created: {output}")
