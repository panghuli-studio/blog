"""Validate capture inputs and failure reporting without starting Xcode or a simulator."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("xcode_capture", ROOT / "scripts/capture/xcode.py")
xcode = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xcode)


class SceneChecks(unittest.TestCase):
    def scene(self, *steps):
        return {"id": "xcode/example", "steps": [*steps, {"do": "shot", "name": "result"}]}

    def test_checked_in_scenes(self):
        for scene in json.loads((ROOT / "capture/scenes.json").read_text())["scenes"]:
            xcode.check(scene)

    def test_private_helpers_and_extra_keys_are_refused(self):
        for step in ({"do": "boot", "device": "iPhone 17"}, {"do": "launch", "command": "id"},
                     {"do": "shot", "name": "extra", "marks": [{"role": "AXButton", "text": "x", "process": "other"}]}):
            with self.subTest(step=step), self.assertRaises(xcode.Failed):
                xcode.check(self.scene(step))

    def test_paths_names_and_work_are_bounded(self):
        for step in ({"do": "fill", "fields": {"Product Name": ".."}},
                     {"do": "edit", "file": "../secret.swift", "content": "x"},
                     {"do": "edit", "file": "App.swift\n", "content": "x"},
                     {"do": "pause", "s": True}, {"do": "tap", "label": "x", "times": 11},
                     {"do": "shot", "name": "../outside"}, {"do": "shot", "name": "result"}):
            with self.subTest(step=step), self.assertRaises(xcode.Failed):
                xcode.check(self.scene(step))
        with self.assertRaises(xcode.Failed):
            xcode.check({"id": "xcode/example", "steps": [{"do": "launch"}]})

    def test_failure_is_not_a_successful_capture_job(self):
        class NoUI:
            def __init__(self, out):
                self.files = []
            def debug(self, name):
                pass
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "xcode").mkdir()
            scenes = root / "scenes.json"
            scenes.write_text(json.dumps({"scenes": [self.scene({"do": "boot"})]}))
            with patch.object(xcode, "Run", NoUI):
                self.assertEqual(xcode.main(str(scenes), "xcode/example", d), 1)
            result = json.loads((root / "xcode/results.json").read_text())[0]
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["files"], [])
