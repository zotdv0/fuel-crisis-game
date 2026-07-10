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

from sqlalchemy import JSON, Column, literal, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel

sd0 = {"server_default": literal(0)}
sds = {"server_default": text("''")}
sdj = {"server_default": text("'{}'")}

JSON_T = JSON().with_variant(JSONB(), "postgresql")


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
