"""
Base Processor Class

Abstract base class for all report type processors.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
import re

from ..pdf_parser import extract_text_from_pdf, find_value_near_label, parse_currency, parse_percentage
from ..utils import load_config, get_report_schema, create_issue


class BaseProcessor(ABC):
    """Base class for report processors."""

    report_type: str = ""

    def __init__(self):
        self.config = load_config()
        self.schema = get_report_schema(self.report_type, self.config)
        self.text = ""
        self.extracted_data = {}
        self.issues = []

    def process(self, pdf_path: str | Path) -> dict:
        """
        Process a PDF report and extract data.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            Dictionary with extracted data and issues
        """
        self.text = extract_text_from_pdf(pdf_path)
        self.extracted_data = self.extract_fields()
        self.issues = self.flag_issues()

        return {
            'data': self.extracted_data,
            'issues': self.issues,
            'report_type': self.report_type
        }

    @abstractmethod
    def extract_fields(self) -> dict:
        """Extract fields specific to this report type."""
        pass

    def flag_issues(self) -> list[dict]:
        """Check for issues based on schema patterns."""
        issues = []

        if not self.schema:
            return issues

        patterns = self.schema.get('issue_flags', [])
        text_lower = self.text.lower()

        for pattern in patterns:
            if pattern['pattern'].lower() in text_lower:
                issue = create_issue(
                    report_type=self.schema.get('display_name', self.report_type),
                    severity=pattern['severity'],
                    issue=pattern['description'],
                    details=self._get_context(pattern['pattern']),
                    action=self._get_recommended_action(pattern)
                )
                issues.append(issue)

        return issues

    def _get_context(self, pattern: str, chars: int = 200) -> str:
        """Get text context around a pattern match."""
        match = re.search(re.escape(pattern), self.text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - chars // 2)
            end = min(len(self.text), match.end() + chars // 2)
            return self.text[start:end].replace('\n', ' ').strip()
        return ""

    def _get_recommended_action(self, pattern: dict) -> str:
        """Get recommended action for an issue pattern."""
        # Default actions based on severity
        actions = {
            'critical': 'Review immediately and assess deal impact',
            'high': 'Address before closing or establish appropriate escrow/holdback',
            'medium': 'Factor into underwriting and monitor',
            'low': 'Note for informational purposes'
        }
        return actions.get(pattern.get('severity', 'low'), '')

    def _find_value(self, labels: list[str], value_pattern: str = r'[\$\d,\.%]+') -> Optional[str]:
        """Find a value near any of the given labels."""
        for label in labels:
            value = find_value_near_label(self.text, label, value_pattern)
            if value:
                return value
        return None

    def _find_currency(self, labels: list[str]) -> Optional[float]:
        """Find and parse a currency value near labels."""
        value_str = self._find_value(labels, r'\$[\d,]+(?:\.\d{2})?')
        if value_str:
            return parse_currency(value_str)
        return None

    def _find_percentage(self, labels: list[str]) -> Optional[float]:
        """Find and parse a percentage value near labels."""
        value_str = self._find_value(labels, r'[\d\.]+\s*%')
        if value_str:
            return parse_percentage(value_str)
        return None

    def _find_date(self, labels: list[str]) -> Optional[str]:
        """Find a date near labels."""
        date_pattern = r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\w+ \d{1,2},? \d{4})\b'
        return self._find_value(labels, date_pattern)

    def _contains_any(self, patterns: list[str]) -> bool:
        """Check if text contains any of the patterns."""
        text_lower = self.text.lower()
        return any(p.lower() in text_lower for p in patterns)

    def _extract_address(self) -> Optional[str]:
        """Try to extract property address from text."""
        # Common patterns for addresses
        patterns = [
            r'Property Address[:\s]*([^\n]+)',
            r'Subject Property[:\s]*([^\n]+)',
            r'Location[:\s]*([^\n]+)',
            r'Site Address[:\s]*([^\n]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
