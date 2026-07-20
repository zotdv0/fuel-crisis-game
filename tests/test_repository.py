from abc import ABC, abstractmethod
from dataclasses import asdict

from app.city import City
from storage.repository import CityRepository, DataclassInstance, Repository
from tests.async_db import AsyncDBTestCase


class RepositoryTestBase(ABC, AsyncDBTestCase):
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
