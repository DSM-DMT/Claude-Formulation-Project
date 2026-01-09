"""Tax Analysis Report Processor"""

import re
from .base_processor import BaseProcessor


class TaxProcessor(BaseProcessor):
    """Processor for tax analysis reports."""

    report_type = "tax_analysis"

    def extract_fields(self) -> dict:
        """Extract tax analysis-specific fields."""
        data = {
            'property_address': self._extract_address(),
            'parcel_id': self._find_parcel_id(),
            'current_assessed_value': self._find_currency([
                'Assessed Value', 'Current Assessed', 'Total Assessed'
            ]),
            'land_value': self._find_currency(['Land Value', 'Land Assessed']),
            'improvement_value': self._find_currency([
                'Improvement Value', 'Building Value', 'Structure Value'
            ]),
            'current_tax_amount': self._find_currency([
                'Total Taxes', 'Annual Taxes', 'Tax Amount', 'Property Tax'
            ]),
            'tax_rate': self._find_percentage([
                'Tax Rate', 'Effective Rate', 'Millage Rate'
            ]),
            'projected_reassessment': self._find_currency([
                'Projected Assessed', 'Pro Forma Assessed', 'Reassessed Value'
            ]),
            'projected_tax_amount': self._find_currency([
                'Projected Taxes', 'Pro Forma Taxes', 'Post-Sale Taxes'
            ]),
            'special_assessments': self._find_special_assessments(),
            'appeal_recommendation': self._appeal_recommended()
        }
        return data

    def _find_parcel_id(self) -> str:
        """Find parcel/APN number."""
        patterns = [
            r'Parcel\s*(?:ID|Number|#)[:\s]*([\w\-\.]+)',
            r'APN[:\s]*([\w\-\.]+)',
            r'Tax\s*ID[:\s]*([\w\-\.]+)',
            r'Property\s*ID[:\s]*([\w\-\.]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def _find_special_assessments(self) -> list:
        """Find special assessments."""
        assessments = []

        patterns = [
            r'special assessment[s]?[:\s]*([^\n]+)',
            r'assessment district[s]?[:\s]*([^\n]+)',
            r'special tax[es]?[:\s]*([^\n]+)'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            assessments.extend([m.strip() for m in matches if m.strip()])

        return assessments[:5]

    def _appeal_recommended(self) -> bool:
        """Check if tax appeal is recommended."""
        patterns = [
            r'appeal\s+(?:is\s+)?recommend',
            r'recommend\s+(?:tax\s+)?appeal',
            r'consider\s+(?:an?\s+)?appeal',
            r'appeal\s+(?:may|could)\s+be\s+successful'
        ]
        text_lower = self.text.lower()
        return any(re.search(p, text_lower) for p in patterns)
