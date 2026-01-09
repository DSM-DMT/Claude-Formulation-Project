"""
Real Estate Report Processing Source Package.
"""

from .pdf_parser import (
    extract_text_from_pdf,
    extract_text_by_pages,
    get_pdf_metadata,
    identify_report_type,
    search_text,
    find_value_near_label,
    parse_currency,
    parse_percentage
)

from .excel_generator import (
    create_workbook,
    generate_full_report_workbook,
    create_deal_summary_sheet,
    create_appraisal_sheet,
    create_environmental_sheet,
    create_radon_sheet,
    create_tax_sheet,
    create_zoning_sheet,
    create_cost_to_complete_sheet,
    create_plan_cost_review_sheet,
    create_pca_sheet,
    create_issues_sheet
)

from .utils import (
    load_config,
    get_report_schema,
    sanitize_filename,
    format_currency,
    format_percentage,
    create_issue,
    sort_issues_by_severity,
    get_project_paths,
    ensure_output_dirs,
    generate_output_filename
)

__all__ = [
    # PDF Parser
    'extract_text_from_pdf',
    'extract_text_by_pages',
    'get_pdf_metadata',
    'identify_report_type',
    'search_text',
    'find_value_near_label',
    'parse_currency',
    'parse_percentage',

    # Excel Generator
    'create_workbook',
    'generate_full_report_workbook',
    'create_deal_summary_sheet',
    'create_appraisal_sheet',
    'create_environmental_sheet',
    'create_radon_sheet',
    'create_tax_sheet',
    'create_zoning_sheet',
    'create_cost_to_complete_sheet',
    'create_plan_cost_review_sheet',
    'create_pca_sheet',
    'create_issues_sheet',

    # Utils
    'load_config',
    'get_report_schema',
    'sanitize_filename',
    'format_currency',
    'format_percentage',
    'create_issue',
    'sort_issues_by_severity',
    'get_project_paths',
    'ensure_output_dirs',
    'generate_output_filename'
]
