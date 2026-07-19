from dataclasses import asdict

from app.city import City
from storage.repository import CityRepository
from tests.async_db import AsyncDBTestCase


class TestCityRepository(AsyncDBTestCase):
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

    async def test_load_save(self) -> None:
        repo = CityRepository(self.session)
        city_id = await repo.save(self.city)
        self.assertGreater(city_id, 0, "ID assigned")
        city2 = await repo.load(city_id)
        self.assertIsNotNone(city2)
        assert city2 is not None
        self.assertDictEqual(asdict(self.city), asdict(city2), "Loaded correctly")

    async def test_not_found(self) -> None:
        repo = CityRepository(self.session)
        empty = await repo.load(999999)
        self.assertIsNone(empty, "Value not exist")

    async def test_delete_empty(self) -> None:
        repo = CityRepository(self.session)
        deleted = await repo.delete(999999)
        self.assertFalse(deleted, "Deleting non-existing id")

    async def test_delete(self) -> None:
        repo = CityRepository(self.session)
        city_id = await repo.save(self.city)
        self.assertGreater(city_id, 0, "Saved correctly")
        deleted = await repo.delete(city_id)
        self.assertTrue(deleted, "Deleting id after creation")
        empty = await repo.load(city_id)
        self.assertIsNone(empty, "Loading deleted object")

    async def test_update(self) -> None:
        repo = CityRepository(self.session)
        city_id = await repo.save(self.city)
        self.assertGreater(city_id, 0, "Saved correctly")
        self.city.name = "Updated name"
        self.city.win_price = 10
        self.city.protection_force = 0.5
        self.city.init_cooldown_durations["test2"] = 500
        del self.city.init_cooldown_durations["test1"]
        self.city.init_cooldown_durations["test3"] = 800
        city_id2 = await repo.save(self.city)
        self.assertEqual(city_id, city_id2, "Updated successfully")
        city2 = await repo.load(city_id2)
        assert city2 is not None
        self.assertDictEqual(asdict(self.city), asdict(city2), "Updated correctly")
