"""project_tracker.py: the data rules, the counts and the commands show, build and check."""

import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "project_tracker.py"
TRACKER = "research_lab/planning/tracker"
OLD_LAYOUT = "this lab uses the 0.1 layout; run science-ultrapowers:initializing-a-research-lab to migrate it"

VALID = {
    "project": "Soil moisture",
    "updated": "2027-03-01",
    "source_plan": "docs/plan of the project.md",
    "phases": [
        {
            "id": "P1",
            "name": "Literature",
            "period": "Jan 2027",
            "summary": "Survey prior work.",
            "items": [
                {"name": "Survey", "kind": "literature", "status": "done", "note": "18 papers recorded",
                 "source": "research_lab/literature/SOURCES.csv"},
                {"name": "Framing", "kind": "question", "status": "done", "note": "",
                 "source": "DEC-0001 in research_lab/decisions/DECISION_LOG.md"},
            ],
        },
        {
            "id": "P2",
            "name": "Experiments",
            "items": [
                {"name": "Baselines", "kind": "experiment", "status": "in_progress", "note": "4 of 10 runs complete",
                 "source": "research_lab/experiments/EXPERIMENT_REGISTER.md"},
                {"name": "Ablation study", "kind": "experiment", "status": "todo"},
            ],
        },
    ],
}
FILES = (
    "docs/plan of the project.md",
    "research_lab/literature/SOURCES.csv",
    "research_lab/decisions/DECISION_LOG.md",
    "research_lab/experiments/EXPERIMENT_REGISTER.md",
    "research_lab/reviews/my report.md",
)


def load_module():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("project_tracker_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TrackerCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        for rel in FILES:
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")
        self.folder = self.root / TRACKER
        self.folder.mkdir(parents=True)
        self.data_file = self.folder / "project_tracker.json"
        self.data = copy.deepcopy(VALID)
        self.write(self.data)

    def write(self, data):
        self.data_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def run_script(self, *args, cwd=None, env=None, script=SCRIPT):
        result = subprocess.run(
            [sys.executable, "-B", str(script), *args], cwd=cwd or self.root, capture_output=True,
            env={**os.environ, **(env or {})}, timeout=60,
        )
        result.out = result.stdout.decode("utf-8", "backslashreplace").replace("\r\n", "\n")
        result.err = result.stderr.decode("utf-8", "backslashreplace").replace("\r\n", "\n")
        self.assertNotIn("Traceback", result.err)
        return result

    def problems(self, data=None):
        module = load_module()
        data = self.data if data is None else data
        return module.format_problems(data) or module.content_problems(data, self.root)

    def item(self, phase=1, index=1):
        return self.data["phases"][phase]["items"][index]


class TestFormat(TrackerCase):
    def test_valid_data_has_no_problem(self):
        self.assertEqual(self.problems(), [])

    def test_each_missing_key_is_named(self):
        for key in ("project", "updated", "source_plan", "phases"):
            data = copy.deepcopy(VALID)
            del data[key]
            self.assertEqual(self.problems(data), [f"missing key '{key}'"])
        for key in ("id", "name", "items"):
            data = copy.deepcopy(VALID)
            del data["phases"][0][key]
            found = self.problems(data)
            self.assertEqual(len(found), 1, found)
            self.assertIn("phase 1", found[0])
            self.assertIn(f"missing key '{key}'", found[0])
        for key in ("name", "kind", "status"):
            data = copy.deepcopy(VALID)
            del data["phases"][1]["items"][1][key]
            found = self.problems(data)
            self.assertEqual(len(found), 1, found)
            self.assertIn("phase 2 (P2), item 2", found[0])
            self.assertIn(f"missing key '{key}'", found[0])

    def test_wrong_types_are_refused(self):
        cases = [
            (["a list"], "the data must be a JSON object"),
            ({**VALID, "project": 3}, "'project' must be text"),
            ({**VALID, "project": "  "}, "'project' is empty"),
            ({**VALID, "phases": {}}, "'phases' must be a list"),
            ({**VALID, "phases": ["P1"]}, "phase 1: must be an object"),
            ({**VALID, "phases": [{"id": "P1", "name": "A", "items": {}}]}, "phase 1 (P1): 'items' must be a list"),
            ({**VALID, "phases": [{"id": "P1", "name": "A", "items": ["x"]}]}, "phase 1 (P1), item 1: must be an object"),
        ]
        for data, message in cases:
            self.assertEqual(self.problems(data), [message])
        self.item()["note"] = None
        self.assertEqual(self.problems(), ['phase 2 (P2), item 2 ("Ablation study"): \'note\' must be text'])

    def test_unknown_key_is_refused(self):
        self.item()["staus"] = "done"
        self.assertEqual(self.problems(), ['phase 2 (P2), item 2 ("Ablation study"): unknown key \'staus\''])

    def test_unknown_status_is_refused(self):
        self.item()["status"] = "completed"
        found = self.problems()
        self.assertEqual(len(found), 1)
        self.assertIn("'completed'", found[0])
        self.assertIn("done, in_progress, todo, withdrawn", found[0])

    def test_no_phase_fails_and_an_empty_phase_passes(self):
        self.assertEqual(self.problems({**VALID, "phases": []}), ["the tracker has no phase"])
        self.data["phases"][1]["items"] = []
        self.assertEqual(self.problems(), [])


class TestContent(TrackerCase):
    def test_note_of_30_words_passes_and_31_fails(self):
        self.item()["note"] = " ".join(["word"] * 30)
        self.assertEqual(self.problems(), [])
        self.item()["note"] = " ".join(["word"] * 31)
        self.assertEqual(self.problems(),
                         ['phase 2 (P2), item 2 ("Ablation study"): the note has 31 words; the limit is 30'])

    def test_kind_of_24_characters_passes_and_25_fails(self):
        self.item()["kind"] = "k" * 24
        self.assertEqual(self.problems(), [])
        self.item()["kind"] = "k" * 25
        self.assertIn("the kind has 25 characters; the limit is 24", self.problems()[0])
        self.item()["kind"] = " "
        self.assertIn("'kind' is empty", self.problems()[0])

    def test_status_needs_a_source(self):
        for status in ("done", "in_progress", "withdrawn"):
            for source in ("", "  ", None):
                item = self.item()
                item["status"] = status
                item.pop("source", None)
                if source is not None:
                    item["source"] = source
                found = self.problems()
                self.assertEqual(len(found), 1, (status, source, found))
                self.assertIn("names no lab record", found[0])
        self.item()["status"] = "todo"
        self.assertEqual(self.problems(), [])

    def test_missing_source_path_is_reported(self):
        self.item()["source"] = "research_lab/reviews/none.md"
        self.assertEqual(self.problems(), [
            'phase 2 (P2), item 2 ("Ablation study"): the source names research_lab/reviews/none.md, which does not exist'])
        self.item()["source"] = "EXP-0001 in research_lab/decisions/DECISION_LOG.md; research_lab/none/a.md"
        self.assertEqual(len(self.problems()), 1)
        self.item()["source"] = "experiment register, EXP-0001"
        self.assertEqual(self.problems(), [])

    def test_source_as_people_write_it(self):
        log = "research_lab/decisions/DECISION_LOG.md"
        for source in (
            "research_lab/reviews/my report.md",
            "research_lab/reviews/my report.md, section 2",
            "research_lab/reviews/my report.md section 2",
            f"{log}#DEC-0007",
            f"{log}:12",
            f"{log}.",
            f"see ({log})",
            f"`{log}` (DEC-0007)",
            f"{log}; research_lab/literature/SOURCES.csv",
            f"{log} and research_lab/literature/SOURCES.csv",
            "research_lab\\decisions\\DECISION_LOG.md",
            "./research_lab/decisions/",
            "my_research_lab/elsewhere.md",
        ):
            self.item()["source"] = source
            self.assertEqual(self.problems(), [], source)

    def test_source_plan_rules(self):
        for plan, message in (
            ("docs/none.md", "which does not exist"),
            ("docs", "which is not a file"),
            ("../plan.md", "outside the project"),
            ("/etc/plan.md", "must be a path from the project root"),
            ("C:\\plans\\plan.md", "must be a path from the project root"),
            (" ", "is empty"),
        ):
            found = self.problems({**VALID, "source_plan": plan})
            self.assertEqual(len(found), 1, (plan, found))
            self.assertIn("source_plan", found[0])
            self.assertIn(message, found[0])

    def test_date_and_duplicate_phase_id(self):
        for date in ("2026-13-01", "16 Dec 2026", "2026-12-1", "20261216"):
            self.assertEqual(self.problems({**VALID, "updated": date}), [f"'updated' is {date!r}; write a date as YYYY-MM-DD"])
        self.data["phases"][1]["id"] = "P1"
        self.assertEqual(self.problems(), ["phase 2 (P1): the id 'P1' is already in use"])

    def test_all_problems_in_one_run(self):
        self.data["updated"] = "today"
        self.item()["note"] = "word " * 31
        self.item(1, 0)["source"] = ""
        self.assertEqual(len(self.problems()), 3)


class TestLoading(TrackerCase):
    def test_duplicate_key_is_refused(self):
        text = self.data_file.read_text(encoding="utf-8").replace('"status": "todo"', '"status": "todo", "status": "done"')
        self.data_file.write_text(text, encoding="utf-8")
        result = self.run_script("show")
        self.assertEqual(result.returncode, 1)
        self.assertIn("'status' is written twice", result.err)

    def test_unexpected_encoding(self):
        self.data_file.write_bytes(json.dumps(VALID).encode("utf-16"))
        result = self.run_script("show")
        self.assertEqual(result.returncode, 1)
        self.assertIn("UTF-8", result.err)
        self.assertEqual(len(result.err.strip().splitlines()), 1)

    def test_invalid_json_names_the_line(self):
        self.data_file.write_text('{\n  "project": "x",\n}\n', encoding="utf-8")
        result = self.run_script("show")
        self.assertEqual(result.returncode, 1)
        self.assertIn("line", result.err)

    def test_byte_order_mark_is_accepted(self):
        self.data_file.write_bytes(b"\xef\xbb\xbf" + json.dumps(VALID).encode("utf-8"))
        self.assertEqual(self.run_script("show").returncode, 0)


class TestShow(TrackerCase):
    def test_show_prints_counts(self):
        result = self.run_script("show")
        self.assertEqual(result.returncode, 0, result.err)
        self.assertEqual(result.out.splitlines(), [
            "Soil moisture (updated 2027-03-01; plan: docs/plan of the project.md)",
            "P1 Literature: complete; 2 of 2 done, 0 in progress, 0 to do",
            "P2 Experiments: in progress; 0 of 2 done, 1 in progress, 1 to do",
            "Overall: 2 of 4 items done, 1 in progress, 1 to do; 1 of 2 phases complete",
        ])

    def test_withdrawn_counts_and_states(self):
        self.data["phases"][0]["items"][1]["status"] = "withdrawn"
        self.data["phases"][1]["items"] = [{"name": "Dropped", "kind": "experiment", "status": "withdrawn", "source": "DEC-0002"}]
        self.write(self.data)
        self.assertEqual(self.run_script("show").out.splitlines()[1:], [
            "P1 Literature: complete; 1 of 1 done, 0 in progress, 0 to do, 1 withdrawn",
            "P2 Experiments: not started; 0 of 0 done, 0 in progress, 0 to do, 1 withdrawn",
            "Overall: 1 of 1 items done, 0 in progress, 0 to do, 2 withdrawn; 1 of 2 phases complete",
        ])

    def test_show_phase_prints_items(self):
        result = self.run_script("show", "--phase", "P2")
        self.assertEqual(result.returncode, 0, result.err)
        self.assertEqual(result.out.splitlines(), [
            "P2 Experiments: in progress; 0 of 2 done, 1 in progress, 1 to do",
            "- [in_progress] Baselines (experiment): 4 of 10 runs complete | source: research_lab/experiments/EXPERIMENT_REGISTER.md",
            "- [todo] Ablation study (experiment)",
        ])
        missing = self.run_script("show", "--phase", "P9")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("P1, P2", missing.err)

    def test_show_reads_a_tracker_with_content_problems(self):
        self.item()["note"] = "word " * 31
        self.item(0, 0)["source"] = ""
        self.write(self.data)
        self.assertEqual(self.run_script("show").returncode, 0)

    def test_show_refuses_data_it_cannot_count(self):
        self.item()["status"] = "completed"
        self.write(self.data)
        result = self.run_script("show")
        self.assertEqual(result.returncode, 1)
        self.assertIn("completed", result.err)
        self.assertEqual(result.out, "")

    def test_show_prints_any_script_on_an_old_code_page(self):
        self.data["project"] = "رطوبة التربة"
        self.write(self.data)
        result = self.run_script("show", env={"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
        self.assertEqual(result.returncode, 0, result.err)
        self.assertIn("رطوبة التربة", result.out)

    def test_show_writes_nothing(self):
        before = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*"))
        self.run_script("show")
        self.assertEqual(sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*")), before)


class TestFindingTheLab(TrackerCase):
    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as empty:
            result = self.run_script("show", "--project-root", empty)
            self.assertEqual(result.returncode, 2)
            self.assertIn("no research_lab/", result.err)
        self.assertEqual(self.run_script("draw").returncode, 2)
        self.data_file.unlink()
        for command in ("show",):
            result = self.run_script(command)
            self.assertEqual(result.returncode, 1)
            self.assertIn("this lab has no project tracker", result.err)

    def test_old_layout_is_refused(self):
        (self.root / "research_lab" / "02_findings_ledger").mkdir()  # legacy
        result = self.run_script("show")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.err.strip(), OLD_LAYOUT)

    def test_runs_from_a_folder_inside_the_project_and_with_a_root(self):
        self.assertEqual(self.run_script("show", cwd=self.folder).returncode, 0)
        with tempfile.TemporaryDirectory() as elsewhere:
            self.assertEqual(self.run_script("show", "--project-root", str(self.root), cwd=elsewhere).returncode, 0)


if __name__ == "__main__":
    unittest.main()
