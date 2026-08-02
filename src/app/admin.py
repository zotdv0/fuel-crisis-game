from abc import ABC
from typing import Any, Self

from sqlmodel.ext.asyncio.session import AsyncSession

from app.command_base import CommandBase
from core.city import City
from core.cooldown import CoolDown
from core.driver import Driver
from storage.repository import CityRepository, DriverRepository


class AdminCommandBase(CommandBase, ABC):
    pass


# ============================================================ #


class AdminCityCommandBase(AdminCommandBase, ABC):
    city_id: int = 0
    city: City | None = None

    def reset(self) -> Self:
        self.city = None
        return super().reset()


class AdminCityCreateCommand(AdminCityCommandBase):
    def __init__(self, *, city: City, **kwargs: dict[str, Any]) -> None:
        self.city = city
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        pass

    async def save(self, session: AsyncSession) -> None:
        if self.city:
            self.city_id = await CityRepository(session).save(self.city)

    def reset(self) -> Self:
        self.city_id = 0
        self.city.id = 0
        super(AdminCommandBase).reset()
        return self


class AdminCityReadCommand(AdminCityCommandBase):
    def __init__(self, *, city_id: int, **kwargs: dict[str, Any]) -> None:
        self.city_id = city_id
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.city = await CityRepository(session).load(self.city_id)

    async def save(self, session: AsyncSession) -> None:
        pass


class AdminCityUpdateCommand(AdminCityCommandBase):
    update: dict[str, Any]

    def __init__(
        self, *, city_id: int, update: dict[str, Any], **kwargs: dict[str, Any]
    ) -> None:
        self.city_id = city_id
        self.update = update.copy()
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.city = await CityRepository(session).load(self.city_id)

    async def execute(self) -> Self | None:
        changed = False
        for k, v in self.update.items():
            if hasattr(self.city, k) and getattr(self.city, k) != v:
                setattr(self.city, k, v)
                changed = True
        return self if changed else None

    async def save(self, session: AsyncSession) -> None:
        if self.city:
            self.city_id = await CityRepository(session).save(self.city)


class AdminCityDeleteCommand(AdminCityCommandBase):
    def __init__(self, *, city_id: int, **kwargs: dict[str, Any]) -> None:
        self.city_id = city_id
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.city = await CityRepository(session).load(self.city_id)

    async def save(self, session: AsyncSession) -> None:
        if self.city:
            await CityRepository(session).delete(self.city.id)
            self.city = None
            self.city_id = 0


# ============================================================ #


class AdminDriverCommandBase(AdminCommandBase, ABC):
    driver_id: int = 0
    driver: Driver | None = None

    def reset(self) -> Self:
        self.driver = None
        return super().reset()


class AdminDriverCreateCommand(AdminDriverCommandBase):
    def __init__(self, *, driver: Driver, **kwargs: dict[str, Any]) -> None:
        self.driver = driver
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        pass

    async def save(self, session: AsyncSession) -> None:
        if self.driver:
            self.driver_id = await DriverRepository(session).save(self.driver)

    def reset(self) -> Self:
        self.driver_id = 0
        self.driver.id = 0
        super(AdminCommandBase).reset()
        return self


class AdminDriverReadCommand(AdminDriverCommandBase):
    def __init__(self, *, driver_id: int, **kwargs: dict[str, Any]) -> None:
        self.driver_id = driver_id
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.driver = await DriverRepository(session).load(self.driver_id)

    async def save(self, session: AsyncSession) -> None:
        pass


class AdminDriverUpdateCommand(AdminDriverCommandBase):
    update: dict[str, Any]

    def __init__(
        self, *, driver_id: int, update: dict[str, Any], **kwargs: dict[str, Any]
    ) -> None:
        self.driver_id = driver_id
        self.update = update.copy()
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.driver = await DriverRepository(session).load(self.driver_id)

    async def execute(self) -> Self | None:
        changed = False
        for k, v in self.update.items():
            if hasattr(self.driver, k) and getattr(self.driver, k) != v:
                setattr(self.driver, k, v)
                changed = True
        return self if changed else None

    async def save(self, session: AsyncSession) -> None:
        if self.driver:
            self.driver_id = await DriverRepository(session).save(self.driver)


class AdminDriverDeleteCommand(AdminDriverCommandBase):
    def __init__(self, *, driver_id: int, **kwargs: dict[str, Any]) -> None:
        self.driver_id = driver_id
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.driver = await DriverRepository(session).load(self.driver_id)

    async def save(self, session: AsyncSession) -> None:
        if self.driver:
            await DriverRepository(session).delete(self.driver.id)
            self.driver = None
            self.driver_id = 0


class AdminDriverAddEffectCommand(AdminDriverCommandBase):
    scope: str
    cooldown: CoolDown

    def __init__(
        self,
        *,
        driver_id: int,
        scope: str,
        cooldown: CoolDown,
        **kwargs: dict[str, Any],
    ) -> None:
        self.driver_id = driver_id
        self.scope = scope
        self.cooldown = cooldown
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.driver = await DriverRepository(session).load(self.driver_id)

    async def execute(self) -> Self | None:
        if self.driver:
            self.driver.add_cooldown(
                scope=self.scope,
                start=self.cooldown.created,
                end=self.cooldown.expires,
            )
            return self
        return None

    async def save(self, session: AsyncSession) -> None:
        if self.driver:
            await DriverRepository(session).save_cooldowns(self.driver)


class AdminDriverRemoveEffectCommand(AdminDriverCommandBase):
    scope: str | None

    def __init__(
        self,
        *,
        driver_id: int,
        scope: str | None,
        **kwargs: dict[str, Any],
    ) -> None:
        self.driver_id = driver_id
        self.scope = scope
        super().__init__(**kwargs)

    async def load(self, session: AsyncSession) -> None:
        self.driver = await DriverRepository(session).load(self.driver_id)

    async def execute(self) -> Self | None:
        if self.driver:
            if self.scope is not None:
                self.driver.remove_cooldown(scope=self.scope)
            else:
                self.driver.cooldowns.clear()
            return self
        return None

    async def save(self, session: AsyncSession) -> None:
        if self.driver:
            await DriverRepository(session).save_cooldowns(self.driver)
