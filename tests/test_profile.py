"""Offline regression checks for the four SVGs used on the GitHub profile."""
from datetime import date, timedelta
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET

import yaml

from generator import build, data
from generator.config import ConfigError, validate_config
from generator.plates import contributions
from generator.themes import adaptive_theme

ROOT = Path(__file__).resolve().parents[1]


def profile():
    return validate_config(yaml.safe_load((ROOT / "config.yml").read_text(encoding="utf-8")))


class ProfileTests(unittest.TestCase):
    def test_responsive_assets(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        assets = re.findall(r'(?:src|srcset)="\./assets/generated/([^"]+)"', readme)
        self.assertEqual(len(set(assets)), 4)
        for motion in (False, True):
            cfg = profile()
            cfg["motion"] = motion
            images = build.render_all(cfg, data.load_demo())
            for filename in assets:
                with self.subTest(filename=filename, motion=motion):
                    self.assertTrue((ROOT / "assets" / "generated" / filename).is_file())
                    svg = images[filename]
                    root = ET.fromstring(svg)
                    self.assertEqual(root.get("width"), "390" if "mobile" in filename else "850")
                    self.assertIsNone(root.find("{*}rect"))
                    self.assertIn("@media (prefers-color-scheme: dark)", svg)
                    self.assertIn("var(--ink,", svg)
                    self.assertEqual("prefers-reduced-motion" in svg, motion)
                    self.assertNotIn("@keyframes arrive", svg)
                    self.assertLessEqual(len(svg.encode()), 48000 if "stats" in filename else 110000)

    def test_window_excludes_earlier_peak_and_keeps_annual_total(self):
        values = [50] + [0] * 11 + [3]
        dates = [date(2026, 1, 4) + timedelta(weeks=i) for i in range(len(values))]
        series = (values, dates, sum(values), 0)
        def chart(window):
            svg = contributions.render(series, {}, ["year"], adaptive_theme(profile()["themes"]),
                                       locale="zh-CN", window=window)
            return ET.fromstring(svg).findtext("{*}desc")
        self.assertIn("近 12 周共 3 次贡献", chart(12))
        self.assertIn("3月29日当周", chart(12))
        self.assertIn("53", chart(12))
        self.assertIn("过去一年共 53 次贡献", chart(None))

    def test_reject_invalid_options(self):
        for section, key, value in (("profile", "adaptive", "false"), ("stats", "weeks", True),
                                    ("stats", "weeks", 0), ("stats", "weeks", 54)):
            cfg = profile()
            cfg[section][key] = value
            with self.assertRaises(ConfigError):
                validate_config(cfg)
