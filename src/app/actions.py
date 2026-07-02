from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.city import City
from app.driver import Driver


@dataclass
class Action(ABC):
    driver: Driver

    @abstractmethod
    def execute(self) -> bool:
        pass


class EnterCity(Action):
    city: City

    def execute(self) -> bool:
        if not self.driver.city:
            self.driver.city = self.city
            self.driver.capacity = self.city.init_capacity
            self.driver.fuel = self.city.init_fuel
            return True
        return False


class LeaveCity(Action):
    def execute(self) -> bool:
        if not self.driver.city:
            return False
        if self.driver.fuel >= self.driver.city.price_win:
            self.driver.sub_fuel(self.driver.city.price_win)
            self.driver.city = None
            return True
        return False
