import unittest
from collections.abc import Generator
from typing import Any

from freezegun import freeze_time

from core.actions import (
    Action,
    Duel,
    EnterCity,
    ExpandTank,
    FillUpCar,
    GiftFuel,
    LeaveCity,
    StealFuel,
)
from core.city import City
from core.driver import Driver


def repeat_action(action: Action, n: int = 100) -> Generator[bool, Any]:
    yield from (action.execute() for _ in range(n))


class ExactActionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.city = City(
            id=0,
            name="Test City",
            init_fuel=10,
            init_capacity=150,
            canister_capacity=10,
            canister_price=20,
            win_price=100,
            steal_capacity=20,
            protection_force=0.25,
        )
        self.driver = Driver(id=0, name="Test Driver")
        self.other_city = City(id=1, name="Other City")
        self.other_driver = Driver(id=1, name="Other Driver")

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

    def test_driver_expands_tank_ok(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        self.driver.fuel = 25
        action = ExpandTank(driver=self.driver)
        result = action.execute()
        self.assertTrue(result)
        self.assertEqual(self.driver.capacity, 160, "Fuel capacity increased")
        self.assertEqual(self.driver.fuel, 5, "Fuel level decreased")

    def test_driver_expands_tank_fail(self) -> None:
        action = ExpandTank(driver=self.driver)
        result = action.execute()
        self.assertFalse(result, "Driver is not in the city")
        EnterCity(driver=self.driver, city=self.city).execute()
        result = action.execute()
        self.assertFalse(result, "Not enough fuel to pay")
        self.assertEqual(self.driver.fuel, self.city.init_fuel, "Fuel not changed")
        self.assertEqual(
            self.driver.capacity, self.city.init_capacity, "Capacity not changed"
        )

    def test_driver_gifts_fuel_ok(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.city).execute()
        action = GiftFuel(driver=self.driver, other_driver=self.other_driver, fuel=4)
        result = action.execute()
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 6, "First driver gives fuel")
        self.assertEqual(self.other_driver.fuel, 14, "Second driver gets fuel")

        action = GiftFuel(driver=self.driver, other_driver=self.other_driver, fuel=8)
        result = action.execute()
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 0, "First driver gives all fuel")
        self.assertEqual(self.other_driver.fuel, 20, "Second driver gets rest fuel")

        self.driver.capacity = 4
        action = GiftFuel(driver=self.other_driver, other_driver=self.driver, fuel=13)
        result = action.execute()
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 4, "First driver gets full tank")
        self.assertEqual(
            self.other_driver.fuel, 16, "Second driver gives as much fuel as it fits"
        )

    def test_driver_gifts_fuel_fail(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.other_city).execute()
        action = GiftFuel(driver=self.driver, other_driver=self.other_driver, fuel=4)
        result = action.execute()
        self.assertFalse(result, "Different cities")

        self.other_driver.city = None
        EnterCity(driver=self.other_driver, city=self.city).execute()
        action = GiftFuel(driver=self.driver, other_driver=self.other_driver, fuel=0)
        result = action.execute()
        self.assertFalse(result, "Zero amount of fuel")

        self.driver.fuel = 0
        action = GiftFuel(driver=self.driver, other_driver=self.other_driver, fuel=4)
        result = action.execute()
        self.assertFalse(result, "No fuel to gift")

        self.driver.fuel = 10
        self.other_driver.capacity = self.other_driver.fuel
        action = GiftFuel(driver=self.driver, other_driver=self.other_driver, fuel=4)
        result = action.execute()
        self.assertFalse(result, "No free space to receive fuel")


class ProbabilityActionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.city = City(
            id=0,
            name="Test City",
            init_fuel=10,
            init_capacity=150,
            canister_capacity=10,
            canister_price=20,
            win_price=100,
            steal_capacity=20,
            protection_force=0.25,
        )
        self.driver = Driver(id=0, name="Test Driver")
        self.other_city = City(id=1, name="Other City")
        self.other_driver = Driver(id=1, name="Other Driver")

    def test_fill_up_car_ok(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        self.city.station_capacity = 999999
        self.driver.luck = 999999
        action = FillUpCar(driver=self.driver)
        result = any(repeat_action(action))
        self.assertTrue(result)
        self.assertGreater(
            self.driver.fuel, self.city.init_fuel, "Fuel level increased"
        )

    def test_fill_up_car_fail(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        self.city.station_capacity = 0
        action = FillUpCar(driver=self.driver)
        result = any(repeat_action(action))
        self.assertEqual(self.driver.fuel, self.city.init_fuel, "No fuel on station")

        self.city.station_capacity = 10
        self.driver.luck = 1e-7
        result = any(repeat_action(action))
        self.assertEqual(self.driver.fuel, self.city.init_fuel, "Bad luck")

    def test_steal_fuel_ok(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.city).execute()
        self.city.protection_force = 1e-7
        self.city.steal_capacity = 999999
        self.driver.luck = 999999
        action = StealFuel(driver=self.driver, other_driver=self.other_driver)
        result = any(repeat_action(action))
        self.assertTrue(result)
        self.assertLess(
            self.other_driver.fuel, self.city.init_fuel, "Victim loses fuel"
        )
        self.assertGreater(self.driver.fuel, self.city.init_fuel, "Attacker gets fuel")

    def test_steal_fuel_fail(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.other_city).execute()
        self.city.protection_force = 1e-7
        self.city.steal_capacity = 999999
        self.driver.luck = 999999
        action = StealFuel(driver=self.driver, other_driver=self.other_driver)
        result = any(repeat_action(action))
        self.assertFalse(result, "Different cities")
        self.other_driver.city = None
        EnterCity(driver=self.other_driver, city=self.other_city).execute()

        self.driver.fuel = self.driver.capacity
        result = any(repeat_action(action))
        self.assertFalse(result, "No free space")
        self.driver.fuel = 10

        self.other_driver.fuel = 0
        result = any(repeat_action(action))
        self.assertFalse(result, "Other driver has no fuel")
        self.other_driver.fuel = 10

        self.city.steal_capacity = 20
        self.driver.luck = 1e-7
        result = any(repeat_action(action))
        self.assertFalse(result, "Bad luck")
        self.driver.luck = 999999

        self.city.steal_capacity = 0
        result = any(repeat_action(action))
        self.assertFalse(result, "Unable to steal")
        self.city.steal_capacity = 999999

        self.city.protection_force = 999999
        result = any(repeat_action(action))
        self.assertFalse(result, "High protection force")
        self.city.protection_force = 1e-7

    def test_duel_ok(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.city).execute()
        action = Duel(driver=self.driver, other_driver=self.other_driver, fuel=4)
        self.driver.luck = 999999
        self.other_driver.luck = 1e-7
        self.other_driver.capacity = self.city.init_fuel
        result = any(repeat_action(action))
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 14, "Driver gets fuel")
        self.assertEqual(self.other_driver.fuel, 6, "Other driver loses fuel")

        self.other_driver.capacity = 6
        self.driver.capacity = 17
        result = any(repeat_action(action))
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 17, "Driver gets full tank")
        self.assertEqual(self.other_driver.fuel, 3, "Other driver still has fuel")

        self.driver.capacity = 50
        action = Duel(driver=self.other_driver, other_driver=self.driver, fuel=2)
        result = any(repeat_action(action))
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 19, "Driver gets fuel on defence")
        self.assertEqual(self.other_driver.fuel, 1, "Other driver loses fuel on attack")

        result = any(repeat_action(action))
        self.assertTrue(result)
        self.assertEqual(self.driver.fuel, 20, "Driver gets as much fuel as he can")
        self.assertEqual(self.other_driver.fuel, 0, "Other driver loses all fuel")

    def test_duel_fail(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.other_city).execute()
        action = Duel(driver=self.driver, other_driver=self.other_driver, fuel=4)
        result = any(repeat_action(action))
        self.assertFalse(result, "Different cities")

        action = Duel(driver=self.driver, other_driver=self.other_driver, fuel=0)
        result = any(repeat_action(action))
        self.assertFalse(result, "Nothing to bet")

        action = Duel(driver=self.driver, other_driver=self.other_driver, fuel=3)
        self.driver.capacity = self.driver.fuel
        self.driver.luck = 999999
        self.other_driver.luck = 1e-7
        result = any(repeat_action(action))
        self.assertFalse(result, "No free space")

        self.driver.luck = 1e-7
        self.other_driver.luck = 999999
        result = any(repeat_action(action))
        self.assertFalse(result, "Nothing to lose")


class CoolDownActionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.freeze_time = freeze_time("2026-01-01")
        self.time_frozen = self.freeze_time.start()
        self.city = City(
            id=0,
            name="Test City",
            init_fuel=20,
            init_capacity=150,
            station_capacity=20,
            canister_capacity=10,
            canister_price=20,
            win_price=100,
            steal_capacity=10,
            protection_force=0.0,
            init_cooldown_durations={
                "fill_up_car": 3600,
                "steal_fuel": 300,
                "duel": 600,
                "expand_tank": 10800,
            },
        )
        self.driver = Driver(id=0, name="Test Driver")
        self.other_driver = Driver(id=1, name="Other Driver")
        EnterCity(driver=self.driver, city=self.city).execute()
        EnterCity(driver=self.other_driver, city=self.city).execute()
        self.actions = [
            FillUpCar(driver=self.driver),
            StealFuel(driver=self.driver, other_driver=self.other_driver),
            Duel(driver=self.driver, other_driver=self.other_driver, fuel=5),
            ExpandTank(driver=self.driver),
        ]
        self.driver.luck = 1.0
        self.other_driver.luck = 0.0

    def tearDown(self) -> None:
        self.freeze_time.stop()

    def test_initial(self) -> None:
        for cooldown in self.city.init_cooldown_durations:
            with self.subTest("Initial", cooldown=cooldown):
                self.assertFalse(self.driver.has_active_cooldown(cooldown))

    def test_apply(self) -> None:
        for action in self.actions:
            cooldown = action.cooldown_key()
            with self.subTest("Apply", cooldown=cooldown):
                action.execute()
                self.assertTrue(self.driver.has_active_cooldown(cooldown))

    def test_block(self) -> None:
        for action in self.actions:
            cooldown = action.cooldown_key()
            with self.subTest("Block", cooldown=cooldown):
                action.execute()
                result = action.execute()
                self.assertFalse(result, "Action blocked")
                self.assertTrue(self.driver.has_active_cooldown(cooldown))

    def test_release_on_timeout(self) -> None:
        for action in self.actions:
            cooldown = action.cooldown_key()
            duration = self.city.init_cooldown_durations.get(cooldown, 0)
            with self.subTest("Release", cooldown=cooldown, duration=duration):
                result = action.execute()
                self.assertTrue(result)
                self.time_frozen.tick(duration)
                self.assertFalse(self.driver.has_active_cooldown(cooldown))

    def test_apply_on_bad_luck(self) -> None:
        for action in self.actions:
            cooldown = action.cooldown_key()
            if cooldown == "expand_tank":
                continue
            with self.subTest("Bad luck", cooldown=cooldown):
                action.driver = self.other_driver
                action.other_driver = self.driver
                action.execute()
                self.assertTrue(self.other_driver.has_active_cooldown(cooldown))


if __name__ == "__main__":
    unittest.main()
