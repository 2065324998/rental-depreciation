"""MACRS depreciation rate calculations for rental property components."""

from .models import AssetClass, RECOVERY_PERIODS


def get_macrs_rate(asset_class: AssetClass, year: int) -> float:
    """Get the MACRS depreciation rate for a given asset class and year.

    Uses the General Depreciation System (GDS) with the applicable
    depreciation method and convention for each asset class.

    Args:
        asset_class: The IRS asset classification
        year: The year number (1-based) in the recovery period

    Returns:
        The depreciation rate as a decimal (e.g., 0.20 for 20%)
    """
    recovery_period = RECOVERY_PERIODS[asset_class]

    if asset_class == AssetClass.BUILDING_STRUCTURE:
        # 27.5-year residential rental: straight-line
        if year < 1 or year > 28:
            return 0.0
        return 1.0 / recovery_period

    # Personal property and land improvements: straight-line
    total_years = int(recovery_period)
    if year < 1 or year > total_years:
        return 0.0
    return 1.0 / recovery_period


def get_recovery_years(asset_class: AssetClass) -> int:
    """Get the number of years in the depreciation schedule."""
    recovery_period = RECOVERY_PERIODS[asset_class]
    if asset_class == AssetClass.BUILDING_STRUCTURE:
        return 28
    return int(recovery_period)
