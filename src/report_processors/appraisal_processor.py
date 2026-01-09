"""Appraisal Report Processor"""

from .base_processor import BaseProcessor


class AppraisalProcessor(BaseProcessor):
    """Processor for appraisal reports."""

    report_type = "appraisal"

    def extract_fields(self) -> dict:
        """Extract appraisal-specific fields."""
        data = {
            'property_address': self._extract_address(),
            'effective_date': self._find_date(['Effective Date', 'Date of Value', 'Valuation Date']),
            'as_is_value': self._find_currency(['As-Is Market Value', 'As Is Value', 'Market Value']),
            'as_stabilized_value': self._find_currency(['As-Stabilized', 'Stabilized Value', 'Prospective Value']),
            'as_complete_value': self._find_currency(['As-Complete', 'Upon Completion']),
            'cap_rate': self._find_percentage(['Cap Rate', 'Capitalization Rate', 'Overall Rate']),
            'noi': self._find_currency(['Net Operating Income', 'NOI', 'Stabilized NOI']),
            'property_type': self._find_property_type(),
            'year_built': self._find_year_built(),
            'total_units': self._find_units(),
            'total_sf': self._find_square_footage(),
        }
        return data

    def _find_property_type(self) -> str:
        """Identify property type from text."""
        types = {
            'multifamily': ['multifamily', 'apartment', 'residential rental'],
            'office': ['office building', 'office property'],
            'retail': ['retail', 'shopping center', 'strip center'],
            'industrial': ['industrial', 'warehouse', 'distribution'],
            'mixed-use': ['mixed-use', 'mixed use']
        }

        text_lower = self.text.lower()
        for prop_type, keywords in types.items():
            if any(kw in text_lower for kw in keywords):
                return prop_type.title()
        return ""

    def _find_year_built(self) -> str:
        """Find year built."""
        import re
        patterns = [
            r'Year Built[:\s]*(\d{4})',
            r'Built in[:\s]*(\d{4})',
            r'Constructed[:\s]*(\d{4})'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1)
        return ""

    def _find_units(self) -> int:
        """Find total unit count."""
        import re
        patterns = [
            r'(\d+)\s*(?:total\s*)?units',
            r'Total Units[:\s]*(\d+)',
            r'Unit Count[:\s]*(\d+)'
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
        import re
        patterns = [
            r'([\d,]+)\s*(?:total\s*)?(?:square feet|sf|sq\.?\s*ft)',
            r'GBA[:\s]*([\d,]+)',
            r'Gross Building Area[:\s]*([\d,]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1).replace(',', ''))
                except ValueError:
                    pass
        return 0
