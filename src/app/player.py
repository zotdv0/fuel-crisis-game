from abc import ABC, abstractmethod
from typing import Any, Self

from sqlalchemy.ext.asyncio import AsyncEngine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.command_base import CommandBase
from core.actions import (
    Action,
    Duel,
    EnterCity,
    ExpandTank,
    FillUpCar,
    GiftFuel,
    LeaveCity,
    StealFuel,
)
from core.city import City
from core.driver import Driver
from storage.repository import CityRepository, DriverRepository


class PlayerCommandBase(CommandBase, ABC):
    @abstractmethod
    def action(self) -> Action:
        pass

    async def execute(self) -> Self | None:
        result = self.action().execute()
        return self if result else None


# ============================================================ #


class DriverCommandBase(PlayerCommandBase, ABC):
    driver_id: int = 0
    driver: Driver | None = None

    def __init__(
        self,
        engine: AsyncEngine,
        driver_id: int,
        **kwargs: dict[str, Any],
    ) -> None:
        super().__init__(engine=engine, **kwargs)
        self.driver_id = driver_id

    async def load(self, session: AsyncSession) -> None:
        self.driver = await DriverRepository(session).load(self.driver_id)

    async def save(self, session: AsyncSession) -> None:
        self.driver_id = (
            await DriverRepository(session).save(self.driver)
            if self.driver is not None
            else 0
        )


class EnterCityCommand(DriverCommandBase):
    city_id: int = 0
    city: City | None = None

    def __init__(
        self,
        engine: AsyncEngine,
        driver_id: int,
        city_id: int,
        **kwargs: dict[str, Any],
    ) -> None:
        super().__init__(engine=engine, driver_id=driver_id, **kwargs)
        self.city_id = city_id

    async def load(self, session: AsyncSession) -> None:
        self.city = await CityRepository(session).load(self.city_id)
        self.driver = await DriverRepository(session).load(self.driver_id)

    def action(self) -> EnterCity | None:
        if self.city and self.driver:
            return EnterCity(city=self.city, driver=self.driver)
        return None


class LeaveCityCommand(DriverCommandBase):
    def action(self) -> LeaveCity | None:
        if self.driver:
            return LeaveCity(driver=self.driver)
        return None


class ExpandTankCommand(DriverCommandBase):
    def action(self) -> ExpandTank | None:
        if self.driver:
            return ExpandTank(driver=self.driver)
        return None

    async def execute(self) -> Self | None:
        before = self.driver.capacity
        result = await super().execute()
        after = self.driver.capacity
        return self if result and after > before else None


class FillUpCarCommand(DriverCommandBase):
    def action(self) -> FillUpCar | None:
        if self.driver:
            return FillUpCar(driver=self.driver)
        return None

    async def execute(self) -> Self | None:
        before = self.driver.fuel
        result = await super().execute()
        after = self.driver.fuel
        return self if result and after > before else None


# ============================================================ #


class TwoDriversCommandBase(DriverCommandBase, ABC):
    other_driver_id: int = 0
    other_driver: Driver | None = None

    def __init__(
        self,
        engine: AsyncEngine,
        driver_id: int,
        other_driver_id: int,
        **kwargs: dict[str, Any],
    ) -> None:
        super().__init__(engine=engine, driver_id=driver_id, **kwargs)
        self.other_driver_id = other_driver_id

    async def load(self, session: AsyncSession) -> None:
        await super().load(session)
        self.other_driver = await DriverRepository(session).load(self.other_driver_id)

    async def save(self, session: AsyncSession) -> None:
        await super().save(session)
        self.other_driver_id = (
            await DriverRepository(session).save(self.other_driver)
            if self.other_driver
            else 0
        )


class StealFuelCommand(TwoDriversCommandBase):
    def action(self) -> StealFuel | None:
        if self.driver and self.other_driver:
            return StealFuel(driver=self.driver, other_driver=self.other_driver)
        return None

    async def execute(self) -> Self | None:
        before = self.driver.fuel
        result = await super().execute()
        after = self.driver.fuel
        return self if result and after > before else None


class GiftFuelCommand(TwoDriversCommandBase):
    fuel: int = 0

    def __init__(
        self,
        engine: AsyncEngine,
        driver_id: int,
        other_driver_id: int,
        fuel: int,
        **kwargs: dict[str, Any],
    ) -> None:
        super().__init__(
            engine=engine,
            driver_id=driver_id,
            other_driver_id=other_driver_id,
            **kwargs,
        )
        self.fuel = fuel

    def action(self) -> GiftFuel | None:
        if self.driver and self.other_driver:
            return GiftFuel(
                driver=self.driver,
                other_driver=self.other_driver,
                fuel=self.fuel,
            )
        return None

    async def execute(self) -> Self | None:
        before = self.other_driver.fuel
        result = await super().execute()
        after = self.other_driver.fuel
        return self if result and after > before else None


class DuelCommand(TwoDriversCommandBase):
    fuel: int = 0

    def __init__(
        self,
        engine: AsyncEngine,
        driver_id: int,
        other_driver_id: int,
        fuel: int,
        **kwargs: dict[str, Any],
    ) -> None:
        super().__init__(
            engine=engine,
            driver_id=driver_id,
            other_driver_id=other_driver_id,
            **kwargs,
        )
        self.fuel = fuel

    def action(self) -> Duel | None:
        if self.driver and self.other_driver:
            return Duel(
                driver=self.driver,
                other_driver=self.other_driver,
                fuel=self.fuel,
            )
        return None

    async def execute(self) -> Self | None:
        before = self.driver.fuel
        result = await super().execute()
        after = self.driver.fuel
        return self if result and after > before else None
