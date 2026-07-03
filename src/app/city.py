from dataclasses import dataclass


@dataclass(kw_only=True)
class City:
    id: int
    name: str

    init_fuel: int = 0
    init_capacity: int = 0
    station_capacity: int = 0
    canister_capacity: int = 0
    canister_price: int = 0
    steal_capacity: int = 0
    protection_force: float = 0.0
    price_win: int = 0
