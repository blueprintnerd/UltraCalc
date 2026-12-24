"""Run with: python -m unittest"""
import io
import json
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import cli
import extensionhandler
import history


class TempFolderTest(unittest.TestCase):
    """Keeps the tests away from the real history and extensions."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        patcher = mock.patch.object(history, "HISTORY_FILE", self.folder / "UltraCalc" / "history.json")
        patcher.start()
        self.addCleanup(patcher.stop)


class MathTests(TempFolderTest):
    def test_answers(self):
        for equation, answer in {
            "3(9 / 3) + 8": "17", "2+3*4": "14", "(2+3)*4": "20", "10-3-2": "5", "8/2(2+2)": "16",
            "2^3^2": "512", "-2^2": "-4", "(-2)^2": "4", "2^-1": "0.5", "2**3": "8", "2(3)^2": "18",
            "(1+2)(3+4)": "21", "(1+2)3": "9", "-7 % 3": "-1", "10 - -3": "13", "6 x 7": "42",
            "8 ÷ 2": "4", "123+456": "579", "0.1+0.2": "0.3", "7/2": "3.5", "add 3, 4": "7",
            "add 1 2 3": "6", "mul 6, 7": "42", "sub 3 from 10": "7", "div 8 by 2": "4", "mod 17 by 5": "2",
        }.items():
            with self.subTest(equation):
                self.assertEqual(cli.evaluate(equation), answer)

    def test_errors(self):
        for equation in ["", "2+", "(2", "2)", "()", "1/0", "5%0", "3 4", "hello", "1.2.3", "9^9^9",
                         "(-8)^0.5", "0^-1", "2*/3", "(" * 5000, "10^400*1.5", "9.0^999", "add 1"]:
            with self.subTest(equation[:20]), self.assertRaises(ValueError):
                cli.evaluate(equation)


class HistoryTests(TempFolderTest):
    def results(self):
        return [entry["result"] for entry in history.read_off_history()]

    def test_keeps_every_result_once(self):
        cli.evaluate("2+3*4")
        cli.evaluate("add 1 2 3")
        cli.evaluate("8/2")
        self.assertEqual(self.results(), [14, 6, 4])

    def test_oldest_entries_are_dropped(self):
        with mock.patch.object(history, "MAX_ENTRIES", 2):
            for number in (1, 2, 3):
                history.save_to_history(number)
        self.assertEqual(self.results(), [2, 3])

    def test_damaged_file_does_not_block_the_answer(self):
        history.HISTORY_FILE.parent.mkdir()
        history.HISTORY_FILE.write_text("oops")
        with redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.evaluate("1+1"), "2")
        self.assertIn("history not saved", err.getvalue())
        self.assertEqual(history.HISTORY_FILE.read_text(), "oops")


class ExtensionTests(TempFolderTest):
    def archive(self, manifest=None, **files):
        path = self.folder / "test.uce"
        manifest = manifest or {"name": "My Ext", "version": "1.0", "main": "gui.py"}
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("manifest.json", json.dumps(manifest))
            for name, text in (files or {"gui.py": ""}).items():
                archive.writestr(name, text)
        return path

    def test_install_and_list(self):
        base = self.folder / "ext"
        extensionhandler.install_extension(self.archive(), base)
        extensionhandler.install_extension(
            self.archive({"name": "My Ext", "version": "2.0", "main": "gui.py"}), base)
        self.assertEqual([e.version for e in extensionhandler.list_extensions(base)], ["2.0"])
        self.assertTrue((base / "My_Ext" / "gui.py").is_file())

    def test_bad_archives(self):
        bad = self.folder / "bad.uce"
        bad.write_text("not a zip")
        with self.assertRaises(extensionhandler.ExtensionError):
            extensionhandler.validate_extension(bad)
        with self.assertRaises(extensionhandler.ExtensionError):
            extensionhandler.validate_extension(self.archive({"name": "x", "version": "1"}))
        with self.assertRaises(extensionhandler.ExtensionError):
            extensionhandler.validate_extension(self.archive(**{"gui.py": "", "../evil.txt": ""}))
        with self.assertRaises(extensionhandler.ExtensionError):
            extensionhandler.validate_extension(self.folder / "missing.uce")

    def test_commands(self):
        base, file = self.folder / "ext", self.archive()
        with redirect_stdout(io.StringIO()) as out:
            cli.parse_buffer(f'ext install "{file}" -o "{base}"')
            cli.parse_buffer(f'ext list -d "{base}"')
        self.assertIn("My Ext v1.0 (main: gui.py)", out.getvalue())

    def test_python_command_in_exe(self):
        exe = self.folder / "ultracalc-cli.exe"
        with mock.patch.object(sys, "frozen", True, create=True), mock.patch.object(sys, "executable", str(exe)):
            with self.assertRaises(extensionhandler.ExtensionError):
                extensionhandler.python_command("gui.py")
            app = self.folder / "UltraCalc.exe"
            app.touch()
            self.assertEqual(extensionhandler.python_command("gui.py"), [str(app), "--run-extension", "gui.py"])


if __name__ == "__main__":
    unittest.main()
