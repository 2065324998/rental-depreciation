"""Tests for depreciation data models."""

import pytest
from datetime import date

from depreciation.models import (
    AssetClass,
    Component,
    Property,
    YearlyDepreciation,
    DepreciationSchedule,
    RECOVERY_PERIODS,
)


class TestAssetClass:
    def test_recovery_periods(self):
        assert RECOVERY_PERIODS[AssetClass.APPLIANCES] == 5
        assert RECOVERY_PERIODS[AssetClass.CARPET_FLOORING] == 5
        assert RECOVERY_PERIODS[AssetClass.CABINETS_DOORS] == 7
        assert RECOVERY_PERIODS[AssetClass.LAND_IMPROVEMENTS] == 15
        assert RECOVERY_PERIODS[AssetClass.BUILDING_STRUCTURE] == 27.5

    def test_all_asset_classes_have_periods(self):
        for ac in AssetClass:
            assert ac in RECOVERY_PERIODS


class TestComponent:
    def test_creation(self):
        c = Component(AssetClass.APPLIANCES, 10000, "Kitchen appliances")
        assert c.asset_class == AssetClass.APPLIANCES
        assert c.cost == 10000
        assert c.description == "Kitchen appliances"

    def test_recovery_period(self):
        c = Component(AssetClass.CABINETS_DOORS, 5000)
        assert c.recovery_period == 7


class TestProperty:
    def test_depreciable_basis(self):
        p = Property("123 Main St", 500000, 75000, date(2024, 1, 1))
        assert p.depreciable_basis == 425000

    def test_zero_land(self):
        p = Property("456 Oak Ave", 300000, 0, date(2024, 6, 1))
        assert p.depreciable_basis == 300000

    def test_validate_passes(self):
        p = Property(
            "123 Main St", 100000, 20000, date(2024, 1, 1),
            components=[Component(AssetClass.BUILDING_STRUCTURE, 80000)],
        )
        assert p.validate()

    def test_validate_fails(self):
        p = Property(
            "123 Main St", 100000, 20000, date(2024, 1, 1),
            components=[Component(AssetClass.BUILDING_STRUCTURE, 50000)],
        )
        assert not p.validate()


class TestYearlyDepreciation:
    def test_total(self):
        yd = YearlyDepreciation(2024, AssetClass.APPLIANCES, 1000, 5000)
        assert yd.total == 6000

    def test_total_no_bonus(self):
        yd = YearlyDepreciation(2024, AssetClass.BUILDING_STRUCTURE, 7273)
        assert yd.total == 7273


class TestDepreciationSchedule:
    def test_year_total(self):
        s = DepreciationSchedule("123 Main", date(2024, 1, 1))
        s.entries = [
            YearlyDepreciation(2024, AssetClass.APPLIANCES, 1000, 500),
            YearlyDepreciation(2024, AssetClass.BUILDING_STRUCTURE, 2000, 0),
            YearlyDepreciation(2025, AssetClass.APPLIANCES, 800, 0),
        ]
        assert s.year_total(2024) == 3500
        assert s.year_total(2025) == 800

    def test_component_total(self):
        s = DepreciationSchedule("123 Main", date(2024, 1, 1))
        s.entries = [
            YearlyDepreciation(2024, AssetClass.APPLIANCES, 1000, 500),
            YearlyDepreciation(2025, AssetClass.APPLIANCES, 800, 0),
        ]
        assert s.component_total(AssetClass.APPLIANCES) == 2300

    def test_total_depreciation(self):
        s = DepreciationSchedule("123 Main", date(2024, 1, 1))
        s.entries = [
            YearlyDepreciation(2024, AssetClass.APPLIANCES, 1000, 500),
            YearlyDepreciation(2024, AssetClass.BUILDING_STRUCTURE, 2000, 0),
        ]
        assert s.total_depreciation() == 3500

    def test_year_range(self):
        s = DepreciationSchedule("123 Main", date(2024, 1, 1))
        s.entries = [
            YearlyDepreciation(2024, AssetClass.APPLIANCES, 1000),
            YearlyDepreciation(2030, AssetClass.APPLIANCES, 500),
        ]
        assert s.year_range() == (2024, 2030)
