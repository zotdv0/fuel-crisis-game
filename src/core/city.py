from dataclasses import dataclass, field

from core.cooldown import CoolDownContainer


@dataclass(kw_only=True)
class City(CoolDownContainer):
    id: int = 0
    name: str = ""

    win_price: int = 0
    init_fuel: int = 0
    init_capacity: int = 0
    station_capacity: int = 0
    canister_capacity: int = 0
    canister_price: int = 0
    steal_capacity: int = 0
    protection_force: float = 0.0
    init_cooldown_durations: dict[str, int] = field(default_factory=dict, kw_only=True)
