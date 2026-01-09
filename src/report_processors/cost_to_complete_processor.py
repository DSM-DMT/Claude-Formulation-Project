"""Cost to Complete Report Processor"""

import re
from .base_processor import BaseProcessor
from ..utils import create_issue


class CostToCompleteProcessor(BaseProcessor):
    """Processor for cost to complete reports."""

    report_type = "cost_to_complete"

    def extract_fields(self) -> dict:
        """Extract cost to complete-specific fields."""
        total_budget = self._find_currency([
            'Total Budget', 'Total Project Cost', 'Project Budget'
        ])
        costs_to_date = self._find_currency([
            'Costs to Date', 'Spent to Date', 'Completed Costs'
        ])
        remaining = self._find_currency([
            'Remaining Costs', 'Cost to Complete', 'Remaining Budget'
        ])

        # Calculate remaining if we have total and spent
        if total_budget and costs_to_date and not remaining:
            remaining = total_budget - costs_to_date

        data = {
            'property_address': self._extract_address(),
            'report_date': self._find_date(['Report Date', 'Date', 'As of']),
            'consultant': self._find_consultant(),
            'total_budget': total_budget,
            'costs_to_date': costs_to_date,
            'remaining_costs': remaining,
            'hard_costs_remaining': self._find_currency([
                'Hard Costs Remaining', 'Remaining Hard Costs'
            ]),
            'soft_costs_remaining': self._find_currency([
                'Soft Costs Remaining', 'Remaining Soft Costs'
            ]),
            'contingency': self._find_currency(['Contingency', 'Construction Contingency']),
            'contingency_percentage': self._find_percentage(['Contingency']),
            'completion_percentage': self._find_completion_percentage(),
            'estimated_completion_date': self._find_date([
                'Completion Date', 'Estimated Completion', 'Substantial Completion'
            ]),
            'holdback_recommended': self._find_currency([
                'Holdback', 'Recommended Holdback', 'Required Holdback'
            ]),
            'budget_variances': self._find_variances(),
            'change_orders': self._find_change_orders()
        }
        return data

    def _find_consultant(self) -> str:
        """Find the cost consultant firm name."""
        patterns = [
            r'Prepared [Bb]y[:\s]*([^\n]+)',
            r'Submitted [Bb]y[:\s]*([^\n]+)',
            r'Consultant[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text)
            if match:
                return match.group(1).strip()
        return ""

    def _find_completion_percentage(self) -> float:
        """Find project completion percentage."""
        patterns = [
            r'([\d\.]+)\s*%\s*complete',
            r'completion[:\s]*([\d\.]+)\s*%',
            r'percent complete[:\s]*([\d\.]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, self.text, re.IGNORECASE)
            if match:
                try:
                    pct = float(match.group(1))
                    return pct / 100 if pct > 1 else pct
                except ValueError:
                    pass
        return 0.0

    def _find_variances(self) -> list:
        """Find budget variances."""
        variances = []
        patterns = [
            r'variance[:\s]*([^\n]+)',
            r'over budget[:\s]*([^\n]+)',
            r'under budget[:\s]*([^\n]+)'
        ]
        for pattern in patterns:
            matches = re.findall(pattern, self.text, re.IGNORECASE)
            variances.extend([m.strip() for m in matches])
        return variances[:5]

    def _find_change_orders(self) -> list:
        """Find change order information."""
        orders = []
        pattern = r'change order[s]?[:\s#]*(\d+)?[:\s]*([^\n]+)?'
        matches = re.findall(pattern, self.text, re.IGNORECASE)
        for num, desc in matches:
            if desc:
                orders.append(f"CO#{num}: {desc.strip()}" if num else desc.strip())
        return orders[:10]

    def flag_issues(self) -> list:
        """Override to add specific cost-related issue flagging."""
        issues = super().flag_issues()

        total = self.extracted_data.get('total_budget', 0)
        spent = self.extracted_data.get('costs_to_date', 0)
        completion = self.extracted_data.get('completion_percentage', 0)

        # Check for cost overruns
        if total and spent and completion:
            expected_spend = total * completion
            if spent > expected_spend * 1.1:  # 10% over expected
                issues.insert(0, create_issue(
                    report_type='Cost to Complete',
                    severity='high',
                    issue='Project Costs Exceeding Budget',
                    details=f'Spent ${spent:,.0f} at {completion:.0%} complete '
                            f'(expected ~${expected_spend:,.0f})',
                    action='Review cost overrun causes. Evaluate contingency adequacy. '
                           'Consider increased holdback.'
                ))

        # Check contingency
        contingency_pct = self.extracted_data.get('contingency_percentage', 0)
        if contingency_pct and contingency_pct < 0.05:  # Less than 5%
            issues.append(create_issue(
                report_type='Cost to Complete',
                severity='medium',
                issue=f'Low Contingency ({contingency_pct:.1%})',
                details='Contingency below typical 5-10% range',
                action='Evaluate risk tolerance. Consider requiring higher contingency.'
            ))

        return issues
