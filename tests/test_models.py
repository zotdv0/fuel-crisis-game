import unittest

from core.driver import Driver


class DriverTest(unittest.TestCase):
    def test_free_space(self) -> None:
        driver = Driver(id=0, name="Test Driver", capacity=10)
        self.assertEqual(driver.free_space, 10)
        driver.fuel = 2
        self.assertEqual(driver.free_space, 8)
        driver.fuel = 10
        self.assertEqual(driver.free_space, 0)

    def test_percentage(self) -> None:
        driver = Driver(id=0, name="Test Driver", capacity=0)
        self.assertEqual(driver.percentage, 0.0)
        driver.capacity = 10
        self.assertEqual(driver.percentage, 0.0)
        driver.fuel = 2
        self.assertEqual(driver.percentage, 0.2)
        driver.fuel = 10
        self.assertEqual(driver.percentage, 1.0)

    def test_capacity(self) -> None:
        driver = Driver(id=0, name="Test Driver")
        self.assertEqual(driver.capacity, 0, "Initial capacity")
        driver.inc_capacity(2)
        self.assertEqual(driver.capacity, 2, "First time capacity increased")
        driver.inc_capacity(4)
        self.assertEqual(driver.capacity, 6, "Second time capacity increased")
        driver.inc_capacity(0)
        self.assertEqual(driver.capacity, 6, "Capacity increased by zero")
        driver.dec_capacity(5)
        self.assertEqual(driver.capacity, 1, "Capacity decreased")
        driver.dec_capacity(0)
        self.assertEqual(driver.capacity, 1, "Capacity decreased by zero")
        driver.dec_capacity(3)
        self.assertEqual(driver.capacity, 0, "Capacity decreased over current")
        driver.dec_capacity(1)
        self.assertEqual(driver.capacity, 0, "Capacity decreased over zero")

    def test_fuel(self) -> None:
        driver = Driver(id=0, name="Test Driver", capacity=5)
        self.assertEqual(driver.fuel, 0, "Initial fuel level")
        driver.add_fuel(2)
        self.assertEqual(driver.fuel, 2, "Fuel added")
        driver.sub_fuel(0)
        self.assertEqual(driver.fuel, 2, "No fuel added")
        driver.add_fuel(5)
        self.assertEqual(driver.fuel, 5, "Fuel added over capacity")
        driver.sub_fuel(1)
        self.assertEqual(driver.fuel, 4, "Fuel subtracted")
        driver.sub_fuel(0)
        self.assertEqual(driver.fuel, 4, "No fuel subtracted")
        driver.sub_fuel(6)
        self.assertEqual(driver.fuel, 0, "Fuel subtracted over capacity")
        driver.fuel = 3
        driver.dec_capacity(2)
        self.assertEqual(
            driver.fuel, 3, "Decreasing capacity when it doesn't affects fuel level"
        )
        driver.dec_capacity(2)
        self.assertEqual(
            driver.fuel, 1, "Decreasing capacity when it reduces fuel level"
        )
        driver.inc_capacity(3)
        self.assertEqual(
            driver.fuel, 1, "Increasing capacity doesn't change fuel level"
        )

    def test_rand_value(self) -> None:
        driver = Driver(id=0, name="Test Driver")

        high = 20
        result = all(
            0.0 <= driver.rand_value(high=high) <= high * driver.luck
            for _ in range(1000)
        )
        self.assertTrue(result, "All random values are inside interval")

        driver.luck = 0.1
        result = any(
            driver.rand_value(high=high) > high * driver.luck for _ in range(1000)
        )
        self.assertFalse(result, "Low luck decreases interval")

        driver.luck = 20.0
        result = any(
            high < driver.rand_value(high=high) < high * driver.luck
            for _ in range(1000)
        )
        self.assertTrue(result, "High luck increases interval")


if __name__ == "__main__":
    unittest.main()
