"""Data models for rental property depreciation."""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class AssetClass(Enum):
    """IRS asset classification for MACRS recovery periods."""
    APPLIANCES = "appliances"
    CARPET_FLOORING = "carpet_flooring"
    CABINETS_DOORS = "cabinets_doors"
    LAND_IMPROVEMENTS = "land_improvements"
    BUILDING_STRUCTURE = "building_structure"


RECOVERY_PERIODS: dict[AssetClass, float] = {
    AssetClass.APPLIANCES: 5,
    AssetClass.CARPET_FLOORING: 5,
    AssetClass.CABINETS_DOORS: 7,
    AssetClass.LAND_IMPROVEMENTS: 15,
    AssetClass.BUILDING_STRUCTURE: 27.5,
}


@dataclass
class Component:
    """A segregated component of a rental property."""
    asset_class: AssetClass
    cost: float
    description: str = ""

    @property
    def recovery_period(self) -> float:
        return RECOVERY_PERIODS[self.asset_class]


@dataclass
class Property:
    """A rental property with cost segregation."""
    address: str
    total_cost: float
    land_value: float
    placed_in_service: date
    components: list[Component] = field(default_factory=list)
    bonus_depreciation_rate: float = 0.0
    annual_rental_income: float = 0.0

    @property
    def depreciable_basis(self) -> float:
        """Total cost minus land value."""
        return self.total_cost - self.land_value

    def validate(self) -> bool:
        """Check that component costs sum to depreciable basis."""
        component_total = sum(c.cost for c in self.components)
        return abs(component_total - self.depreciable_basis) < 0.01


@dataclass
class YearlyDepreciation:
    """Depreciation for a single component in a single year."""
    year: int
    asset_class: AssetClass
    regular_depreciation: float
    bonus_depreciation: float = 0.0

    @property
    def total(self) -> float:
        return self.regular_depreciation + self.bonus_depreciation


@dataclass
class DepreciationSchedule:
    """Complete depreciation schedule for a property."""
    property_address: str
    placed_in_service: date
    entries: list[YearlyDepreciation] = field(default_factory=list)

    def total_depreciation(self) -> float:
        return sum(e.total for e in self.entries)

    def year_total(self, year: int) -> float:
        return sum(e.total for e in self.entries if e.year == year)

    def component_total(self, asset_class: AssetClass) -> float:
        return sum(e.total for e in self.entries
                   if e.asset_class == asset_class)

    def year_range(self) -> tuple[int, int]:
        if not self.entries:
            return (0, 0)
        years = [e.year for e in self.entries]
        return (min(years), max(years))
