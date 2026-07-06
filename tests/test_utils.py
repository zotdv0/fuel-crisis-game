import unittest

from app.utils import to_snake_case


class TestUtils(unittest.TestCase):
    def test_snake_case(self) -> None:
        self.assertEqual(to_snake_case("camelCaseString"), "camel_case_string")
        self.assertEqual(to_snake_case("PascalCaseString"), "pascal_case_string")
        self.assertEqual(to_snake_case("Text With Spaces"), "text_with_spaces")
        self.assertEqual(to_snake_case("kebab-case-string"), "kebab_case_string")
        self.assertEqual(to_snake_case("MPEG1Layer3"), "mpeg1_layer_3")


if __name__ == "__main__":
    unittest.main()
