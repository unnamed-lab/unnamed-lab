import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from PIL import Image

spec = spec_from_file_location("build_calligram", Path(__file__).with_name("build-calligram.py"))
module = module_from_spec(spec)
spec.loader.exec_module(module)
make_portrait = module.make_portrait


class PortraitTests(unittest.TestCase):
    def test_portrait_uses_a_square_full_size_canvas(self):
        # given / when
        portrait = make_portrait()

        # then
        self.assertEqual(portrait.size, (1000, 1000))

    def test_portrait_keeps_a_transparent_margin_for_the_readme_background(self):
        # given / when
        portrait = make_portrait()

        # then
        self.assertEqual(portrait.getpixel((0, 0))[3], 0)

    def test_export_removes_the_rectangular_background(self):
        # given / when
        make_portrait()
        with Image.open(Path(__file__).resolve().parents[1] / "assets" / "portrait-calligram.png") as portrait:
            # then
            self.assertEqual(portrait.convert("RGBA").getpixel((0, 0))[3], 0)


if __name__ == "__main__":
    unittest.main()
