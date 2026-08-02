import unittest
from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import timedelta

from sqlalchemy import func

from core.city import City
from core.driver import Driver
from storage.repository import (
    CityRepository,
    DataclassInstance,
    DriverRepository,
    Repository,
)
from tests.async_db import AsyncSessionTestCase


class RepositoryTestBase(ABC, AsyncSessionTestCase):
    @abstractmethod
    def get_repo(self) -> Repository:
        pass

    @abstractmethod
    def get_object(self) -> DataclassInstance:
        pass

    async def test_load_save(self) -> None:
        repo = self.get_repo()
        obj = self.get_object()
        obj_id = await repo.save(obj)
        self.assertGreater(obj_id, 0, "ID assigned")
        obj2 = await repo.load(obj_id)
        self.assertIsNotNone(obj2)
        assert obj2 is not None
        self.assertDictEqual(asdict(obj), asdict(obj2), "Loaded correctly")

    async def test_not_found(self) -> None:
        repo = self.get_repo()
        empty = await repo.load(999999)
        self.assertIsNone(empty, "Value not exist")

    async def test_delete_empty(self) -> None:
        repo = self.get_repo()
        deleted = await repo.delete(999999)
        self.assertFalse(deleted, "Deleting non-existing id")

    async def test_delete(self) -> None:
        repo = self.get_repo()
        obj = self.get_object()
        obj_id = await repo.save(obj)
        self.assertGreater(obj_id, 0, "Saved correctly")
        deleted = await repo.delete(obj_id)
        self.assertTrue(deleted, "Deleting id after creation")
        empty = await repo.load(obj_id)
        self.assertIsNone(empty, "Loading deleted object")


class TestCityRepository(RepositoryTestBase):
    def setUp(self) -> None:
        self.city = City(
            id=0,
            name="Test city",
            win_price=1,
            init_fuel=2,
            init_capacity=3,
            station_capacity=4,
            canister_capacity=5,
            canister_price=6,
            steal_capacity=7,
            protection_force=0.125,
            init_cooldown_durations={
                "test1": 100,
                "test2": 200,
            },
        )

    def get_repo(self) -> CityRepository:
        return CityRepository(self.session)

    def get_object(self) -> City:
        return self.city

    async def test_update(self) -> None:
        repo = self.get_repo()
        city = self.get_object()
        city_id = await repo.save(city)
        self.assertGreater(city_id, 0, "Saved correctly")
        city.name = "Updated name"
        city.win_price = 10
        city.protection_force = 0.5
        city.init_cooldown_durations["test2"] = 500
        del city.init_cooldown_durations["test1"]
        city.init_cooldown_durations["test3"] = 800
        city_id2 = await repo.save(city)
        self.assertEqual(city_id, city_id2, "Updated successfully")
        city2 = await repo.load(city_id2)
        assert city2 is not None
        self.assertDictEqual(asdict(city), asdict(city2), "Updated correctly")


class TestDriverRepository(RepositoryTestBase):
    def setUp(self) -> None:
        self.driver = Driver(
            id=0,
            name="Test Driver",
            fuel=1,
            capacity=2,
            luck=0.5,
        )
        self.city = City(
            id=0,
            name="Test City",
        )

    def get_repo(self) -> DriverRepository:
        return DriverRepository(self.session)

    def get_object(self) -> Driver:
        return self.driver

    async def test_update(self) -> None:
        repo = self.get_repo()
        driver = self.get_object()
        driver_id = await repo.save(driver)
        self.assertGreater(driver_id, 0, "Saved correctly")
        driver.name = "Updated name"
        driver.fuel = 2
        driver.capacity = 5
        driver.luck = 0.75
        driver_id2 = await repo.save(driver)
        self.assertEqual(driver_id, driver_id2, "Updated successfully")
        driver2 = await repo.load(driver_id2)
        assert driver2 is not None
        self.assertDictEqual(asdict(driver), asdict(driver2), "Updated correctly")

    async def test_with_city(self) -> None:
        city_repo = CityRepository(self.session)
        city_id = await city_repo.save(self.city)
        city2 = City(id=0, name="Another test city")
        city2_id = await city_repo.save(city2)
        repo = self.get_repo()
        driver = self.get_object()

        with self.subTest("Save/load"):
            driver.city = self.city
            driver_id = await repo.save(driver)
            driver2 = await repo.load(driver_id, update={"city": driver.city})
            assert driver2 is not None
            self.assertIsNotNone(driver2.city, "City saved and loaded successfully")

        with self.subTest("Update"):
            driver.city = city2
            driver_id = await repo.save(driver)
            driver2 = await repo.load(driver_id, update={"city": driver.city})
            assert driver2 is not None
            assert driver2.city is not None
            self.assertEqual(driver2.city.id, city2_id, "City updated successfully")

        with self.subTest("Delete"):
            driver.city = None
            driver_id = await repo.save(driver)
            driver2 = await repo.load(driver_id, update={"city": driver.city})
            assert driver2 is not None
            self.assertIsNone(driver2.city, "City removed successfully")

    async def test_without_city(self) -> None:
        city_repo = CityRepository(self.session)
        city_id = await city_repo.save(self.city)
        repo = self.get_repo()
        driver = self.get_object()
        driver.city = self.city
        driver_id = await repo.save(driver)
        driver2 = await repo.load(driver_id)
        assert driver2 is not None
        assert driver2.city is not None
        self.assertEqual(driver2.city.id, city_id, "City loaded correctly")


class TestEffects(AsyncSessionTestCase):
    async def asyncSetUp(self) -> None:
        await super().asyncSetUp()
        self.city_repo = CityRepository(self.session)
        self.driver_repo = DriverRepository(self.session)
        self.city = City(name="Test City")
        self.driver = Driver(name="Test Driver", city=self.city)
        await self.city_repo.save(self.city)
        await self.driver_repo.save(self.driver)

    async def asyncTearDown(self) -> None:
        if self.driver.id:
            await self.driver_repo.delete(self.driver.id)
        if self.city.id:
            await self.city_repo.delete(self.city.id)
        await super().asyncTearDown()

    async def test_save_load(self) -> None:
        self.driver.add_cooldown("test_1m", seconds=60)
        self.driver.add_cooldown("test_infinite")
        await self.driver_repo.save_cooldowns(self.driver)
        driver2 = await self.driver_repo.load_cooldowns(
            Driver(id=self.driver.id, city=self.city)
        )
        self.assertDictEqual(
            self.driver.cooldowns, driver2.cooldowns, "Loaded successfully"
        )

    async def test_empty_save_load(self) -> None:
        await self.driver_repo.save_cooldowns(self.driver)
        driver2 = await self.driver_repo.load_cooldowns(
            Driver(id=self.driver.id, city=self.city)
        )
        self.assertDictEqual(driver2.cooldowns, {}, "Loaded successfully")

    async def test_expires(self) -> None:
        self.driver.add_cooldown("test_1m", seconds=60)
        self.driver.add_cooldown("test_1d", seconds=86400)
        self.driver.add_cooldown("test_infinite")
        await self.driver_repo.save_cooldowns(self.driver)
        driver2 = await self.driver_repo.load(
            id_=self.driver.id,
            now=(func.now() + timedelta(minutes=2)),
        )
        assert driver2 is not None
        self.assertFalse(driver2.has_active_cooldown("test_1m"), "Cooldown expired")
        self.assertTrue(
            driver2.has_active_cooldown("test_1d"), "Cooldown is still active"
        )
        self.assertTrue(
            driver2.has_active_cooldown("test_infinite"), "Infinite cooldown"
        )

    async def test_manual_remove(self) -> None:
        self.driver.add_cooldown("test_1m", seconds=60)
        self.driver.add_cooldown("test_1d", seconds=86400)
        self.driver.add_cooldown("test_infinite")
        await self.driver_repo.save_cooldowns(self.driver)
        self.driver.remove_cooldown("test_1m")
        self.driver.remove_cooldown("test_infinite")
        await self.driver_repo.save_cooldowns(self.driver)
        driver2 = await self.driver_repo.load(id_=self.driver.id)
        self.assertFalse(driver2.has_active_cooldown("test_1m"), "Cooldown removed")
        self.assertTrue(
            driver2.has_active_cooldown("test_1d"), "Cooldown is still active"
        )
        self.assertFalse(
            driver2.has_active_cooldown("test_infinite"), "Infinite cooldown removed"
        )


if __name__ == "__main__":
    unittest.main()
