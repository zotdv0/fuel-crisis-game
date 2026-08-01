import unittest

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from storage.config import app_create_engine


class AsyncEngineTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._engine = app_create_engine("test", echo=True)

    async def asyncTearDown(self) -> None:
        await self._engine.dispose()


class AsyncSessionTestCase(AsyncEngineTestCase):
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()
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
        await super().asyncTearDown()

    async def test_0_db_query(self) -> None:
        result = await self.session.scalar(text("SELECT 42"))
        self.assertEqual(result, 42, "Connection established")
