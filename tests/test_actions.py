import unittest

from app.actions import EnterCity, LeaveCity
from app.city import City
from app.driver import Driver


class ActionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.city = City(
            id=0,
            name="Test City",
            init_fuel=10,
            init_capacity=150,
            price_win=100,
        )
        self.driver = Driver(id=0, name="Test Driver")
        self.other_city = City(id=1, name="Other City")

    def test_driver_enters_city_ok(self) -> None:
        action = EnterCity(driver=self.driver, city=self.city)
        result = action.execute()
        self.assertTrue(result)
        self.assertIsInstance(self.driver.city, City, "City is set")
        self.assertEqual(self.driver.city, self.city, "City is correct")
        self.assertEqual(
            self.driver.fuel, self.city.init_fuel, "Init fuel level from city"
        )
        self.assertEqual(
            self.driver.capacity,
            self.city.init_capacity,
            "Init capacity level from city",
        )

    def test_driver_enters_city_fail(self) -> None:
        self.driver.city = self.other_city
        action = EnterCity(driver=self.driver, city=self.city)
        result = action.execute()
        self.assertFalse(result, "Driver from other city")
        self.driver.city = self.city
        result = action.execute()
        self.assertFalse(result, "Driver tries enter second time")

    def test_driver_leaves_city_ok(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        self.driver.fuel = 150
        action = LeaveCity(driver=self.driver)
        result = action.execute()
        self.assertTrue(result)
        self.assertIsNone(self.driver.city)
        self.assertEqual(self.driver.fuel, 50)

    def test_driver_leaves_city_fail(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        action = LeaveCity(driver=self.driver)
        result = action.execute()
        self.assertFalse(result, "Not enough fuel")
        self.driver.city = None
        result = action.execute()
        self.assertFalse(result, "Driver tries leave second time")


if __name__ == "__main__":
    unittest.main()
