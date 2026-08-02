import unittest

from freezegun import freeze_time

from core.actions import EnterCity, ExpandTank, FillUpCar, LeaveCity
from core.city import City
from core.driver import Driver


class GameTest(unittest.TestCase):
    def setUp(self) -> None:
        self.freeze_time = freeze_time("2026-01-01")
        self.time_frozen = self.freeze_time.start()
        self.city = City(
            id=0,
            name="Test City",
            init_fuel=10,
            init_capacity=50,
            station_capacity=20,
            canister_capacity=10,
            canister_price=20,
            win_price=100,
        )
        self.driver = Driver(
            id=0,
            name="Test Driver",
        )

    def tearDown(self) -> None:
        self.freeze_time.stop()

    def test_single_player_game(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()

        for i in range(100):
            if self.driver.fuel >= self.city.win_price:
                break

            if (
                self.driver.capacity < self.city.win_price
                and self.driver.fuel >= self.city.canister_price
            ):
                with self.subTest("Buy canister", step=i, fuel=self.driver.fuel):
                    result = ExpandTank(driver=self.driver).execute()
                    self.assertTrue(result, "Fuel tank expanded")
                continue

            with self.subTest("Get fuel", step=i, fuel=self.driver.fuel):
                FillUpCar(driver=self.driver).execute()

        result = LeaveCity(driver=self.driver).execute()
        self.assertTrue(result, "Player wins")

    def test_single_player_game_with_cooldowns(self) -> None:
        self.city.init_cooldown_durations = {
            "fill_up_car": 1,
            "expand_tank": 3,
        }

        time_passed = 0

        EnterCity(driver=self.driver, city=self.city).execute()

        for i in range(500):
            if self.driver.fuel >= self.city.win_price:
                break

            if (
                self.driver.capacity < self.city.win_price
                and self.driver.fuel >= self.city.canister_price
                and not self.driver.has_active_cooldown("expand_tank")
            ):
                with self.subTest("Buy canister", step=i, fuel=self.driver.fuel):
                    result = ExpandTank(driver=self.driver).execute()
                    self.assertTrue(result, "Fuel tank expanded")
                continue

            if not self.driver.has_active_cooldown("fill_up_car"):
                with self.subTest("Get fuel", step=i, fuel=self.driver.fuel):
                    FillUpCar(driver=self.driver).execute()
                continue

            # Nothing to do, just wait
            with self.subTest("Wait", step=i, time=time_passed):
                time_passed += 1
                self.time_frozen.tick(1)

        result = LeaveCity(driver=self.driver).execute()
        self.assertTrue(result, "Player wins")


if __name__ == "__main__":
    unittest.main()
