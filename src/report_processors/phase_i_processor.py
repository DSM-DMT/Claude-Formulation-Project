"""Phase I ESA Report Processor"""

import re
from .base_processor import BaseProcessor
from ..utils import create_issue


class PhaseIProcessor(BaseProcessor):
    """Processor for Phase I Environmental Site Assessment reports."""

    report_type = "phase_i_esa"

    def extract_fields(self) -> dict:
        """Extract Phase I ESA-specific fields."""
        data = {
            'property_address': self._extract_address(),
            'report_date': self._find_date(['Report Date', 'Date of Report', 'Assessment Date']),
            'consultant': self._find_consultant(),
            'recs_identified': self._has_recs(),
            'rec_details': self._extract_rec_details(),
            'crecs_identified': self._has_crecs(),
            'hrecs_identified': self._has_hrecs(),
            'vapor_intrusion_concern': self._has_vapor_concern(),
            'phase_ii_recommended': self._phase_ii_recommended(),
            'recommendations': self._extract_recommendations()
        }
        return data

    def _find_consultant(self) -> str:
        """Find the environmental consultant firm name."""
        patterns = [
            r'Prepared [Bb]y[:\s]*([^\n]+)',
            r'Submitted [Bb]y[:\s]*([^\n]+)',
            r'Environmental Consultant[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text)
            if match:
                return match.group(1).strip()
        return ""

    def _has_recs(self) -> bool:
        """Check if RECs were identified."""
        # Look for positive REC findings
        positive_patterns = [
            r'recognized environmental condition',
            r'REC\s+(?:was|were|is|has been)\s+identified',
            r'identified\s+(?:a|the following)\s+REC',
            r'following\s+REC'
        ]

        # Look for negative findings (no RECs)
        negative_patterns = [
            r'no\s+recognized environmental condition',
            r'no\s+REC',
            r'did not\s+(?:identify|reveal)\s+(?:any\s+)?REC'
        ]

        text_lower = self.text.lower()

        # Check negative patterns first
        for pattern in negative_patterns:
            if re.search(pattern, text_lower):
                return False

        # Check positive patterns
        for pattern in positive_patterns:
            if re.search(pattern, text_lower):
                return True

        return False

    def _has_crecs(self) -> bool:
        """Check if CRECs (Controlled RECs) were identified."""
        return self._contains_any(['controlled recognized environmental condition', 'CREC'])

    def _has_hrecs(self) -> bool:
        """Check if HRECs (Historical RECs) were identified."""
        return self._contains_any(['historical recognized environmental condition', 'HREC'])

    def _has_vapor_concern(self) -> bool:
        """Check for vapor intrusion concerns."""
        return self._contains_any([
            'vapor intrusion',
            'vapor migration',
            'indoor air quality concern',
            'subsurface vapor'
        ])

    def _phase_ii_recommended(self) -> bool:
        """Check if Phase II is recommended."""
        patterns = [
            r'phase\s*ii\s*(?:is\s+)?recommend',
            r'recommend\s+(?:a\s+)?phase\s*ii',
            r'additional\s+investigation\s+(?:is\s+)?recommend'
        ]
        text_lower = self.text.lower()
        return any(re.search(p, text_lower) for p in patterns)

    def _extract_rec_details(self) -> list:
        """Extract details about identified RECs."""
        details = []

        # Common REC causes to look for
        rec_causes = [
            ('underground storage tank', 'UST'),
            ('dry cleaner', 'Dry cleaning operations'),
            ('gas station', 'Gasoline service station'),
            ('auto repair', 'Automotive repair facility'),
            ('manufacturing', 'Manufacturing operations'),
            ('petroleum', 'Petroleum contamination'),
            ('solvent', 'Solvent contamination'),
            ('hazardous', 'Hazardous materials')
        ]

        text_lower = self.text.lower()
        for pattern, description in rec_causes:
            if pattern in text_lower:
                details.append(description)

        return details

    def _extract_recommendations(self) -> list:
        """Extract consultant recommendations."""
        recommendations = []

        # Look for recommendations section
        rec_section = re.search(
            r'recommendations?[:\s]*\n(.*?)(?:\n\n|\Z)',
            self.text,
            re.IGNORECASE | re.DOTALL
        )

        if rec_section:
            text = rec_section.group(1)
            # Split by bullet points or numbers
            items = re.split(r'[\n•\-\d\.]+', text)
            recommendations = [item.strip() for item in items if item.strip()]

        return recommendations[:5]  # Return top 5

    def flag_issues(self) -> list:
        """Override to add specific Phase I issue flagging."""
        issues = super().flag_issues()

        # Add specific issue for RECs found
        if self.extracted_data.get('recs_identified'):
            issues.insert(0, create_issue(
                report_type='Phase I ESA',
                severity='critical',
                issue='Recognized Environmental Condition (REC) Identified',
                details='; '.join(self.extracted_data.get('rec_details', [])),
                action='Commission Phase II ESA to evaluate scope and cost of potential contamination'
            ))

        # Add issue for Phase II recommendation
        if self.extracted_data.get('phase_ii_recommended') and not self.extracted_data.get('recs_identified'):
            issues.append(create_issue(
                report_type='Phase I ESA',
                severity='high',
                issue='Phase II Investigation Recommended',
                details='Consultant recommends additional investigation',
                action='Obtain Phase II proposal and evaluate scope/timing'
            ))

        return issues
