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
    def _execute(self) -> bool:
        pass

    def _check(self) -> bool:
        return True

    def _after(self, result: bool) -> bool:
        return result

    def execute(self) -> bool:
        result = False
        if self._check():
            result = self._execute()
        return self._after(result)


@dataclass(kw_only=True)
class WithDriver:
    driver: Driver


@dataclass(kw_only=True)
class With2Drivers(WithDriver):
    other_driver: Driver


@dataclass(kw_only=True)
class WithCity:
    city: City


@dataclass(kw_only=True)
class WithFuelAmount:
    fuel: int


class EnterCity(Action, WithDriver, WithCity):
    def _execute(self) -> bool:
        if not self.driver.city:
            self.driver.city = self.city
            self.driver.capacity = self.city.init_capacity
            self.driver.fuel = self.city.init_fuel
            return True
        return False


class LeaveCity(Action, WithDriver):
    def _execute(self) -> bool:
        if not self.driver.city:
            return False
        if self.driver.fuel >= self.driver.city.price_win:
            self.driver.sub_fuel(self.driver.city.price_win)
            self.driver.city = None
            return True
        return False


class ExpandTank(Action, WithDriver):
    def _execute(self) -> bool:
        if not self.driver.city:
            return False
        if self.driver.fuel >= self.driver.city.canister_price:
            self.driver.sub_fuel(self.driver.city.canister_price)
            self.driver.inc_capacity(self.driver.city.canister_capacity)
            return True
        return False


class GiftFuel(Action, With2Drivers, WithFuelAmount):
    def _execute(self) -> bool:
        if not self.driver.city or self.driver.city != self.other_driver.city:
            return False
        fuel = min(self.fuel, self.driver.fuel, self.other_driver.free_space)
        if fuel > 0:
            self.driver.sub_fuel(fuel)
            self.other_driver.add_fuel(fuel)
            return True
        return False


class FillUpCar(Action, WithDriver):
    def _execute(self) -> bool:
        if not self.driver.city:
            return False
        if not self.driver.free_space:
            return False
        fuel = self.driver.city.station_capacity
        fuel = int(self.driver.rand_value(fuel))
        fuel = min(fuel, self.driver.free_space)
        if fuel > 0:
            self.driver.add_fuel(fuel)
            return True
        return False


class StealFuel(Action, With2Drivers):
    def _execute(self) -> bool:
        if not self.driver.city or self.driver.city != self.other_driver.city:
            return False
        if not self.driver.free_space:
            return False
        defend = (
            self.other_driver.city.protection_force if self.other_driver.city else 0
        )
        defend = self.other_driver.rand_value(defend)
        if defend >= 1.0:
            return False
        fuel = self.driver.city.steal_capacity if self.driver.city else 0
        fuel = int(self.driver.rand_value(fuel))
        fuel = min(fuel, self.driver.free_space, self.other_driver.fuel)
        if fuel > 0:
            self.other_driver.sub_fuel(fuel)
            self.driver.add_fuel(fuel)
            return True
        return False


class Duel(Action, With2Drivers, WithFuelAmount):
    def _execute(self) -> bool:
        if not self.driver.city or self.driver.city != self.other_driver.city:
            return False
        attack = self.driver.rand_value()
        defend = self.other_driver.rand_value()
        success = attack >= defend
        winner = self.driver if success else self.other_driver
        loser = self.other_driver if success else self.driver
        fuel = min(self.fuel, winner.free_space, loser.fuel)
        if fuel > 0:
            loser.sub_fuel(fuel)
            winner.add_fuel(fuel)
            return True
        return False
