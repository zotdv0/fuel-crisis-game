import unittest

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from src.storage import configure_engine, get_db_target

_target = get_db_target("test", admin=False, async_=True)


class AsyncDBTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._engine = create_async_engine(_target, echo=True)
        configure_engine(self._engine)
        self._connection = await self._engine.connect()
        self._trans = await self._connection.begin()
        self.session = AsyncSession(
            bind=self._connection,
            join_transaction_mode="create_savepoint",
        )

    async def asyncTearDown(self) -> None:
        await self.session.close()
        await self._trans.rollback()
        await self._connection.close()
        await self._engine.dispose()

    async def test_0_db_query(self) -> None:
        result = await self.session.scalar(text("SELECT 42"))
        self.assertEqual(result, 42, "Connection established")
