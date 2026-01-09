"""Zoning Report Processor"""

import re
from .base_processor import BaseProcessor
from ..utils import create_issue


class ZoningProcessor(BaseProcessor):
    """Processor for zoning reports."""

    report_type = "zoning"

    def extract_fields(self) -> dict:
        """Extract zoning-specific fields."""
        data = {
            'property_address': self._extract_address(),
            'current_zoning': self._find_zoning_classification(),
            'zoning_description': self._find_zoning_description(),
            'permitted_uses': self._find_permitted_uses(),
            'current_use_conforming': self._is_conforming(),
            'nonconforming_details': self._find_nonconforming_details(),
            'density_allowed': self._find_density(),
            'height_limit': self._find_height_limit(),
            'far': self._find_far(),
            'parking_requirements': self._find_parking_requirements(),
            'setbacks': self._find_setbacks()
        }
        return data

    def _find_zoning_classification(self) -> str:
        """Find the zoning classification."""
        patterns = [
            r'Zoning[:\s]+([A-Z0-9\-]+)',
            r'Zoning Classification[:\s]+([^\n]+)',
            r'Zoned[:\s]+([A-Z0-9\-]+)',
            r'Zone[:\s]+([A-Z0-9\-]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text)
            if match:
                return match.group(1).strip()
        return ""

    def _find_zoning_description(self) -> str:
        """Find zoning classification description."""
        classification = self._find_zoning_classification()
        if classification:
            # Look for description after the classification
            pattern = rf'{re.escape(classification)}[:\s\-]*([^\n\.]+)'
            match = re.search(pattern, self.text)
            if match:
                return match.group(1).strip()
        return ""

    def _find_permitted_uses(self) -> list:
        """Find permitted uses."""
        uses = []
        section = re.search(
            r'permitted use[s]?[:\s]*\n(.*?)(?:\n\n|conditional|special)',
            self.text,
            re.IGNORECASE | re.DOTALL
        )
        if section:
            items = re.split(r'[\n•\-\d\.]+', section.group(1))
            uses = [item.strip() for item in items if item.strip()][:10]
        return uses

    def _is_conforming(self) -> bool:
        """Check if current use is conforming."""
        text_lower = self.text.lower()

        # Check for non-conforming indicators
        if any(phrase in text_lower for phrase in [
            'non-conforming', 'nonconforming', 'does not conform',
            'not in compliance', 'not permitted'
        ]):
            return False

        # Check for conforming indicators
        if any(phrase in text_lower for phrase in [
            'conforming use', 'use is permitted', 'in compliance',
            'conforms to', 'is a permitted use'
        ]):
            return True

        return True  # Default to conforming if unclear

    def _find_nonconforming_details(self) -> str:
        """Find details about non-conformity."""
        patterns = [
            r'non-?conforming[:\s]*([^\n]+)',
            r'variance[:\s]*([^\n]+)',
            r'does not conform[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def _find_density(self) -> str:
        """Find allowed density."""
        patterns = [
            r'density[:\s]*([\d\.]+ units per acre)',
            r'([\d\.]+)\s*units?\s*per\s*acre',
            r'maximum density[:\s]*([^\n]+)',
            r'([\d\.]+)\s*du/acre'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def _find_height_limit(self) -> str:
        """Find height limit."""
        patterns = [
            r'height limit[:\s]*([\d\.]+ (?:feet|ft|stories))',
            r'maximum height[:\s]*([\d\.]+ (?:feet|ft|stories))',
            r'([\d\.]+)\s*(?:feet|ft)\s*(?:max|maximum|height)',
            r'([\d]+)\s*stor(?:y|ies)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def _find_far(self) -> float:
        """Find Floor Area Ratio."""
        patterns = [
            r'FAR[:\s]*([\d\.]+)',
            r'Floor Area Ratio[:\s]*([\d\.]+)',
            r'([\d\.]+)\s*FAR'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    pass
        return 0.0

    def _find_parking_requirements(self) -> str:
        """Find parking requirements."""
        patterns = [
            r'parking[:\s]*([\d\.]+\s*(?:spaces?|stalls?)\s*per\s*(?:unit|1000 sf|dwelling))',
            r'([\d\.]+)\s*(?:spaces?|stalls?)\s*required',
            r'parking ratio[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def _find_setbacks(self) -> str:
        """Find setback requirements."""
        setbacks = []
        types = ['front', 'rear', 'side']
        for setback_type in types:
            pattern = rf'{setback_type}\s*setback[:\s]*([\d\.]+\s*(?:feet|ft))'
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                setbacks.append(f"{setback_type.title()}: {match.group(1)}")
        return '; '.join(setbacks)

    def flag_issues(self) -> list:
        """Override to add specific zoning issue flagging."""
        issues = super().flag_issues()

        if not self.extracted_data.get('current_use_conforming'):
            issues.insert(0, create_issue(
                report_type='Zoning',
                severity='critical',
                issue='Non-Conforming Use or Structure',
                details=self.extracted_data.get('nonconforming_details', ''),
                action='Verify legal non-conforming status. Consult zoning attorney. '
                       'Understand expansion limitations and abandonment rules.'
            ))

        return issues
