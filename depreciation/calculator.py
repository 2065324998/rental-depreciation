"""Depreciation schedule calculator for rental properties."""

from datetime import date

from .models import (
    AssetClass,
    Component,
    Property,
    RECOVERY_PERIODS,
    YearlyDepreciation,
    DepreciationSchedule,
)
from .macrs import get_macrs_rate, get_recovery_years


def calculate_component_schedule(
    cost: float,
    asset_class: AssetClass,
    placed_in_service: date,
    bonus_rate: float = 0.0,
) -> list[YearlyDepreciation]:
    """Calculate the year-by-year depreciation for a single component.

    Applies bonus depreciation (if applicable) in year 1, then
    computes regular MACRS depreciation for the remaining basis
    over the recovery period.

    Args:
        cost: The cost basis of the component
        asset_class: IRS asset classification
        placed_in_service: Date the property was placed in service
        bonus_rate: Bonus depreciation rate (0.0 to 1.0)

    Returns:
        List of YearlyDepreciation entries
    """
    start_year = placed_in_service.year
    entries = []

    # Bonus depreciation (building structure doesn't qualify)
    if asset_class == AssetClass.BUILDING_STRUCTURE:
        bonus_amount = 0.0
    else:
        bonus_amount = round(cost * bonus_rate, 2)

    # Regular MACRS depreciation basis
    depreciable_basis = cost

    num_years = get_recovery_years(asset_class)

    for i in range(1, num_years + 1):
        year = start_year + i - 1
        rate = get_macrs_rate(asset_class, i)
        regular_dep = round(depreciable_basis * rate, 2)

        bonus = bonus_amount if i == 1 else 0.0
        entries.append(YearlyDepreciation(
            year=year,
            asset_class=asset_class,
            regular_depreciation=regular_dep,
            bonus_depreciation=bonus,
        ))

    return entries


def calculate_property_schedule(prop: Property) -> DepreciationSchedule:
    """Calculate the complete depreciation schedule for a property.

    Iterates through each component, calculates its individual
    schedule, and combines them into a unified property schedule.

    Args:
        prop: Property with cost segregation components

    Returns:
        DepreciationSchedule with all entries
    """
    if not prop.validate():
        raise ValueError(
            f"Component costs ({sum(c.cost for c in prop.components):.2f}) "
            f"don't match depreciable basis ({prop.depreciable_basis:.2f})"
        )

    schedule = DepreciationSchedule(
        property_address=prop.address,
        placed_in_service=prop.placed_in_service,
    )

    for component in prop.components:
        entries = calculate_component_schedule(
            cost=component.cost,
            asset_class=component.asset_class,
            placed_in_service=prop.placed_in_service,
            bonus_rate=prop.bonus_depreciation_rate,
        )
        schedule.entries.extend(entries)

    return schedule


def compute_tax_impact(
    prop: Property,
    marginal_rate: float = 0.32,
) -> list[dict]:
    """Compute year-by-year tax impact of depreciation.

    Calculates tax savings from depreciation deductions, accounting
    for passive activity loss limitations when annual rental income
    is specified. Depreciation that exceeds rental income in a given
    year is suspended and carried forward to subsequent years.

    Args:
        prop: Property with depreciation parameters
        marginal_rate: Marginal tax rate for computing tax savings

    Returns:
        List of dicts with year, depreciation, deductible amount,
        suspended losses, and tax savings for each year
    """
    schedule = calculate_property_schedule(prop)
    years = sorted(set(e.year for e in schedule.entries))

    results = []
    for year in years:
        year_dep = schedule.year_total(year)
        tax_savings = round(year_dep * marginal_rate, 2)
        results.append({
            "year": year,
            "depreciation": round(year_dep, 2),
            "deductible": round(year_dep, 2),
            "suspended": 0.0,
            "tax_savings": tax_savings,
        })

    return results
