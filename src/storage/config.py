from typing import Any, Literal

from sqlalchemy import Engine, Table, event, text
from sqlalchemy.engine.interfaces import DBAPIConnection
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.pool import ConnectionPoolEntry
from sqlmodel import SQLModel

from .profiles import get_db_target


def on_connect_postgresql(
    dbapi_connection: DBAPIConnection,
    connection_record: ConnectionPoolEntry,
) -> None:
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("SET TIME ZONE 'UTC'")
    finally:
        cursor.close()


def configure_engine(engine: Engine | AsyncEngine) -> None:
    sync_engine = engine.sync_engine if isinstance(engine, AsyncEngine) else engine
    dialect = sync_engine.dialect.name

    if dialect == "postgresql":
        event.listen(sync_engine, "connect", on_connect_postgresql)


def app_create_engine(
    target_name: Literal["dev", "test", "prod"] = "dev",
    **kwargs: dict[str, Any],
) -> AsyncEngine:
    """Don't forget to call `await engine.dispose()` at end."""
    db_target = get_db_target(target_name, admin=False, async_=True)
    engine = create_async_engine(db_target, **kwargs)
    configure_engine(engine)
    return engine


async def truncate_tables(session: AsyncSession, *models: type[SQLModel]) -> None:
    if not models:
        return

    dialect = session.get_bind().dialect.name
    tables: list[Table] = [m.__table__ for m in models]
    names = ", ".join(
        f'"{t.schema}"."{t.name}"' if t.schema else f'"{t.name}"' for t in tables
    )

    if dialect == "postgresql":
        stmt = text(f"TRUNCATE TABLE {names} RESTART IDENTITY CASCADE")
    else:
        stmt = text(f"TRUNCATE TABLE {names}")

    try:
        await session.execute(stmt)
    except DBAPIError:
        await session.rollback()
        for table in tables:
            await session.execute(table.delete())

    await session.commit()
