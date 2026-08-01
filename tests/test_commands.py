import unittest
from dataclasses import asdict

from async_db import AsyncEngineTestCase
from sqlalchemy.ext.asyncio import AsyncSession

from app import CommandBase
from core.city import City
from core.cooldown import CoolDown
from core.driver import Driver
from storage.config import truncate_tables
from storage.models import CityModel, DriverModel, EffectModel


class AdminCommandsTestCase(AsyncEngineTestCase):
    async def asyncTearDown(self) -> None:
        async with AsyncSession(self._engine) as session:
            await truncate_tables(session, EffectModel, DriverModel, CityModel)
        await super().asyncTearDown()

    async def test_city(self) -> None:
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

    async def test_driver(self) -> None:
        with self.subTest("Commands"):
            self.assertIn("admin_driver_create", CommandBase._registry)
            self.assertIn("admin_driver_read", CommandBase._registry)
            self.assertIn("admin_driver_update", CommandBase._registry)
            self.assertIn("admin_driver_delete", CommandBase._registry)

        driver = Driver(
            name="Test driver",
            fuel=1,
            capacity=2,
            luck=0.25,
        )
        driver_id = 0

        with self.subTest("Create"):
            cmd1 = await CommandBase.create(
                "admin_driver_create",
                driver=driver,
                engine=self._engine,
            ).run()
            driver_id1: int | None = getattr(cmd1, "driver_id", 0)
            assert driver_id1 is not None
            self.assertGreater(driver_id1, 0, "Driver saved")
            driver_id = driver_id1

        with self.subTest("Read"):
            cmd2 = await CommandBase.create(
                "admin_driver_read",
                driver_id=driver_id,
                engine=self._engine,
            ).run()
            driver_id2: int | None = getattr(cmd2, "driver_id", None)
            driver2: Driver | None = getattr(cmd2, "driver", None)
            assert driver_id2 is not None
            assert driver2 is not None
            self.assertDictEqual(asdict(driver), asdict(driver2), "Driver loaded")

        with self.subTest("Update"):
            update = {
                "name": "Updated driver",
                "fuel": 10,
                "capacity": 20,
                "luck": 0.75,
            }
            cmd3 = await CommandBase.create(
                "admin_driver_update",
                driver_id=driver_id,
                update=update,
                engine=self._engine,
            ).run()
            driver_id3: int | None = getattr(cmd3, "driver_id", None)
            driver3: Driver | None = getattr(cmd3, "driver", None)
            assert driver_id3 is not None
            assert driver3 is not None
            self.assertDictEqual(
                asdict(driver3),
                asdict(Driver(id=driver_id3, **update)),
                "Driver updated",
            )

        with self.subTest("Delete"):
            cmd4 = await CommandBase.create(
                "admin_driver_delete",
                driver_id=driver_id,
                engine=self._engine,
            ).run()
            driver4: Driver | None = getattr(cmd4, "driver", None)
            self.assertIsNone(driver4, "Driver deleted")

        with self.subTest("Not exist"):
            cmd5 = await CommandBase.create(
                "admin_driver_read",
                driver_id=driver_id,
                engine=self._engine,
            ).run()
            driver5: Driver | None = getattr(cmd5, "driver", None)
            self.assertIsNone(driver5, "Driver not exist")

    async def test_driver_effects(self) -> None:
        with self.subTest("Commands"):
            self.assertIn("admin_driver_add_effect", CommandBase._registry)
            self.assertIn("admin_driver_remove_effect", CommandBase._registry)

        driver = Driver(name="Test Driver")
        cmd = await CommandBase.create(
            "admin_driver_create",
            driver=driver,
            engine=self._engine,
        ).run()
        driver_id = getattr(cmd, "driver_id", None)
        assert isinstance(driver_id, int) and driver_id > 0

        with self.subTest("Add effect"):
            cmd1 = await CommandBase.create(
                "admin_driver_add_effect",
                driver_id=driver_id,
                scope="test1",
                cooldown=CoolDown(duration=3600),
                engine=self._engine,
            ).run()
            driver1 = getattr(cmd1, "driver", None)
            assert isinstance(driver1, Driver)
            self.assertTrue(driver1.has_active_cooldown("test1"), "Cooldown added")

        with self.subTest("Add infinite effect"):
            cmd2 = await CommandBase.create(
                "admin_driver_add_effect",
                driver_id=driver_id,
                scope="test2",
                cooldown=CoolDown(duration=None),
                engine=self._engine,
            ).run()
            driver2 = getattr(cmd2, "driver", None)
            assert isinstance(driver2, Driver)
            self.assertTrue(driver2.has_active_cooldown("test1"), "Cooldown stays")
            self.assertTrue(
                driver2.has_active_cooldown("test2"), "Infinite cooldown added"
            )

        with self.subTest("Extend effect"):
            cmd3 = await CommandBase.create(
                "admin_driver_add_effect",
                driver_id=driver_id,
                scope="test1",
                cooldown=CoolDown(duration=7200),
                engine=self._engine,
            ).run()
            driver3 = getattr(cmd3, "driver", None)
            assert isinstance(driver3, Driver)
            self.assertTrue(driver3.has_active_cooldown("test1"), "Cooldown extended")

        with self.subTest("Remove effect"):
            cmd4 = await CommandBase.create(
                "admin_driver_remove_effect",
                driver_id=driver_id,
                scope="test2",
                engine=self._engine,
            ).run()
            driver4 = getattr(cmd4, "driver", None)
            assert isinstance(driver4, Driver)
            self.assertTrue(driver4.has_active_cooldown("test1"), "Cooldown stays")
            self.assertFalse(
                driver4.has_active_cooldown("test2"), "Infinite cooldown removed"
            )

        with self.subTest("Restore effect"):
            cmd5 = await CommandBase.create(
                "admin_driver_add_effect",
                driver_id=driver_id,
                scope="test2",
                cooldown=CoolDown(duration=3600),
                engine=self._engine,
            ).run()
            driver5 = getattr(cmd5, "driver", None)
            assert isinstance(driver5, Driver)
            self.assertTrue(driver5.has_active_cooldown("test1"), "Cooldown stays")
            self.assertTrue(driver5.has_active_cooldown("test2"), "Cooldown restored")
            self.assertIsNotNone(driver5.cooldowns["test2"].expires, "Cooldown expires")

        with self.subTest("Remove all effects"):
            cmd6 = await CommandBase.create(
                "admin_driver_remove_effect",
                driver_id=driver_id,
                scope=None,
                engine=self._engine,
            ).run()
            driver6 = getattr(cmd6, "driver", None)
            assert isinstance(driver6, Driver)
            self.assertFalse(driver6.has_active_cooldown("test1"), "First removed")
            self.assertFalse(driver6.has_active_cooldown("test2"), "Second removed")


if __name__ == "__main__":
    unittest.main()
