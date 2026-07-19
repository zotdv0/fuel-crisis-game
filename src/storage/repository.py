from dataclasses import asdict
from typing import Any, ClassVar, Protocol, cast

from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.city import City
from app.driver import Driver
from storage.models import CityModel, DriverModel


class DataclassInstance(Protocol):
    __dataclass_fields__: ClassVar[dict[str, Any]]


class Repository[DataT: DataclassInstance, ModelT: SQLModel]:
    data_cls: ClassVar[type[Any]]
    model_cls: ClassVar[type[Any]]
    _session: AsyncSession

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @classmethod
    def to_model(cls, data: DataT) -> ModelT:
        d = {k: v for k, v in asdict(data).items() if v is not None}
        if d.get("id", None) == 0:
            del d["id"]
        model = cast(type[ModelT], cls.model_cls).model_validate(d)
        return model

    @classmethod
    def from_model(cls, model: ModelT) -> DataT:
        d = model.model_dump(exclude_none=True)
        data = cast(DataT, cls.data_cls(**d))
        return data

    async def load(self, id_: int) -> DataT | None:
        model = await self._session.get(self.model_cls, id_)
        if isinstance(model, self.model_cls):
            return self.from_model(model)
        return None

    async def save(self, data: DataT) -> int:
        model = self.to_model(data)
        model = await self._session.merge(model)
        await self._session.flush((model,))
        if hasattr(data, "id") and hasattr(model, "id"):
            data.id = model.id
            if isinstance(data.id, int):
                return data.id
        return 0

    async def delete(self, id_: int) -> bool:
        model = await self._session.get(self.model_cls, id_)
        if isinstance(model, self.model_cls):
            await self._session.delete(model)
            await self._session.flush((model,))
            return True
        return False


class CityRepository(Repository[City, CityModel]):
    data_cls = City
    model_cls = CityModel


class DriverRepository(Repository[Driver, DriverModel]):
    data_cls = Driver
    model_cls = DriverModel
