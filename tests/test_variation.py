"""Isolated behavior checks; never uses the real skill history or network."""
import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
SCRIPT = Path(__file__).resolve().parents[1] / "scripts/variation.py"
SPEC = importlib.util.spec_from_file_location("variation_under_test", SCRIPT)
variation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(variation)

PLAN = {"opening_shape": "question", "story_flow": "demonstration", "detail_focus": "object"}
DRAFT = "Before the morning inspection we checked the copper hinge beside the narrow doorway. The original fitting moved under pressure so the crew compared both fasteners and documented the final adjustment before closing the work area."


class VariationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.state = self.root / "state"
        self.plan_file = self.root / "plan.json"
        self.plan_file.write_text(json.dumps(PLAN), encoding="utf-8")
        self.text_file = self.root / "draft.txt"
        self.text_file.write_text(DRAFT, encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, *args, expected=0, env=None, global_state=False):
        command = [sys.executable, str(SCRIPT)]
        if global_state:
            command += ["--state-dir", str(self.state)]
        command += list(args)
        if not global_state and env is None:
            command += ["--state-dir", str(self.state)]
        result = subprocess.run(command, capture_output=True, text=True, env=env or {"PYTHONDONTWRITEBYTECODE": "1"}, timeout=12)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def record(self, expected=0):
        return self.cli("record", "--plan-file", str(self.plan_file), "--text-file", str(self.text_file), expected=expected)

    def history(self):
        return json.loads((self.state / "history.json").read_text(encoding="utf-8"))

    def test_read_only_missing_history_and_state_overrides(self):
        result = self.cli("plan", "--seed", "8", global_state=True)
        self.assertEqual(result["status"], "planned")
        self.assertEqual(set(result["plan"]), set(variation.REQUIRED_AXES))
        self.assertEqual(self.cli("check", "--text-file", str(self.text_file))["status"], "distinct")
        self.assertFalse(self.state.exists())
        override = self.root / "override"
        self.cli("plan", "--seed", "8", env={"CONTENT_STUDIO_STATE_DIR": str(override), "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertFalse(override.exists())
        self.cli("record", "--plan-file", str(self.plan_file), "--text-file", str(self.text_file), env={"CONTENT_STUDIO_STATE_DIR": str(override), "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertTrue((override / "history.json").exists())
        self.assertFalse(self.state.exists())

    def test_state_precedence_xdg_and_default(self):
        with mock.patch.dict(os.environ, {"CONTENT_STUDIO_STATE_DIR": str(self.root / "env"), "XDG_STATE_HOME": str(self.root / "xdg")}, clear=True):
            self.assertEqual(variation.state_directory(str(self.root / "explicit")), self.root / "explicit")
            self.assertEqual(variation.state_directory(), self.root / "env")
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(self.root / "xdg")}, clear=True):
            self.assertEqual(variation.state_directory(), self.root / "xdg/anti-algorithm-content-studio")
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(Path, "home", return_value=self.root):
            self.assertEqual(variation.state_directory(), self.root / ".local/state/anti-algorithm-content-studio")

    def test_record_and_normalized_exact_repeat(self):
        self.assertEqual(self.record()["status"], "recorded")
        before = (self.state / "history.json").read_bytes()
        self.text_file.write_text(DRAFT.upper().replace(".", "!!!"), encoding="utf-8")
        self.assertEqual(self.record(expected=1)["status"], "duplicate")
        self.assertEqual(self.cli("check", "--text-file", str(self.text_file), expected=1)["status"], "duplicate")
        self.assertEqual((self.state / "history.json").read_bytes(), before)

    def test_rephrased_near_text_repeat_and_distinct(self):
        self.record()
        self.text_file.write_text(DRAFT.replace("morning", "afternoon"), encoding="utf-8")
        result = self.cli("check", "--text-file", str(self.text_file), expected=1)
        self.assertEqual(result["status"], "near_duplicate")
        self.assertGreaterEqual(result["shingle_jaccard"], 0.65)
        self.assertEqual(result["policy"]["minimum_near_text_tokens"], 8)
        self.assertEqual(self.record(expected=1)["status"], "near_duplicate")
        self.text_file.write_text("A small notebook held the route directions while rain crossed the station roof.", encoding="utf-8")
        self.assertEqual(self.record()["status"], "recorded")

    def test_short_text_only_exact_check_and_fingerprint_bound(self):
        self.assertEqual(variation.fingerprint("seven ordinary words do not qualify here")[1], [])
        self.assertTrue(variation.fingerprint("eight ordinary words now qualify for overlap checks")[1])
        _, hashes = variation.fingerprint(" ".join("token" + str(index) for index in range(1000)))
        self.assertEqual(len(hashes), 512)
        self.assertEqual(hashes, sorted(set(hashes)))

    def test_plan_keeps_and_avoids_both_immediate_axes(self):
        self.record()
        for seed in range(8):
            result = self.cli("plan", "--keep", "detail_focus=constraint", "--seed", str(seed))
            self.assertEqual(result["plan"]["detail_focus"], "constraint")
            self.assertNotEqual(result["plan"]["opening_shape"], PLAN["opening_shape"])
            self.assertNotEqual(result["plan"]["story_flow"], PLAN["story_flow"])
            self.assertFalse(result["limited_variation"])
        result = self.cli("plan", "--keep", "opening_shape=question", "--seed", "4")
        self.assertEqual(result["plan"]["opening_shape"], "question")
        self.assertTrue(result["limited_variation"])
        self.assertNotEqual(result["plan"]["story_flow"], PLAN["story_flow"])

    def test_impossible_and_invalid_plans_are_truthful(self):
        self.record()
        arguments = [item for key, value in PLAN.items() for item in ("--keep", key + "=" + value)]
        result = self.cli("plan", *arguments, expected=5)
        self.assertEqual(result["status"], "plan_exhausted")
        self.assertEqual(self.cli("plan", "--keep", "role=expert", expected=2)["status"], "invalid_keep")
        self.cli("plan", "--keep", "detail_focus=object", "--keep", "detail_focus=action", expected=2)
        self.plan_file.write_text(json.dumps({**PLAN, "setting": "invented"}), encoding="utf-8")
        self.assertEqual(self.record(expected=2)["status"], "invalid_plan")

    def test_voice_opt_in_seed_and_plan_output_roundtrip(self):
        first = self.cli("plan", "--include-voice", "--seed", "31")
        self.assertEqual(first, self.cli("plan", "--include-voice", "--seed", "31"))
        self.assertIn(first["plan"]["voice"], variation.AXES["voice"])
        self.assertEqual(self.cli("plan", "--keep", "voice=understated")["plan"]["voice"], "understated")
        self.plan_file.write_text(json.dumps(first), encoding="utf-8")
        self.assertEqual(self.record()["plan"], first["plan"])

    def test_corrupt_history_never_silently_resets(self):
        self.state.mkdir()
        history = self.state / "history.json"
        for damaged in ("not json", '{"schema_version":99,"entries":[]}', '{"schema_version":1,"entries":[{"draft":"private"}]}'):
            history.write_text(damaged, encoding="utf-8")
            self.assertEqual(self.cli("plan", expected=3)["status"], "history_invalid")
            self.cli("check", "--text-file", str(self.text_file), expected=3)
            self.record(expected=3)
            self.assertEqual(history.read_text(encoding="utf-8"), damaged)

    def test_no_raw_draft_or_brief_persisted_and_checks_do_not_write(self):
        self.plan_file.write_text(json.dumps({"plan": PLAN, "brief": "private brief marker"}), encoding="utf-8")
        self.record()
        before = {path.name: path.read_bytes() for path in self.state.iterdir()}
        data = self.history()
        entry = data["entries"][0]
        self.assertEqual(set(entry), {"id", "recorded_at", "plan", "content_sha256", "shingle_hashes"})
        serialized = json.dumps(data)
        for raw in (DRAFT, "copper", "private brief marker"):
            self.assertNotIn(raw, serialized)
        self.cli("plan", "--seed", "1")
        self.cli("check", "--text-file", str(self.text_file), expected=1)
        self.assertEqual({path.name: path.read_bytes() for path in self.state.iterdir()}, before)

    def test_concurrent_records_not_lost_and_exact_race_rejected(self):
        texts = [
            "Copper hinges rested beside a narrow doorway before the first inspection began.",
            "Rain crossed the station roof while a notebook marked the northern route.",
            "Several bright lanterns guided boats toward shallow water beyond the stone pier.",
            "Fresh bread cooled near an open window above the quiet corner shop.",
        ]
        files = []
        for index, text in enumerate(texts):
            path = self.root / (str(index) + ".txt")
            path.write_text(text, encoding="utf-8")
            files.append(path)
        def run(path):
            return subprocess.run([sys.executable, str(SCRIPT), "record", "--plan-file", str(self.plan_file), "--text-file", str(path), "--state-dir", str(self.state)], capture_output=True, text=True, env={"PYTHONDONTWRITEBYTECODE": "1"}, timeout=12)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(run, files))
        self.assertEqual([result.returncode for result in results], [0] * 4)
        self.assertEqual(len(self.history()["entries"]), 4)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(run, [self.text_file, self.text_file]))
        self.assertEqual(sorted(result.returncode for result in results), [0, 1])
        self.assertEqual(len(self.history()["entries"]), 5)

    def test_bounded_history_and_recent_plan_exhaustion(self):
        self.record()
        entry = self.history()["entries"][0]
        entries = [{**entry, "id": format(index, "032x")} for index in range(501)]
        variation.atomic_write(self.state, entries)
        self.assertEqual(len(variation.read_history(self.state)), 500)
        self.assertEqual(variation.read_history(self.state)[0]["id"], format(1, "032x"))
        self.assertEqual(variation.RECENT_PLANS, 20)
        recent = []
        for index, focus in enumerate(variation.AXES["detail_focus"]):
            recent.append({**entry, "id": format(index, "032x"), "plan": {**PLAN, "detail_focus": focus}})
        with self.assertRaises(variation.Failure) as exhausted:
            variation.propose(recent, ["opening_shape=question", "story_flow=demonstration"], seed=1)
        self.assertEqual(exhausted.exception.code, 5)
        other = {**PLAN, "opening_shape": "scene_entry", "story_flow": "chronological"}
        old = [{**entry, "plan": PLAN}] + [{**entry, "plan": other} for _ in range(20)]
        result = variation.propose(old, [key + "=" + value for key, value in PLAN.items()], seed=1)
        self.assertEqual(result["plan"], PLAN)

    def test_state_directory_regular_file_fails_closed(self):
        self.state.write_text("not a state directory", encoding="utf-8")
        self.cli("plan", expected=3)
        self.cli("check", "--text-file", str(self.text_file), expected=3)
        self.record(expected=3)
        self.assertEqual(self.state.read_text(encoding="utf-8"), "not a state directory")

    def test_busy_lock_fails_closed(self):
        self.state.mkdir()
        (self.state / ".record.lock").mkdir()
        result = self.record(expected=4)
        self.assertEqual(result["status"], "state_busy")
        self.assertFalse((self.state / "history.json").exists())
        self.assertTrue((self.state / ".record.lock").exists())

    def test_invalid_input_and_argument_output_is_json(self):
        self.text_file.write_text("   ", encoding="utf-8")
        self.assertEqual(self.record(expected=2)["status"], "invalid_input")
        self.cli("check", "--text-file", str(self.root / "missing"), expected=2)
        self.assertEqual(self.cli("plan", "--keep", expected=2)["status"], "invalid_arguments")


if __name__ == "__main__":
    unittest.main()
