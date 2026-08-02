from collections.abc import Iterable
from dataclasses import asdict, fields
from datetime import datetime
from typing import Any, ClassVar, Literal, Protocol, cast

from sqlalchemy import delete, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import joinedload
from sqlmodel import SQLModel, and_, or_, select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.city import City
from core.driver import Driver
from storage.models import CityModel, DriverModel, EffectModel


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

    async def load_cooldowns(
        self,
        driver: Driver,
        now: datetime | Literal["now"] | None = None,
    ) -> Driver:
        stmt = select(EffectModel).where(EffectModel.driver_id == driver.id)
        if now == "now":
            now = func.now()
        if now is not None:
            stmt = stmt.where(
                EffectModel.start_time <= now,
                (EffectModel.end_time.is_(None)) | (EffectModel.end_time > now),
            )
        result = await self._session.scalars(stmt)
        for effect in result:
            assert isinstance(effect, EffectModel)
            driver.add_cooldown(
                scope=effect.name, start=effect.start_time, end=effect.end_time
            )
        return driver

    async def save_cooldowns(self, driver: Driver) -> int:
        assert driver.id is not None
        effects = []
        for scope, cd in driver.cooldowns.items():
            if cd.is_active():
                effect = EffectModel(
                    name=scope,
                    driver_id=driver.id,
                    start_time=cd.created,
                    end_time=cd.expires,
                )
                effects.append(effect.model_dump(exclude={"id"}))
        if effects:
            stmt = insert(EffectModel).values(effects)
            stmt = stmt.on_conflict_do_update(
                constraint="uq_effect_user_id_name",
                set_={
                    "start_time": stmt.excluded.start_time,
                    "end_time": stmt.excluded.end_time,
                },
            )
            result = await self._session.execute(stmt)
            upserted = result.rowcount
        else:
            upserted = 0
        stmt = delete(EffectModel).where(
            EffectModel.driver_id == driver.id,
            or_(
                EffectModel.name.not_in([e["name"] for e in effects]),
                and_(
                    EffectModel.end_time.is_not(None),
                    EffectModel.end_time <= func.now(),
                ),
            ),
        )
        result = await self._session.execute(stmt)
        deleted = result.rowcount
        return upserted + deleted

    async def save(self, data: Driver) -> int:
        driver_id = await super().save(data=data)
        if driver_id and data.cooldowns:
            await self.save_cooldowns(data)
        return driver_id

    async def load(
        self,
        id_: int,
        update: dict[str, Any] | None = None,
        delete: Iterable[str] | None = None,
        now: datetime | Literal["now"] | None = None,
    ) -> Driver | None:
        model = await self._session.get(
            self.model_cls, id_, options=[joinedload(DriverModel.city)]
        )
        if isinstance(model, self.model_cls):
            data = self.from_model(model, update=update, delete=delete)
            await self.load_cooldowns(driver=data, now=now)
            return data
        return None

    def from_model(
        cls,
        model: DriverModel,
        update: dict[str, Any] | None = None,
        delete: Iterable[str] | None = None,
    ) -> Driver:
        update = update or {}
        delete = delete or {}
        if model.city and "city" not in update and "city" not in delete:
            city_data = CityRepository.from_model(model.city)
            update["city"] = city_data
        data = super().from_model(model=model, update=update, delete=delete)
        return data


async def drop_expired_cooldowns(
    session: AsyncSession, driver_id: int | None = None, commit: bool = False
) -> int:
    stmt = delete(EffectModel).where(
        EffectModel.end_time.is_not(None),
        EffectModel.end_time <= func.now(),
    )
    if driver_id is not None:
        stmt = stmt.where(EffectModel.driver_id == driver_id)
    result = await session.execute(stmt)
    if commit:
        await session.commit()
    return result.rowcount
