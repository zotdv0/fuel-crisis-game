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


class PlayerCommandsTestCase(AsyncEngineTestCase):
    driver: Driver
    other_driver: Driver
    city: City

    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()
        self.city = City(
            name="Test City",
            win_price=10,
            init_fuel=5,
            init_capacity=10,
            station_capacity=10,
            canister_capacity=10,
            canister_price=5,
            steal_capacity=10,
            protection_force=0.0,
            init_cooldown_durations={},
        )
        cmd = await CommandBase.create(
            "admin_city_create",
            city=self.city,
            engine=self._engine,
        ).run()
        self.city.id = cmd.city.id
        self.driver = Driver(
            name="Test Driver",
            fuel=5,
            capacity=10,
            luck=1.0,
        )
        cmd = await CommandBase.create(
            "admin_driver_create",
            driver=self.driver,
            engine=self._engine,
        ).run()
        self.driver.id = cmd.driver.id
        self.other_driver = Driver(
            name="Other Driver",
            fuel=5,
            capacity=10,
            luck=0.0,
        )
        cmd = await CommandBase.create(
            "admin_driver_create",
            driver=self.other_driver,
            engine=self._engine,
        ).run()
        self.other_driver.id = cmd.driver.id

    async def asyncTearDown(self) -> None:
        async with AsyncSession(self._engine) as session:
            await truncate_tables(session, EffectModel, DriverModel, CityModel)
        await super().asyncTearDown()

    async def test_enter_city(self) -> None:
        self.assertIn("enter_city", CommandBase._registry)

        cmd = await CommandBase.create(
            "enter_city",
            driver_id=self.driver.id,
            city_id=self.city.id,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd.success, "Entered city")
        assert hasattr(cmd, "driver") and isinstance(cmd.driver, Driver)
        self.assertIsNotNone(cmd.driver.city)

    async def test_leave_city(self) -> None:
        self.assertIn("leave_city", CommandBase._registry)
        cmd = await CommandBase.create(
            "leave_city",
            driver_id=self.driver.id,
            engine=self._engine,
        ).run()
        self.assertFalse(cmd.success, "Not in city")

        await self.test_enter_city()
        await cmd.reset().run()
        self.assertFalse(cmd.success, "Not enough fuel")

        cmd1 = await CommandBase.create(
            "admin_driver_update",
            driver_id=self.driver.id,
            update={"fuel": self.city.win_price},
            engine=self._engine,
        ).run()
        assert cmd1.success
        await cmd.reset().run()
        self.assertTrue(cmd.success, "Leaved city")
        self.assertIsNone(cmd.driver.city)

    async def test_expand_tank(self) -> None:
        self.assertIn("expand_tank", CommandBase._registry)
        await self.test_enter_city()

        cmd = await CommandBase.create(
            "expand_tank",
            driver_id=self.driver.id,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd.success, "Capacity increased")

        cmd1 = await CommandBase.create(
            "admin_driver_remove_effect",
            driver_id=self.driver.id,
            scope="expand_tank",
            engine=self._engine,
        ).run()
        assert cmd1.success
        await cmd.reset().run()
        self.assertFalse(cmd.success, "Not enough fuel")

    async def test_fill_up_car(self) -> None:
        self.assertIn("fill_up_car", CommandBase._registry)
        await self.test_enter_city()

        cmd = await CommandBase.create(
            "fill_up_car",
            driver_id=self.driver.id,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd.success, "Car filled up")

    async def test_steal_fuel(self) -> None:
        self.assertIn("steal_fuel", CommandBase._registry)
        await self.test_enter_city()
        cmd0 = await CommandBase.create(
            "enter_city",
            driver_id=self.other_driver.id,
            city_id=self.city.id,
            engine=self._engine,
        ).run()
        assert cmd0.success

        cmd = await CommandBase.create(
            "steal_fuel",
            driver_id=self.driver.id,
            other_driver_id=self.other_driver.id,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd.success, "Fuel stealed")
        self.assertGreater(cmd.driver.fuel, 5)
        self.assertLess(cmd.other_driver.fuel, 5)

        cmd1 = await CommandBase.create(
            "steal_fuel",
            driver_id=self.other_driver.id,
            other_driver_id=self.driver.id,
            engine=self._engine,
        ).run()
        self.assertFalse(cmd1.success, "Fuel not stealed")

    async def test_gift_fuel(self) -> None:
        self.assertIn("gift_fuel", CommandBase._registry)
        await self.test_enter_city()
        cmd0 = await CommandBase.create(
            "enter_city",
            driver_id=self.other_driver.id,
            city_id=self.city.id,
            engine=self._engine,
        ).run()
        assert cmd0.success

        cmd = await CommandBase.create(
            "gift_fuel",
            driver_id=self.driver.id,
            other_driver_id=self.other_driver.id,
            fuel=5,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd.success, "Fuel gifted")
        self.assertEqual(cmd.driver.fuel, 0)
        self.assertEqual(cmd.other_driver.fuel, 10)

        cmd1 = await CommandBase.create(
            "gift_fuel",
            driver_id=self.other_driver.id,
            other_driver_id=self.driver.id,
            fuel=6,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd1.success, "Fuel gifted back")
        self.assertEqual(cmd1.driver.fuel, 4)
        self.assertEqual(cmd1.other_driver.fuel, 6)

    async def test_duel(self) -> None:
        self.assertIn("duel", CommandBase._registry)
        await self.test_enter_city()
        cmd0 = await CommandBase.create(
            "enter_city",
            driver_id=self.other_driver.id,
            city_id=self.city.id,
            engine=self._engine,
        ).run()
        assert cmd0.success

        cmd = await CommandBase.create(
            "duel",
            driver_id=self.driver.id,
            other_driver_id=self.other_driver.id,
            fuel=3,
            engine=self._engine,
        ).run()
        self.assertTrue(cmd.success, "Duel won")
        self.assertEqual(cmd.driver.fuel, 8)
        self.assertEqual(cmd.other_driver.fuel, 2)

        cmd1 = await CommandBase.create(
            "duel",
            driver_id=self.other_driver.id,
            other_driver_id=self.driver.id,
            fuel=2,
            engine=self._engine,
        ).run()
        self.assertFalse(cmd1.success, "Duel lost")
        self.assertEqual(cmd1.driver.fuel, 0)
        self.assertEqual(cmd1.other_driver.fuel, 10)


if __name__ == "__main__":
    unittest.main()
