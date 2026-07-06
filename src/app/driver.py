from dataclasses import dataclass
from random import uniform
from typing import Self

from app.city import City
from app.cooldown import CoolDownContainer


@dataclass(kw_only=True)
class Driver(CoolDownContainer):
    id: int = 0
    name: str = ""
    slug: str = ""
    city: City | None = None
    fuel: int = 0
    capacity: int = 0
    luck: float = 1.0

    @property
    def free_space(self) -> int:
        return max(0, self.capacity - self.fuel)

    @property
    def percentage(self) -> float:
        return float(0.0 if not self.capacity else self.fuel / self.capacity)

    def add_fuel(self, amount: int) -> Self:
        amount = max(0, amount)
        self.fuel = min(self.capacity, self.fuel + amount)
        return self

    def sub_fuel(self, amount: int) -> Self:
        amount = max(0, amount)
        self.fuel = max(0, self.fuel - amount)
        return self

    def inc_capacity(self, amount: int) -> Self:
        amount = max(0, amount)
        self.capacity += amount
        return self

    def dec_capacity(self, amount: int) -> Self:
        amount = max(0, amount)
        self.capacity = max(0, self.capacity - amount)
        self.fuel = min(self.fuel, self.capacity)
        return self

    def rand_value(self, high: float = 1.0) -> float:
        return uniform(0.0, self.luck * high)
