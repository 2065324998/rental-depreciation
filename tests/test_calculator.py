"""Tests for depreciation calculator."""

import pytest
from datetime import date

from depreciation.models import (
    AssetClass,
    Component,
    Property,
)
from depreciation.calculator import (
    calculate_component_schedule,
    calculate_property_schedule,
    compute_tax_impact,
)


class TestComponentSchedule:
    def test_five_year_year_one_no_bonus(self):
        """Year 1 of 5-year asset without bonus is 20% of cost."""
        entries = calculate_component_schedule(
            cost=10000, asset_class=AssetClass.APPLIANCES,
            placed_in_service=date(2024, 3, 15), bonus_rate=0.0)
        assert entries[0].regular_depreciation == 2000.0

    def test_building_no_bonus_depreciation(self):
        """Building structure should not receive bonus depreciation."""
        entries = calculate_component_schedule(
            cost=100000, asset_class=AssetClass.BUILDING_STRUCTURE,
            placed_in_service=date(2024, 1, 1), bonus_rate=0.80)
        assert entries[0].bonus_depreciation == 0.0

    def test_schedule_has_entries(self):
        """Calculator should return non-empty schedule."""
        entries = calculate_component_schedule(
            cost=50000, asset_class=AssetClass.CABINETS_DOORS,
            placed_in_service=date(2024, 6, 1), bonus_rate=0.0)
        assert len(entries) > 0
        assert all(e.regular_depreciation > 0 for e in entries)

    def test_nonzero_depreciation(self):
        """All depreciation entries should be positive."""
        entries = calculate_component_schedule(
            cost=25000, asset_class=AssetClass.LAND_IMPROVEMENTS,
            placed_in_service=date(2024, 1, 1), bonus_rate=0.0)
        for e in entries:
            assert e.regular_depreciation > 0

    def test_building_year_two_amount(self):
        """Building year 2 should be full annual depreciation."""
        entries = calculate_component_schedule(
            cost=275000, asset_class=AssetClass.BUILDING_STRUCTURE,
            placed_in_service=date(2024, 7, 1), bonus_rate=0.0)
        assert entries[1].regular_depreciation == 10000.0


class TestPropertySchedule:
    def test_schedule_created(self):
        """Property schedule should be created for valid property."""
        prop = Property(
            address="456 Oak St",
            total_cost=200000,
            land_value=30000,
            placed_in_service=date(2024, 1, 1),
            components=[
                Component(AssetClass.BUILDING_STRUCTURE, 170000),
            ],
            bonus_depreciation_rate=0.0,
        )
        schedule = calculate_property_schedule(prop)
        assert schedule.property_address == "456 Oak St"
        assert len(schedule.entries) > 0

    def test_invalid_property_raises(self):
        """Mismatched component costs should raise ValueError."""
        prop = Property(
            address="789 Elm",
            total_cost=200000,
            land_value=30000,
            placed_in_service=date(2024, 1, 1),
            components=[
                Component(AssetClass.BUILDING_STRUCTURE, 100000),
            ],
        )
        with pytest.raises(ValueError):
            calculate_property_schedule(prop)

    def test_schedule_address(self):
        """Schedule should preserve property address."""
        prop = Property(
            address="999 Pine Rd",
            total_cost=150000,
            land_value=25000,
            placed_in_service=date(2024, 4, 1),
            components=[
                Component(AssetClass.BUILDING_STRUCTURE, 125000),
            ],
        )
        schedule = calculate_property_schedule(prop)
        assert schedule.property_address == "999 Pine Rd"


class TestTaxImpact:
    def test_tax_impact_basic(self):
        """Tax impact should produce results with positive savings."""
        prop = Property(
            address="789 Pine",
            total_cost=200000,
            land_value=30000,
            placed_in_service=date(2024, 1, 1),
            components=[Component(AssetClass.BUILDING_STRUCTURE, 170000)],
            bonus_depreciation_rate=0.0,
            annual_rental_income=0.0,
        )
        results = compute_tax_impact(prop, marginal_rate=0.30)
        assert len(results) > 0
        assert results[0]["tax_savings"] > 0
        assert results[0]["year"] == 2024

    def test_tax_impact_has_required_fields(self):
        """Each result should have all required fields."""
        prop = Property(
            address="321 Elm",
            total_cost=100000,
            land_value=15000,
            placed_in_service=date(2024, 6, 1),
            components=[Component(AssetClass.BUILDING_STRUCTURE, 85000)],
        )
        results = compute_tax_impact(prop)
        for r in results:
            assert "year" in r
            assert "depreciation" in r
            assert "tax_savings" in r
