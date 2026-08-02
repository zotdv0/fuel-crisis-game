from abc import ABC, abstractmethod
from inspect import isabstract
from typing import Any, ClassVar, Self

from sqlalchemy.ext.asyncio import AsyncEngine
from sqlmodel.ext.asyncio.session import AsyncSession

from utils import to_snake_case


class CommandBase(ABC):
    _engine: AsyncEngine
    _registry: ClassVar[dict[str, type[Self]]] = {}
    success: bool | None = None

    def __init__(self, engine: AsyncEngine, **kwargs: dict[str, Any]) -> None:
        self._engine = engine

    @abstractmethod
    async def load(self, session: AsyncSession) -> None:
        pass

    @abstractmethod
    async def save(self, session: AsyncSession) -> None:
        pass

    async def run(self, **kwargs: dict[str, Any]) -> Self:
        async with AsyncSession(self._engine) as session, session.begin():
            await self.load(session)
            result = await self.execute()
            self.success = bool(result)
            await self.save(session)
        return self

    def reset(self) -> Self:
        self.success = None
        return self

    async def execute(self) -> Self | None:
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
    def create(
        cls, _name: str, /, engine: AsyncEngine, **kwargs: dict[str, Any]
    ) -> CommandBase:
        target = cls._registry.get(_name, None)
        if not target:
            raise ValueError(f"Unknown {cls.__name__} type: {_name!r}")
        return target(engine=engine, **kwargs)
