#!/usr/bin/env python3
"""Tests for the late-work excuse entry."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import main


class TestLine(unittest.TestCase):
    def test_exact_line(self):
        self.assertEqual(
            main.LINE,
            "Sorry I'm late \u2014 the bus driver and I both saw my stop, "
            "silently agreed neither of us was ready for work, and rode on.",
        )

    def test_within_160_characters(self):
        self.assertLessEqual(len(main.LINE), 160)
        self.assertEqual(len(main.LINE), 118)

    def test_single_line_and_non_blank(self):
        self.assertNotIn("\n", main.LINE)
        self.assertNotIn("\r", main.LINE)
        self.assertTrue(main.LINE.strip())

    def test_validate_accepts_line(self):
        self.assertEqual(main.validate(main.LINE), main.LINE)

    def test_validate_rejects_blank(self):
        with self.assertRaises(ValueError):
            main.validate("   ")

    def test_validate_rejects_multiline(self):
        with self.assertRaises(ValueError):
            main.validate("sorry\nlate")

    def test_validate_rejects_overlong(self):
        with self.assertRaises(ValueError):
            main.validate("x" * 161)

    def test_validate_line_accepts_line(self):
        self.assertEqual(main.validate_line(main.LINE), main.LINE)

    def test_validate_line_accepts_exactly_160_characters(self):
        line = "x" * 160
        self.assertEqual(main.validate_line(line), line)

    def test_validate_line_rejects_empty_and_carriage_return(self):
        with self.assertRaises(ValueError):
            main.validate_line("")
        with self.assertRaises(ValueError):
            main.validate_line("sorry\rlate")

    def test_validate_line_rejects_non_string(self):
        with self.assertRaises(ValueError):
            main.validate_line(None)

    def test_validate_line_rejects_unencodable_surrogate(self):
        with self.assertRaises(ValueError):
            main.validate_line("sorry \ud800 late")


class TestWriteEntry(unittest.TestCase):
    def test_writes_exact_line_to_given_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "entry.txt"
            written = main.write_entry(str(target))
            self.assertEqual(written, target)
            content = target.read_text(encoding="utf-8")
            self.assertEqual(content, main.LINE + "\n")
            self.assertEqual(content.strip().splitlines(), [main.LINE])

    def test_output_path_env_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "entry.txt"
            with mock.patch.dict(os.environ, {"OUTPUT_PATH": str(target)}):
                main.write_entry()
            self.assertEqual(
                target.read_text(encoding="utf-8"), main.LINE + "\n"
            )

    def test_write_leaves_no_temp_files_and_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "entry.txt"
            target.write_text("stale contents\n", encoding="utf-8")
            main.write_entry(str(target))
            self.assertEqual(
                target.read_text(encoding="utf-8"), main.LINE + "\n"
            )
            self.assertEqual(
                sorted(p.name for p in Path(tmp).iterdir()),
                ["entry.txt"],
            )

    def test_default_output_is_kit_path(self):
        self.assertEqual(main.DEFAULT_OUTPUT, "/output/entry.txt")


if __name__ == "__main__":
    unittest.main()
