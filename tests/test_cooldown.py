import unittest
from datetime import timedelta

from freezegun import freeze_time

from app.cooldown import CoolDown


class CoolDownTest(unittest.TestCase):
    def setUp(self) -> None:
        self.freeze_time = freeze_time("2026-01-01")
        self.time_frozen = self.freeze_time.start()
        self.now = self.freeze_time.time_to_freeze
        self.cooldown = CoolDown(duration=3600)

    def tearDown(self) -> None:
        self.freeze_time.stop()

    def test_cooldown_1h(self) -> None:
        self.assertEqual(self.cooldown.created, self.now, "Created time")
        self.assertEqual(
            self.cooldown.expires, self.now + timedelta(seconds=3600), "Expires time"
        )
        self.assertEqual(self.cooldown.duration, 3600, "Duration")
        self.assertTrue(self.cooldown.is_active(), "Cooldown is active")
        self.assertFalse(self.cooldown.is_expired(), "Cooldown is not expired")

        self.time_frozen.tick(3599)
        self.assertTrue(self.cooldown.is_active(), "Cooldown is still active")
        self.assertFalse(self.cooldown.is_expired(), "Cooldown is still not expired")

    def test_cooldown_expires(self) -> None:
        self.time_frozen.tick(3600)
        self.assertFalse(self.cooldown.is_active(), "Cooldown is not active")
        self.assertTrue(self.cooldown.is_expired(), "Cooldown is expired")

        self.cooldown.add_seconds(60)
        self.assertTrue(self.cooldown.is_active(), "Cooldown is active again")
        self.assertFalse(self.cooldown.is_expired(), "Cooldown is not expired again")
        self.assertEqual(self.cooldown.duration, 3660, "Duration increased")
        self.assertEqual(
            self.cooldown.expires, self.now + timedelta(seconds=3660), "Expires later"
        )

        self.time_frozen.tick(20)
        self.cooldown.stop()
        self.assertFalse(self.cooldown.is_active(), "Stopped cooldown is not active")
        self.assertTrue(self.cooldown.is_expired(), "Stopped cooldown is expired")
        self.assertEqual(self.cooldown.duration, 3620, "Duration changed")
        self.assertEqual(
            self.cooldown.expires, self.now + timedelta(seconds=3620), "Expires now"
        )

    def test_infinite_cooldown(self) -> None:
        self.cooldown = CoolDown()
        self.assertEqual(self.cooldown.created, self.now, "Created time")
        self.assertIsNone(self.cooldown.expires, "Never expires")
        self.assertIsNone(self.cooldown.duration, "No duration")
        self.assertTrue(self.cooldown.is_active(), "Cooldown is active")
        self.assertFalse(self.cooldown.is_expired(), "Cooldown is not expired")

        self.time_frozen.tick(3600)
        self.assertTrue(self.cooldown.is_active(), "Cooldown is still active")
        self.assertFalse(self.cooldown.is_expired(), "Cooldown is still not expired")

        self.cooldown.add_seconds(60)
        self.assertIsNone(self.cooldown.expires, "Still never expires")
        self.assertIsNone(self.cooldown.duration, "Still no duration")
        self.assertTrue(self.cooldown.is_active(), "Cooldown is still active")
        self.assertFalse(self.cooldown.is_expired(), "Cooldown is still not expired")

        self.time_frozen.tick(20)
        self.cooldown.stop()
        self.assertFalse(self.cooldown.is_active(), "Stopped cooldown is not active")
        self.assertTrue(self.cooldown.is_expired(), "Stopped cooldown is expired")
        self.assertEqual(self.cooldown.duration, 3620, "Duration changed")
        self.assertEqual(
            self.cooldown.expires, self.now + timedelta(seconds=3620), "Expires now"
        )

    def test_cooldown_compare(self) -> None:
        cde = CoolDown(duration=3600)
        cdg = CoolDown(duration=3601)
        cdl = CoolDown(duration=3599)
        cdi = CoolDown()
        cdk = CoolDown()
        self.assertEqual(self.cooldown, cde)
        self.assertLess(self.cooldown, cdg)
        self.assertGreater(self.cooldown, cdl)
        self.assertLess(self.cooldown, cdi)
        self.assertEqual(cdi, cdk)

    def test_cooldown_add(self) -> None:
        self.cooldown += 20
        self.assertEqual(self.cooldown.duration, 3620)


if __name__ == "__main__":
    unittest.main()
