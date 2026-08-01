from abc import ABC, abstractmethod
from inspect import isabstract
from typing import Any, ClassVar, Self

from sqlalchemy.ext.asyncio import AsyncEngine
from sqlmodel.ext.asyncio.session import AsyncSession

from core.actions import (
    Action,
)
from utils import to_snake_case


class CommandBase(ABC):
    _engine: AsyncEngine
    _registry: ClassVar[dict[str, type[Self]]] = {}

    def __init__(self, engine: AsyncEngine, **kwargs: dict[str, Any]) -> None:
        self._engine = engine

    @abstractmethod
    async def load(self, session: AsyncSession) -> None:
        pass

    @abstractmethod
    async def save(self, session: AsyncSession) -> None:
        pass

    @abstractmethod
    def action(self) -> Action | None:
        pass

    async def run(self, **kwargs: dict[str, Any]) -> Self:
        async with AsyncSession(self._engine) as session, session.begin():
            await self.load(session)
            action = self.action()
            if isinstance(action, Action):
                action.execute()
            await self.save(session)
            return self

    def __init_subclass__(cls, *, name: str = "", **kwargs: dict[str, Any]) -> None:
        super().__init_subclass__(**kwargs)
        if isabstract(cls):
            return
        name = name or to_snake_case(cls.__name__.replace("Command", ""))
        if name in cls._registry:
            raise TypeError(f"{name} is already registered in Command class!")
        cls._registry[name] = cls

    @classmethod
    def create(cls, _name: str, /, **kwargs: dict[str, Any]) -> CommandBase:
        target = cls._registry.get(_name, None)
        if not target:
            raise ValueError(f"Unknown {cls.__name__} type: {_name!r}")
        return target(**kwargs)
