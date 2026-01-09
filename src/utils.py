"""
Utility functions for Real Estate Report Processing.
"""

import re
import yaml
from pathlib import Path
from datetime import datetime
from typing import Any, Optional


def load_config(config_path: str | Path = None) -> dict:
    """Load the report schemas configuration."""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "report_schemas.yaml"

    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_report_schema(report_type: str, config: Optional[dict] = None) -> Optional[dict]:
    """Get the schema for a specific report type."""
    if config is None:
        config = load_config()
    return config.get(report_type)


def sanitize_filename(name: str) -> str:
    """Convert a string to a safe filename."""
    # Remove invalid characters
    safe = re.sub(r'[<>:"/\\|?*]', '', name)
    # Replace spaces with underscores
    safe = safe.replace(' ', '_')
    # Limit length
    return safe[:100]


def format_currency(value: float | int | str) -> str:
    """Format a number as currency."""
    if isinstance(value, str):
        value = float(re.sub(r'[,$]', '', value))
    return f"${value:,.0f}"


def format_percentage(value: float | str) -> str:
    """Format a number as percentage."""
    if isinstance(value, str):
        value = float(value.replace('%', ''))
        if value > 1:
            value = value / 100
    return f"{value:.2%}"


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse various date formats."""
    formats = [
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%m-%d-%Y",
        "%B %d, %Y",
        "%b %d, %Y",
        "%d %B %Y",
        "%d %b %Y"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            continue
    return None


def extract_address_components(address: str) -> dict:
    """Extract components from a property address."""
    components = {
        'street': '',
        'city': '',
        'state': '',
        'zip': ''
    }

    # Try to parse standard format: "123 Main St, City, ST 12345"
    parts = [p.strip() for p in address.split(',')]

    if len(parts) >= 1:
        components['street'] = parts[0]

    if len(parts) >= 2:
        components['city'] = parts[1]

    if len(parts) >= 3:
        state_zip = parts[2].strip()
        match = re.match(r'([A-Z]{2})\s*(\d{5}(?:-\d{4})?)?', state_zip)
        if match:
            components['state'] = match.group(1)
            components['zip'] = match.group(2) or ''

    return components


def severity_to_priority(severity: str) -> int:
    """Convert severity string to numeric priority (lower = more urgent)."""
    priorities = {
        'critical': 1,
        'high': 2,
        'medium': 3,
        'low': 4
    }
    return priorities.get(severity.lower(), 5)


def sort_issues_by_severity(issues: list[dict]) -> list[dict]:
    """Sort issues by severity (critical first)."""
    return sorted(issues, key=lambda x: severity_to_priority(x.get('severity', 'low')))


def create_issue(report_type: str, severity: str, issue: str,
                 details: str = '', action: str = '') -> dict:
    """Create a standardized issue dictionary."""
    return {
        'report_type': report_type,
        'severity': severity.lower(),
        'issue': issue,
        'details': details,
        'action': action,
        'created': datetime.now().isoformat()
    }


def get_project_paths() -> dict:
    """Get standard project directory paths."""
    base = Path(__file__).parent.parent
    return {
        'base': base,
        'input': base / 'input',
        'output': base / 'output',
        'excel': base / 'output' / 'excel',
        'summaries': base / 'output' / 'summaries',
        'memos': base / 'output' / 'memos',
        'knowledge_base': base / 'knowledge_base',
        'config': base / 'config'
    }


def ensure_output_dirs():
    """Ensure all output directories exist."""
    paths = get_project_paths()
    for key in ['excel', 'summaries', 'memos']:
        paths[key].mkdir(parents=True, exist_ok=True)


def generate_output_filename(deal_name: str, report_type: str, extension: str) -> str:
    """Generate a standardized output filename."""
    safe_deal = sanitize_filename(deal_name)
    safe_type = sanitize_filename(report_type)
    date_str = datetime.now().strftime("%Y%m%d")
    return f"{safe_deal}_{safe_type}_{date_str}.{extension}"
