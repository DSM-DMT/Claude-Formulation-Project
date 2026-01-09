"""Plan & Cost Review Report Processor"""

import re
from .base_processor import BaseProcessor
from ..utils import create_issue


class PlanCostProcessor(BaseProcessor):
    """Processor for plan & cost review reports."""

    report_type = "plan_cost_review"

    def extract_fields(self) -> dict:
        """Extract plan & cost review-specific fields."""
        proposed = self._find_currency([
            'Proposed Budget', 'Sponsor Budget', 'Submitted Budget'
        ])
        reviewed = self._find_currency([
            'Reviewed Budget', 'Assessed Budget', 'Our Assessment', 'Recommended Budget'
        ])

        data = {
            'property_address': self._extract_address(),
            'report_date': self._find_date(['Report Date', 'Date', 'Review Date']),
            'reviewer': self._find_reviewer(),
            'proposed_budget': proposed,
            'reviewed_budget': reviewed,
            'budget_variance': (reviewed - proposed) if (proposed and reviewed) else None,
            'hard_cost_psf': self._find_hard_cost_psf(),
            'scope_adequacy': self._is_scope_adequate(),
            'scope_concerns': self._find_scope_concerns(),
            'missing_items': self._find_missing_items(),
            'recommended_contingency': self._find_percentage([
                'Recommended Contingency', 'Suggest Contingency'
            ]),
            'overall_opinion': self._find_overall_opinion()
        }
        return data

    def _find_reviewer(self) -> str:
        """Find the review firm name."""
        patterns = [
            r'Prepared [Bb]y[:\s]*([^\n]+)',
            r'Review [Bb]y[:\s]*([^\n]+)',
            r'Reviewer[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text)
            if match:
                return match.group(1).strip()
        return ""

    def _find_hard_cost_psf(self) -> float:
        """Find hard cost per square foot."""
        patterns = [
            r'hard cost[s]?\s*(?:per sf|\/sf|psf)[:\s]*\$?([\d,\.]+)',
            r'\$?([\d,\.]+)\s*(?:per sf|\/sf|psf)\s*hard',
            r'cost per (?:square foot|sf)[:\s]*\$?([\d,\.]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group(1).replace(',', ''))
                except ValueError:
                    pass
        return 0.0

    def _is_scope_adequate(self) -> bool:
        """Check if scope is deemed adequate."""
        text_lower = self.text.lower()

        # Check for inadequacy indicators
        if any(phrase in text_lower for phrase in [
            'scope is inadequate', 'scope appears inadequate',
            'underbudgeted', 'insufficient scope',
            'scope does not include', 'missing from scope'
        ]):
            return False

        # Check for adequacy indicators
        if any(phrase in text_lower for phrase in [
            'scope is adequate', 'scope appears adequate',
            'appropriately budgeted', 'scope is complete'
        ]):
            return True

        return True  # Default to adequate if unclear

    def _find_scope_concerns(self) -> list:
        """Find scope concerns."""
        concerns = []

        concern_patterns = [
            r'concern[s]?[:\s]*([^\n]+)',
            r'inadequate[:\s]*([^\n]+)',
            r'underbudgeted[:\s]*([^\n]+)',
            r'insufficient[:\s]*([^\n]+)'
        ]

        for pattern in concern_patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            concerns.extend([m.strip() for m in matches if m.strip()])

        return concerns[:5]

    def _find_missing_items(self) -> list:
        """Find missing scope items."""
        missing = []

        patterns = [
            r'missing[:\s]*([^\n]+)',
            r'not included[:\s]*([^\n]+)',
            r'omitted[:\s]*([^\n]+)',
            r'should include[:\s]*([^\n]+)'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            missing.extend([m.strip() for m in matches if m.strip()])

        return missing[:5]

    def _find_overall_opinion(self) -> str:
        """Find overall opinion/conclusion."""
        patterns = [
            r'(?:overall|in summary|conclusion)[:\s]*([^\n\.]+)',
            r'opinion[:\s]*([^\n\.]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def flag_issues(self) -> list:
        """Override to add specific plan/cost review issue flagging."""
        issues = super().flag_issues()

        # Check scope adequacy
        if not self.extracted_data.get('scope_adequacy'):
            concerns = self.extracted_data.get('scope_concerns', [])
            issues.insert(0, create_issue(
                report_type='Plan & Cost Review',
                severity='high',
                issue='Scope Deemed Inadequate',
                details='; '.join(concerns) if concerns else 'Reviewer identified scope deficiencies',
                action='Require scope revision. Adjust budget accordingly. '
                       'Consider increased contingency.'
            ))

        # Check budget variance
        variance = self.extracted_data.get('budget_variance')
        proposed = self.extracted_data.get('proposed_budget')
        if variance and proposed and abs(variance) > proposed * 0.05:  # >5% variance
            severity = 'high' if variance > 0 else 'medium'
            direction = 'higher' if variance > 0 else 'lower'
            issues.append(create_issue(
                report_type='Plan & Cost Review',
                severity=severity,
                issue=f'Budget Variance: Reviewer assessment ${abs(variance):,.0f} {direction}',
                details=f'Proposed: ${proposed:,.0f}, Reviewed: ${proposed + variance:,.0f}',
                action='Reconcile budget differences. Adjust underwriting if needed.'
            ))

        # Check for missing items
        missing = self.extracted_data.get('missing_items', [])
        if missing:
            issues.append(create_issue(
                report_type='Plan & Cost Review',
                severity='medium',
                issue='Missing Scope Items Identified',
                details='; '.join(missing),
                action='Require sponsor to address missing items or adjust budget.'
            ))

        return issues
