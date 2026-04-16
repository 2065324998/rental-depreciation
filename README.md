# Rental Property Depreciation Calculator

A Python library for calculating MACRS depreciation schedules
for short-term rental properties with cost segregation.

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```python
from datetime import date
from depreciation import Property, Component, AssetClass, calculate_property_schedule

prop = Property(
    address="123 Main St",
    total_cost=500000,
    land_value=75000,
    placed_in_service=date(2024, 7, 1),
    components=[
        Component(AssetClass.APPLIANCES, 30000),
        Component(AssetClass.BUILDING_STRUCTURE, 395000),
    ],
    bonus_depreciation_rate=0.60,
)

schedule = calculate_property_schedule(prop)
for entry in schedule.entries:
    print(f"Year {entry.year}: ${entry.total:,.2f}")
```
