# --- duplicate-import guard ---
import builtins
import traceback

_GUARD_ATTR = "__storage_models_singleton_guard__"

if hasattr(builtins, _GUARD_ATTR):
    prev = getattr(builtins, _GUARD_ATTR)
    raise RuntimeError(
        "storage.models imported a second time under a different module path!\n"
        f"Current import as: {__name__}\n\n"
        f"First import happened as: {prev['name']}\n"
        f"First import stack:\n{prev['stack']}\n\n"
        f"Second import stack (now):\n{''.join(traceback.format_stack())}"
    )

setattr(
    builtins,
    _GUARD_ATTR,
    {"name": __name__, "stack": "".join(traceback.format_stack())},
)
# --- end guard ---

from datetime import UTC, datetime
from typing import Self

from pydantic import model_validator
from sqlalchemy import (
    JSON,
    CheckConstraint,
    Column,
    DateTime,
    UniqueConstraint,
    func,
    literal,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, Relationship, SQLModel

sd0 = {"server_default": literal(0)}
sds = {"server_default": text("''")}
sdj = {"server_default": text("'{}'")}
sdd = {"server_default": func.now()}

JSON_T = JSON().with_variant(JSONB(), "postgresql")


def utcnow() -> datetime:
    return datetime.now(tz=UTC)


class CityModel(SQLModel, table=True):
    class Config:
        arbitrary_types_allowed = True

    __tablename__ = "cities"

    id: int | None = Field(None, primary_key=True)
    name: str = Field(max_length=256, sa_column_kwargs=sds)
    win_price: int = Field(0, ge=0, sa_column_kwargs=sd0)
    init_fuel: int = Field(0, ge=0, sa_column_kwargs=sd0)
    init_capacity: int = Field(0, ge=0, sa_column_kwargs=sd0)
    station_capacity: int = Field(0, ge=0, sa_column_kwargs=sd0)
    canister_capacity: int = Field(0, ge=0, sa_column_kwargs=sd0)
    canister_price: int = Field(0, ge=0, sa_column_kwargs=sd0)
    steal_capacity: int = Field(0, ge=0, sa_column_kwargs=sd0)
    protection_force: float = Field(0.0, ge=0.0, sa_column_kwargs=sd0)
    init_cooldown_durations: dict[str, int] = Field(
        default_factory=dict,
        sa_column=Column(JSON_T, nullable=False, **sdj),
    )

    drivers: list[DriverModel] = Relationship(
        back_populates="city", cascade_delete=True
    )


class DriverModel(SQLModel, table=True):
    class Config:
        arbitrary_types_allowed = True

    __tablename__ = "drivers"
    __table_args__ = (
        CheckConstraint(
            "fuel <= capacity",
            name="ck_fuel_le_capacity",
        ),
    )

    id: int | None = Field(None, primary_key=True)
    name: str = Field(max_length=256, sa_column_kwargs=sds)
    city_id: int | None = Field(None, foreign_key="cities.id", ondelete="CASCADE")
    fuel: int = Field(0, ge=0, sa_column_kwargs=sd0)
    capacity: int = Field(0, ge=0, sa_column_kwargs=sd0)
    luck: float = Field(1.0, ge=0.0, sa_column_kwargs=sd0)

    city: CityModel | None = Relationship(back_populates="drivers")
    effects: list[EffectModel] = Relationship(
        back_populates="driver", cascade_delete=True
    )

    @model_validator(mode="after")
    def validate_fuel_le_capacity(self) -> Self:
        if self.fuel > self.capacity:
            raise ValueError(
                f"Fuel ({self.fuel}) can't be greater than capacity ({self.capacity})!"
            )
        return self


class EffectModel(SQLModel, table=True):
    class Config:
        arbitrary_types_allowed = True

    __tablename__ = "effects"
    __table_args__ = (
        CheckConstraint(
            "end_time IS NULL OR start_time <= end_time",
            name="ck_effect_start_before_end",
        ),
        UniqueConstraint("driver_id", "name", name="uq_effect_user_id_name"),
    )

    id: int | None = Field(None, primary_key=True)
    name: str = Field(max_length=64, sa_column_kwargs=sds)
    driver_id: int = Field(foreign_key="drivers.id", ondelete="CASCADE")
    start_time: datetime = Field(
        default_factory=utcnow,
        sa_column=Column(DateTime(timezone=True), nullable=False, **sdd),
    )
    end_time: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )

    driver: DriverModel = Relationship(back_populates="effects")

    @model_validator(mode="after")
    def check_start_before_end(self) -> Self:
        if self.end_time is not None and self.start_time > self.end_time:
            raise ValueError("start_time must not be after end_time")
        return self
