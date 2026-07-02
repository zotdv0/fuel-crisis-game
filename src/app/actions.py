from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from app.city import City
from app.driver import Driver


class Action(ABC):
    def __init_subclass__(cls, **kwargs: dict[str, Any]) -> None:
        super().__init_subclass__(**kwargs)
        dataclass(cls)

    @abstractmethod
    def execute(self) -> bool:
        pass


@dataclass(kw_only=True)
class WithDriver:
    driver: Driver


@dataclass(kw_only=True)
class WithCity:
    city: City


class EnterCity(Action, WithDriver, WithCity):
    def execute(self) -> bool:
        if not self.driver.city:
            self.driver.city = self.city
            self.driver.capacity = self.city.init_capacity
            self.driver.fuel = self.city.init_fuel
            return True
        return False


class LeaveCity(Action, WithDriver):
    def execute(self) -> bool:
        if not self.driver.city:
            return False
        if self.driver.fuel >= self.driver.city.price_win:
            self.driver.sub_fuel(self.driver.city.price_win)
            self.driver.city = None
            return True
        return False
