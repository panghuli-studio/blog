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

    def test_accessible_onboarding_window_does_not_need_cgwindow_match(self):
        with tempfile.TemporaryDirectory() as d:
            def ready(predicate, *args, **kwargs):
                self.assertTrue(predicate(), "the accessible dialog must be accepted")
            with patch.object(xcode.os.path, "expanduser", return_value=str(Path(d) / "macros.plist")), \
                    patch.object(xcode.subprocess, "run"), \
                    patch.object(xcode.subprocess, "check_output", return_value="/Applications/Xcode.app/Contents/Developer"), \
                    patch.object(xcode, "ax", return_value="[]"), \
                    patch.object(xcode, "windows", return_value=[{"title": "Xcode", "frame": {"x": 560, "y": 71, "w": 480, "h": 632}}]), \
                    patch.object(xcode, "wait_for", side_effect=ready), patch.object(xcode.time, "sleep"):
                xcode.Run(d).launch({})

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


class RequestChecks(unittest.TestCase):
    def test_unknown_unsupported_and_empty_requests_fail_without_ui(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            scenes = root / "scenes.json"
            scenes.write_text(json.dumps({"scenes": []}))
            for ids in ("web/unknown", " xcode/unknown", "xcode/unknown", " , "):
                with self.subTest(ids=ids), patch.object(xcode, "Run") as ui:
                    self.assertEqual(xcode.main(str(scenes), ids, d), 1)
                    ui.assert_not_called()

    def test_failed_or_missing_manifest_results_fail_the_job(self):
        spec = importlib.util.spec_from_file_location("capture_manifest", ROOT / "scripts/capture/manifest.py")
        manifest = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(manifest)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            scenes = root / "scenes.json"
            scenes.write_text(json.dumps({"scenes": [{"id": "xcode/example"}]}))
            for ids in ("web/unknown", " xcode/unknown", "xcode/example", ""):
                with self.subTest(ids=ids):
                    self.assertEqual(manifest.main(str(scenes), ids, d), 1)
                    self.assertTrue((root / "manifest.json").is_file())
            (root / "xcode").mkdir()
            (root / "xcode/results.json").write_text(json.dumps([
                {"id": "xcode/example", "status": "ok", "files": ["xcode/missing.png"]}]))
            self.assertEqual(manifest.main(str(scenes), "xcode/example", d), 1)
            (root / "xcode/result.png").write_bytes(b"fixture")
            (root / "xcode/results.json").write_text(json.dumps([
                {"id": "xcode/example", "status": "ok", "files": ["xcode/result.png"]}]))
            self.assertEqual(manifest.main(str(scenes), " xcode/example", d), 0)
