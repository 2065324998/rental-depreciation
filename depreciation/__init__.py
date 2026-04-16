"""Rental property MACRS depreciation calculator."""

from .models import (
    AssetClass,
    Component,
    Property,
    YearlyDepreciation,
    DepreciationSchedule,
    RECOVERY_PERIODS,
)
from .calculator import (
    calculate_component_schedule,
    calculate_property_schedule,
    compute_tax_impact,
)
from .macrs import get_macrs_rate, get_recovery_years

__all__ = [
    "AssetClass",
    "Component",
    "Property",
    "YearlyDepreciation",
    "DepreciationSchedule",
    "RECOVERY_PERIODS",
    "calculate_component_schedule",
    "calculate_property_schedule",
    "compute_tax_impact",
    "get_macrs_rate",
    "get_recovery_years",
]
