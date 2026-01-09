"""Property Condition Assessment (PCA) Report Processor"""

import re
from .base_processor import BaseProcessor
from ..utils import create_issue


class PCAProcessor(BaseProcessor):
    """Processor for Property Condition Assessment reports."""

    report_type = "pca"

    def extract_fields(self) -> dict:
        """Extract PCA-specific fields."""
        data = {
            'property_address': self._extract_address(),
            'report_date': self._find_date(['Report Date', 'Date', 'Assessment Date']),
            'consultant': self._find_consultant(),
            'property_type': self._find_property_type(),
            'year_built': self._find_year_built(),
            'total_units': self._find_units(),
            'total_sf': self._find_square_footage(),
            'immediate_repairs': self._find_currency([
                'Immediate Repairs', 'Year 1', 'Immediate Costs', 'Critical Repairs'
            ]),
            'short_term_repairs': self._find_currency([
                'Short-Term', 'Years 2-5', 'Short Term'
            ]),
            'long_term_reserves': self._find_currency([
                'Long-Term', 'Years 6-12', 'Long Term', 'Replacement Reserve'
            ]),
            'total_pca_cost': self._find_total_pca_cost(),
            'deferred_maintenance': self._find_deferred_maintenance(),
            'capital_needs': self._find_capital_needs(),
            'code_violations': self._find_code_violations(),
            'ada_compliance': self._find_ada_status(),
            'overall_condition': self._find_overall_condition()
        }
        return data

    def _find_consultant(self) -> str:
        """Find the PCA consultant firm name."""
        patterns = [
            r'Prepared [Bb]y[:\s]*([^\n]+)',
            r'Submitted [Bb]y[:\s]*([^\n]+)',
            r'(?:PCA|Assessment)\s+(?:by|prepared by)[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text)
            if match:
                return match.group(1).strip()
        return ""

    def _find_property_type(self) -> str:
        """Identify property type."""
        types = {
            'multifamily': ['multifamily', 'apartment', 'residential'],
            'office': ['office'],
            'retail': ['retail', 'shopping'],
            'industrial': ['industrial', 'warehouse']
        }
        text_lower = self.text.lower()
        for prop_type, keywords in types.items():
            if any(kw in text_lower for kw in keywords):
                return prop_type.title()
        return ""

    def _find_year_built(self) -> str:
        """Find year built."""
        patterns = [
            r'Year Built[:\s]*(\d{4})',
            r'Built[:\s]*(\d{4})',
            r'Constructed[:\s]*(\d{4})'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1)
        return ""

    def _find_units(self) -> int:
        """Find total unit count."""
        patterns = [
            r'(\d+)\s*(?:total\s*)?units',
            r'Total Units[:\s]*(\d+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    pass
        return 0

    def _find_square_footage(self) -> int:
        """Find total square footage."""
        patterns = [
            r'([\d,]+)\s*(?:total\s*)?(?:square feet|sf)',
            r'GBA[:\s]*([\d,]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1).replace(',', ''))
                except ValueError:
                    pass
        return 0

    def _find_total_pca_cost(self) -> float:
        """Find total PCA cost over assessment period."""
        # Try to find explicit total
        total = self._find_currency([
            'Total PCA', 'Total Cost', '12-Year Total', 'Total Capital'
        ])
        if total:
            return total

        # Otherwise sum the components
        immediate = self.extracted_data.get('immediate_repairs', 0) or 0
        short_term = self.extracted_data.get('short_term_repairs', 0) or 0
        long_term = self.extracted_data.get('long_term_reserves', 0) or 0

        return immediate + short_term + long_term if any([immediate, short_term, long_term]) else 0

    def _find_deferred_maintenance(self) -> list:
        """Find deferred maintenance items."""
        items = []

        # Common deferred maintenance categories
        categories = [
            'roof', 'hvac', 'plumbing', 'electrical', 'parking lot',
            'siding', 'windows', 'foundation', 'elevator', 'boiler'
        ]

        # Look for these in context of repairs/replacement
        text_lower = self.text.lower()
        for category in categories:
            if category in text_lower:
                # Find surrounding context
                pattern = rf'({category}[^\n\.]*(?:repair|replace|deteriorat|fail|poor|fair))'
                matches = re.findall(pattern, text_lower)
                if matches:
                    items.append(category.title())

        return items[:10]

    def _find_capital_needs(self) -> list:
        """Find major capital needs."""
        needs = []

        patterns = [
            r'capital (?:need|item|expense)[s]?[:\s]*([^\n]+)',
            r'replace(?:ment)?[:\s]*([^\n]+)',
            r'major repair[s]?[:\s]*([^\n]+)'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            needs.extend([m.strip() for m in matches if m.strip()])

        return needs[:10]

    def _find_code_violations(self) -> list:
        """Find code violations."""
        violations = []

        patterns = [
            r'code violation[s]?[:\s]*([^\n]+)',
            r'violation[s]?[:\s]*([^\n]+)',
            r'non-?complian(?:t|ce)[:\s]*([^\n]+)'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            violations.extend([m.strip() for m in matches if m.strip()])

        return violations[:5]

    def _find_ada_status(self) -> str:
        """Find ADA compliance status."""
        text_lower = self.text.lower()

        if 'ada compliant' in text_lower or 'meets ada' in text_lower:
            return 'Compliant'
        elif 'ada deficienc' in text_lower or 'ada violation' in text_lower:
            return 'Deficiencies noted'
        elif 'ada' in text_lower:
            return 'Review required'
        return 'Not addressed'

    def _find_overall_condition(self) -> str:
        """Find overall condition rating."""
        patterns = [
            r'overall condition[:\s]*(excellent|good|fair|poor)',
            r'condition[:\s]*(excellent|good|fair|poor)',
            r'(excellent|good|fair|poor)\s*(?:overall\s*)?condition'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).title()
        return "Not rated"

    def flag_issues(self) -> list:
        """Override to add specific PCA issue flagging."""
        issues = super().flag_issues()

        # Check immediate repairs threshold
        immediate = self.extracted_data.get('immediate_repairs', 0)
        if immediate and immediate > 100000:
            issues.insert(0, create_issue(
                report_type='PCA',
                severity='high',
                issue=f'Significant Immediate Repairs Required (${immediate:,.0f})',
                details='; '.join(self.extracted_data.get('deferred_maintenance', [])[:3]),
                action='Escrow immediate repair amount at closing. '
                       'Require completion within specified timeframe.'
            ))

        # Check for code violations
        violations = self.extracted_data.get('code_violations', [])
        if violations:
            issues.append(create_issue(
                report_type='PCA',
                severity='high',
                issue='Code Violations Identified',
                details='; '.join(violations),
                action='Obtain correction cost estimates. '
                       'Require seller cure or establish escrow.'
            ))

        # Check overall condition
        condition = self.extracted_data.get('overall_condition', '')
        if condition.lower() == 'poor':
            issues.append(create_issue(
                report_type='PCA',
                severity='medium',
                issue='Property Condition Rated Poor',
                details='Overall property condition is poor',
                action='Carefully evaluate capital needs and impact on NOI projections.'
            ))

        return issues
