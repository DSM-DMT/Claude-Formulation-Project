"""Radon Report Processor"""

import re
from .base_processor import BaseProcessor
from ..utils import create_issue


class RadonProcessor(BaseProcessor):
    """Processor for radon test reports."""

    report_type = "radon"
    EPA_ACTION_LEVEL = 4.0

    def extract_fields(self) -> dict:
        """Extract radon-specific fields."""
        levels = self._extract_radon_levels()

        data = {
            'property_address': self._extract_address(),
            'test_date': self._find_date(['Test Date', 'Date Tested', 'Test Period']),
            'test_type': self._find_test_type(),
            'radon_levels': levels,
            'average_level': sum(levels) / len(levels) if levels else None,
            'max_level': max(levels) if levels else None,
            'exceeds_epa_action': max(levels) >= self.EPA_ACTION_LEVEL if levels else False,
            'mitigation_recommended': self._mitigation_recommended(),
            'mitigation_system_present': self._has_existing_mitigation()
        }
        return data

    def _find_test_type(self) -> str:
        """Identify radon test type."""
        text_lower = self.text.lower()
        if 'continuous' in text_lower:
            return 'Continuous Monitor'
        elif 'long-term' in text_lower or 'long term' in text_lower:
            return 'Long-term'
        elif 'short-term' in text_lower or 'short term' in text_lower:
            return 'Short-term'
        elif 'charcoal' in text_lower:
            return 'Charcoal Canister'
        return 'Unknown'

    def _extract_radon_levels(self) -> list[float]:
        """Extract radon level measurements from text."""
        levels = []

        # Pattern for radon levels in pCi/L
        patterns = [
            r'([\d\.]+)\s*pCi/L',
            r'([\d\.]+)\s*picocuries',
            r'radon[:\s]*([\d\.]+)',
            r'level[:\s]*([\d\.]+)'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            for match in matches:
                try:
                    level = float(match)
                    # Sanity check - radon levels typically 0-50
                    if 0 <= level <= 100:
                        levels.append(level)
                except ValueError:
                    pass

        # Remove duplicates while preserving order
        seen = set()
        unique_levels = []
        for level in levels:
            if level not in seen:
                seen.add(level)
                unique_levels.append(level)

        return unique_levels

    def _mitigation_recommended(self) -> bool:
        """Check if radon mitigation is recommended."""
        patterns = [
            r'mitigation\s+(?:is\s+)?recommend',
            r'recommend\s+(?:radon\s+)?mitigation',
            r'action\s+(?:is\s+)?recommend',
            r'remediation\s+(?:is\s+)?recommend'
        ]
        text_lower = self.text.lower()
        return any(re.search(p, text_lower) for p in patterns)

    def _has_existing_mitigation(self) -> bool:
        """Check if existing mitigation system is present."""
        patterns = [
            r'mitigation system\s+(?:is\s+)?(?:present|installed)',
            r'existing\s+mitigation',
            r'radon\s+(?:reduction|mitigation)\s+system'
        ]
        text_lower = self.text.lower()
        return any(re.search(p, text_lower) for p in patterns)

    def flag_issues(self) -> list:
        """Override to add specific radon issue flagging."""
        issues = super().flag_issues()

        max_level = self.extracted_data.get('max_level')

        if max_level and max_level >= self.EPA_ACTION_LEVEL:
            issues.insert(0, create_issue(
                report_type='Radon',
                severity='high',
                issue=f'Radon Level Exceeds EPA Action Level ({max_level:.1f} pCi/L)',
                details=f'EPA action level is {self.EPA_ACTION_LEVEL} pCi/L. '
                        f'Maximum detected: {max_level:.1f} pCi/L',
                action='Require radon mitigation system installation. '
                       'Budget $800-$2,500 per mitigation point.'
            ))
        elif max_level and max_level >= 2.0:
            issues.append(create_issue(
                report_type='Radon',
                severity='low',
                issue=f'Elevated Radon Level ({max_level:.1f} pCi/L)',
                details='Level is below EPA action level but elevated',
                action='Consider preventive mitigation or retest during heating season'
            ))

        return issues
