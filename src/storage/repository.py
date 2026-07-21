from collections.abc import Iterable
from dataclasses import asdict, fields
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
    def prepare_model_dict(
        cls, data_dict: dict[str, Any], **kwargs: dict[str, Any]
    ) -> dict[str, Any]:
        d = {k: v for k, v in data_dict.items() if v is not None}
        if d.get("id", None) == 0:
            del d["id"]
        return d

    @classmethod
    def to_model(cls, data: DataT) -> ModelT:
        d = asdict(data)
        d = cls.prepare_model_dict(d)
        model = cast(type[ModelT], cls.model_cls).model_validate(d)
        return model

    @classmethod
    def prepare_data_dict(
        cls,
        model_dict: dict[str, Any],
        update: dict[str, Any] | None = None,
        delete: Iterable[str] | None = None,
    ) -> dict[str, Any]:
        delete = set(delete or {})
        valid_keys = {f.name for f in fields(cls.data_cls) if f.name not in delete}  # type: ignore
        delete = {k for k in model_dict if k not in valid_keys}
        for key in delete:
            del model_dict[key]
        if update:
            model_dict.update(update)
        return model_dict

    @classmethod
    def from_model(
        cls,
        model: ModelT,
        update: dict[str, Any] | None = None,
        delete: Iterable[str] | None = None,
    ) -> DataT:
        d = model.model_dump(exclude_none=True)
        d = cls.prepare_data_dict(d, update=update, delete=delete)
        data = cast(DataT, cls.data_cls(**d))
        return data

    async def load(
        self,
        id_: int,
        update: dict[str, Any] | None = None,
        delete: Iterable[str] | None = None,
    ) -> DataT | None:
        model = await self._session.get(self.model_cls, id_)
        if isinstance(model, self.model_cls):
            return self.from_model(model, update=update, delete=delete)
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
            await self._session.flush()
            return True
        return False


class CityRepository(Repository[City, CityModel]):
    data_cls = City
    model_cls = CityModel


class DriverRepository(Repository[Driver, DriverModel]):
    data_cls = Driver
    model_cls = DriverModel

    @classmethod
    def prepare_model_dict(
        cls,
        data_dict: dict[str, Any],
        **kwargs: dict[str, Any],
    ) -> dict[str, Any]:
        city_dict = data_dict.pop("city", None)
        if isinstance(city_dict, dict):
            data_dict["city_id"] = city_dict["id"]
        return super().prepare_model_dict(data_dict)

    @classmethod
    def prepare_data_dict(
        cls,
        model_dict: dict[str, Any],
        update: dict[str, Any] | None = None,
        delete: Iterable[str] | None = None,
    ) -> dict[str, Any]:
        delete = set(delete or {}).union({"city_id"})
        return super().prepare_data_dict(model_dict, update=update, delete=delete)
