import unittest
from dataclasses import asdict

from async_db import AsyncEngineTestCase
from sqlalchemy.ext.asyncio import AsyncSession

from app import CommandBase
from core.city import City
from storage.config import truncate_tables
from storage.models import CityModel, DriverModel, EffectModel


class CommandsTestCase(AsyncEngineTestCase):
    async def asyncTearDown(self) -> None:
        async with AsyncSession(self._engine) as session:
            await truncate_tables(session, EffectModel, DriverModel, CityModel)
        await super().asyncTearDown()

    async def test_admin_city(self) -> None:
        with self.subTest("Commands"):
            self.assertIn("admin_city_create", CommandBase._registry)
            self.assertIn("admin_city_read", CommandBase._registry)
            self.assertIn("admin_city_update", CommandBase._registry)
            self.assertIn("admin_city_delete", CommandBase._registry)

        city = City(
            name="Test city",
            win_price=1,
            init_fuel=2,
            init_capacity=3,
            station_capacity=4,
            canister_capacity=5,
            canister_price=6,
            steal_capacity=7,
            protection_force=0.25,
            init_cooldown_durations={
                "test1": 10,
                "test2": 20,
            },
        )
        city_id = 0
        with self.subTest("Create"):
            cmd1 = await CommandBase.create(
                "admin_city_create",
                city=city,
                engine=self._engine,
            ).run()
            city_id1: int | None = getattr(cmd1, "city_id", 0)
            assert city_id1 is not None
            self.assertGreater(city_id1, 0, "City saved")
            city_id = city_id1

        with self.subTest("Read"):
            cmd2 = await CommandBase.create(
                "admin_city_read",
                city_id=city_id,
                engine=self._engine,
            ).run()
            city_id2: int | None = getattr(cmd2, "city_id", None)
            city2: City | None = getattr(cmd2, "city", None)
            assert city_id2 is not None
            assert city2 is not None
            self.assertDictEqual(asdict(city), asdict(city2), "City loaded")

        with self.subTest("Update"):
            update = {
                "name": "Updated city",
                "win_price": 10,
                "init_fuel": 20,
                "init_capacity": 30,
                "station_capacity": 40,
                "canister_capacity": 50,
                "canister_price": 60,
                "steal_capacity": 70,
                "protection_force": 0.75,
                "init_cooldown_durations": {
                    "test1": 100,
                    "test3": 300,
                },
            }
            cmd3 = await CommandBase.create(
                "admin_city_update",
                city_id=city_id,
                update=update,
                engine=self._engine,
            ).run()
            city_id3: int | None = getattr(cmd3, "city_id", None)
            city3: City | None = getattr(cmd3, "city", None)
            assert city_id3 is not None
            assert city3 is not None
            self.assertDictEqual(
                asdict(city3), asdict(City(id=city_id3, **update)), "City updated"
            )

        with self.subTest("Delete"):
            cmd4 = await CommandBase.create(
                "admin_city_delete",
                city_id=city_id,
                engine=self._engine,
            ).run()
            city4: City | None = getattr(cmd4, "city", None)
            self.assertIsNone(city4, "City deleted")

        with self.subTest("Not exist"):
            cmd5 = await CommandBase.create(
                "admin_city_read",
                city_id=city_id,
                engine=self._engine,
            ).run()
            city5: City | None = getattr(cmd5, "city", None)
            self.assertIsNone(city5, "City not exist")


if __name__ == "__main__":
    unittest.main()
