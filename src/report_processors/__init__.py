"""
Report Processors Package

Type-specific processors for each real estate report.
"""

from .base_processor import BaseProcessor
from .appraisal_processor import AppraisalProcessor
from .phase_i_processor import PhaseIProcessor
from .radon_processor import RadonProcessor
from .tax_processor import TaxProcessor
from .zoning_processor import ZoningProcessor
from .cost_to_complete_processor import CostToCompleteProcessor
from .plan_cost_processor import PlanCostProcessor
from .pca_processor import PCAProcessor

PROCESSORS = {
    'appraisal': AppraisalProcessor,
    'phase_i_esa': PhaseIProcessor,
    'radon': RadonProcessor,
    'tax_analysis': TaxProcessor,
    'zoning': ZoningProcessor,
    'cost_to_complete': CostToCompleteProcessor,
    'plan_cost_review': PlanCostProcessor,
    'pca': PCAProcessor
}


def get_processor(report_type: str) -> BaseProcessor:
    """Get the appropriate processor for a report type."""
    processor_class = PROCESSORS.get(report_type)
    if processor_class:
        return processor_class()
    raise ValueError(f"Unknown report type: {report_type}")


__all__ = [
    'BaseProcessor',
    'AppraisalProcessor',
    'PhaseIProcessor',
    'RadonProcessor',
    'TaxProcessor',
    'ZoningProcessor',
    'CostToCompleteProcessor',
    'PlanCostProcessor',
    'PCAProcessor',
    'PROCESSORS',
    'get_processor'
]
