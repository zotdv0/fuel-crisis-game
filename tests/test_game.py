import unittest

from app.actions import EnterCity, ExpandTank, FillUpCar, LeaveCity
from app.city import City
from app.driver import Driver


class GameTest(unittest.TestCase):
    def setUp(self) -> None:
        self.city = City(
            id=0,
            name="Test City",
            init_fuel=10,
            init_capacity=50,
            station_capacity=20,
            canister_capacity=10,
            canister_price=20,
            price_win=100,
        )
        self.driver = Driver(
            id=0,
            name="Test Driver",
        )

    def test_single_player_game(self) -> None:
        EnterCity(driver=self.driver, city=self.city).execute()

        for i in range(100):
            if self.driver.fuel >= self.city.price_win:
                break

            if (
                self.driver.capacity < self.city.price_win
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


if __name__ == "__main__":
    unittest.main()
