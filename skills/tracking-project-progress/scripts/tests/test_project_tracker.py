"""project_tracker.py: the data rules, the counts and the commands show, build and check."""

import base64
import copy
import hashlib
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "project_tracker.py"
SKILL = SCRIPT.parents[1]
TEMPLATES = SKILL / "templates"
TRACKER = "research_lab/planning/tracker"
MARK = "<!-- science-ultrapowers:project-tracker -->"
BLOCK = re.compile(r'<script type="application/json" id="tracker-data">\n(.*?)\n</script>', re.S)
FACES = re.compile(r"(?:@font-face\{[^}]*\}\n?)+")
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
    "research_lab/reviews/report, final.md",
    "research_lab/reviews/issue #3.md",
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
        return module.format_problems(data) + module.content_problems(data, self.root, module.read_records(module.lab_records(self.root)))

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

    def test_a_result_in_a_note_or_a_summary_is_refused(self):
        for text, found in (
            ("10 of 10 runs complete. The researcher reports F1 0.87.", "F1 0.87"),
            ("best F1 score of 0.87 so far", "F1 score of 0.87"),
            ("accuracy: 91.5%", "accuracy: 91.5%"),
            ("0.87 F1 on the last run", "0.87 F1"),
            ("RMSE = 1.2 after tuning", "RMSE = 1.2"),
            ("the best result is .91", "result is .91"),
        ):
            self.item()["note"] = text
            self.assertEqual(self.problems(), [f'phase 2 (P2), item 2 ("Ablation study"): the note holds a result ("{found}"); '
                                               "the tracker holds progress only"], text)
        self.item()["note"] = ""
        self.data["phases"][1]["summary"] = "The method reaches an F1 of 0.87."
        self.assertEqual(self.problems(), ['phase 2 (P2): the summary holds a result ("F1 of 0.87"); '
                                           "the tracker holds progress only"])

    def test_progress_in_a_note_is_not_a_result(self):
        for text in ("4 of 10 runs complete", "60% of the papers screened", "section 3.2 drafted", "plugin 0.4.1 in use",
                     "3 of 5 runs at dropout 0.1", "F1 scores of 10 runs checked", "results section, 2 of 4 tables",
                     "18 papers recorded, 2026-12-16", "error in 2 runs, repeated"):
            self.item()["note"] = text
            self.assertEqual(self.problems(), [], text)

    def test_done_against_the_experiment_register(self):
        register = self.root / "research_lab/experiments/EXPERIMENT_REGISTER.md"
        register.write_text("# Experiment register\n\n| EXP-id (experiment) | Seeds | Status |\n|---|---|---|\n"
                            "| EXP-0003 baselines | 15 | completed |\n| EXP-0004 | 9 of 10 | running |\n"
                            "| EXP-0005 | 0 | `planned` |\n", encoding="utf-8")
        item = self.item()
        item["status"] = "done"
        for exp, status in (("EXP-0004", "running"), ("EXP-0005", "planned")):
            item["source"] = f"research_lab/experiments/EXPERIMENT_REGISTER.md, {exp} and the researcher's update"
            self.assertEqual(self.problems(), [f'phase 2 (P2), item 2 ("Ablation study"): the status is done, but the '
                                               f"experiment register says {status} for {exp}"])
        for source in ("EXP-0003", "EXP-0009", "EXP-00041"):
            item["source"] = source
            self.assertEqual(self.problems(), [], source)
        item["status"], item["source"] = "in_progress", "EXP-0004"
        self.assertEqual(self.problems(), [])
        item["status"], item["kind"], item["name"] = "done", "writing", "Protocol of the proposed method"
        self.assertEqual(self.problems(), [], "a protocol is done before its experiment runs")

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
            f"{log}، DEC-0007",
            f"{log}。",
            f"is it {log}?",
            f"{log}:12:3",
            f"{log}:12\u201314",
            "research_lab/reviews/report, final.md",
            "research_lab/reviews/report, final.md; DEC-0007",
            "research_lab/reviews/issue #3.md",
            "research_lab/reviews/",
        ):
            self.item()["source"] = source
            self.assertEqual(self.problems(), [], source)

    def test_a_missing_file_is_not_hidden_by_its_folder_or_a_similar_name(self):
        for source, named in (
            ("research_lab/reviews/my missing.md", "research_lab/reviews/my missing.md"),
            ("research_lab/reviews/none.md, section 2", "research_lab/reviews/none.md"),
            ("research_lab/decisions/DECISION_LOG.md.bak", "research_lab/decisions/DECISION_LOG.md.bak"),
            ("research_lab/decisions/DECISION_LOG.mdx", "research_lab/decisions/DECISION_LOG.mdx"),
            ("research_lab/reviews/\u062a\u0642\u0631\u064a\u0631.md", "research_lab/reviews/\u062a\u0642\u0631\u064a\u0631.md"),
            ("research_lab/none/", "research_lab/none/"),
        ):
            self.item()["source"] = source
            self.assertEqual(self.problems(), [
                f'phase 2 (P2), item 2 ("Ablation study"): the source names {named}, which does not exist'], source)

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
        self.item(0, 0)["staus"] = "done"
        self.data["phases"][0]["items"].append("not an item")
        self.assertEqual(len(self.problems()), 5)
        self.write(self.data)
        for command in ("build", "check"):
            lines = self.run_script(command).err.splitlines()
            for word in ("'staus'", "must be an object", "31 words", "names no lab record", "'updated'"):
                self.assertEqual(sum(word in line for line in lines), 1, (command, word, lines))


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

    def test_half_a_character_is_refused(self):
        text = self.data_file.read_text(encoding="utf-8").replace('"Ablation study"', '"Ablation \\ud83d study"')
        self.data_file.write_text(text, encoding="utf-8")
        for command in ("show", "build", "check"):
            result = self.run_script(command)
            self.assertEqual(result.returncode, 1, command)
            self.assertIn("not a complete character", result.err)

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

    def test_build_prints_any_script_on_an_old_code_page(self):
        self.data["project"] = "رطوبة التربة"
        self.item()["note"] = "→ 土壤 ✓"
        self.write(self.data)
        result = self.run_script("build", env={"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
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
        for command in ("show", "build", "check"):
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


class PageCase(TrackerCase):
    def setUp(self):
        super().setUp()
        self.page = self.folder / "index.html"

    def build(self, *args):
        result = self.run_script("build", *args)
        self.assertEqual(result.returncode, 0, result.err)
        return self.page.read_bytes().decode("utf-8")

    def assert_check_fails(self, *words):
        result = self.run_script("check")
        self.assertEqual(result.returncode, 1, result.out)
        for word in words:
            self.assertIn(word, result.err)


class TestBuild(PageCase):
    def test_build_writes_three_files(self):
        result = self.run_script("build")
        self.assertEqual(result.returncode, 0, result.err)
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["README.md", "index.html", "project_tracker.json"])
        lines = result.out.splitlines()
        self.assertIn("Overall: 2 of 4 items done, 1 in progress, 1 to do; 1 of 2 phases complete", lines)
        self.assertEqual(lines[-1], f"wrote {TRACKER}/index.html")
        self.assertIn("Published page: none", (self.folder / "README.md").read_text(encoding="utf-8"))

    def test_page_is_template_plus_fonts_title_and_data(self):
        page = self.build()
        template = (TEMPLATES / "index.html").read_text(encoding="utf-8")
        self.assertIn("<title>Soil moisture</title>", page)
        page = BLOCK.sub("DATA", FACES.sub("/* science-ultrapowers:font-faces */\n", page, count=1), count=1)
        self.assertEqual(page.replace("<title>Soil moisture</title>", "<title>Project tracker</title>"),
                         BLOCK.sub("DATA", template, count=1))

    def test_fonts_are_the_shipped_files(self):
        page = self.build()
        shipped = {hashlib.sha256(p.read_bytes()).hexdigest() for p in (TEMPLATES / "fonts").glob("*.woff2")}
        listed = set(re.findall(r"`([0-9a-f]{64})`", (TEMPLATES / "fonts" / "SOURCES.md").read_text(encoding="utf-8")))
        self.assertEqual(shipped, listed)
        self.assertEqual(len(shipped), 4)
        faces = re.findall(r'@font-face\{font-family:"([^"]+)";font-style:normal;font-weight:(\d+);'
                           r'src:url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\) format\("woff2"\)\}', page)
        self.assertEqual([(family, weight) for family, weight, _ in faces],
                         [("Chakra Petch", "500"), ("Chakra Petch", "600"), ("IBM Plex Sans", "400"), ("IBM Plex Sans", "500")])
        rows = re.findall(r"^\| `[^`]+` \| ([^|]+) \| (\d+) \|.*`([0-9a-f]{64})` \|$",
                          (TEMPLATES / "fonts" / "SOURCES.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(sorted((family, weight, hashlib.sha256(base64.b64decode(data)).hexdigest())
                                for family, weight, data in faces), sorted(rows))

    def test_page_makes_no_remote_call(self):
        page = self.build()
        for pattern in (r"<link\b", r"\ssrc\s*=", r"@import", r"url\(\s*[\"']?https?:", r"\bfetch\("):
            self.assertIsNone(re.search(pattern, page, re.I), pattern)

    def test_data_survives_and_cannot_close_its_block(self):
        self.item()["note"] = "</script><b>x</b> <!-- & \u2028 ته"
        self.write(self.data)
        page = self.build()
        block = BLOCK.search(page).group(1)
        self.assertNotIn("<", block)
        self.assertEqual(json.loads(block), self.data)
        self.assertEqual(page.count("</script>"), 2)

    def test_backslash_and_group_reference_in_the_name(self):
        name = r"C:\1 \g<0> {{NAME}} & /* science-ultrapowers:font-faces */ study"
        self.data["project"] = name
        self.write(self.data)
        page = self.build()
        self.assertIn(f"<title>{html.escape(name)}</title>", page)
        self.assertEqual(json.loads(BLOCK.search(page).group(1))["project"], name)
        self.assertEqual(self.run_script("check").returncode, 0)

    def test_second_build_changes_no_byte(self):
        self.build()
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        self.assertNotIn(b"\r", before["index.html"])
        self.build()
        self.assertEqual({p.name: p.read_bytes() for p in self.folder.iterdir()}, before)

    def test_refused_build_leaves_the_old_page(self):
        self.build()
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        self.item()["note"] = "word " * 31
        self.write(self.data)
        result = self.run_script("build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("the note has 31 words", result.err)
        self.assertIn("nothing was written", result.err)
        self.assertEqual(self.page.read_bytes(), before["index.html"])
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), sorted(before))

    def test_unmarked_page_needs_the_flag(self):
        self.page.write_text("<!DOCTYPE html>\n<title>by hand</title>\n", encoding="utf-8")
        result = self.run_script("build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("--replace-unmarked", result.err)
        self.assertIn("by hand", self.page.read_text(encoding="utf-8"))
        self.assertFalse((self.folder / "README.md").exists())
        self.assertIn(MARK, self.build("--replace-unmarked"))

    def test_a_mark_further_down_does_not_count(self):
        self.page.write_text(f"<!DOCTYPE html>\n<p>by hand</p>\n{MARK}\n", encoding="utf-8")
        self.assertEqual(self.run_script("build").returncode, 1)

    def test_existing_readme_is_kept(self):
        readme = self.folder / "README.md"
        readme.write_bytes(b"mine\r\n")
        self.build()
        self.assertEqual(readme.read_bytes(), b"mine\r\n")

    def test_a_failed_write_leaves_no_file_behind(self):
        self.page.mkdir()
        result = self.run_script("build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot write", result.err)
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["index.html", "project_tracker.json"])

    def test_page_is_under_300_kb(self):
        self.assertLess(len(self.build().encode("utf-8")), 300_000)

    def test_template_example_is_valid(self):
        template = (TEMPLATES / "index.html").read_text(encoding="utf-8")
        self.assertEqual(load_module().format_problems(json.loads(BLOCK.search(template).group(1))), [])


class TestCheck(PageCase):
    def test_check_passes_after_build(self):
        self.build()
        result = self.run_script("check")
        self.assertEqual(result.returncode, 0, result.err)
        self.assertEqual(result.out.strip(), "the project tracker has no problem")

    def test_check_finds_each_stale_page(self):
        self.assert_check_fails("index.html does not exist", "build")
        page = self.build()
        self.item()["status"] = "in_progress"
        self.item()["source"] = "EXP-0002"
        self.write(self.data)
        self.assert_check_fails("differs from", "build")
        self.build()
        self.page.write_bytes(self.page.read_bytes().replace(b"</footer>", b"x</footer>"))
        self.assert_check_fails("differs from", "build")
        self.assertNotIn("x</footer>", page)

    def test_check_reports_the_data_and_the_page_together(self):
        self.item()["note"] = "word " * 31
        self.write(self.data)
        self.assert_check_fails("the note has 31 words", "index.html does not exist")

    def test_check_names_a_tracker_that_is_not_adopted(self):
        self.page.write_text("<!DOCTYPE html>\n<title>by hand</title>\n", encoding="utf-8")
        self.assert_check_fails("not adopted")

    def test_check_accepts_crlf(self):
        self.build()
        self.page.write_bytes(self.page.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.run_script("check").returncode, 0)

    def test_check_reads_a_damaged_page(self):
        self.build()
        self.page.write_bytes(self.page.read_bytes()[:5000] + b"\xff\xfe")
        self.assert_check_fails("differs from")


class TestDataFileWithoutALab(PageCase):
    """A chat holds the files the researcher supplied and no research_lab/ folder."""

    NOT_CHECKED = "not checked: whether the files that 'source' and 'source_plan' name exist"

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.chat = Path(folder.name).resolve()
        self.supplied = self.chat / "project_tracker (2).json"
        self.supplied.write_bytes(self.data_file.read_bytes())

    def run_chat(self, command, *args):
        return self.run_script(command, "--data", str(self.supplied), *args, cwd=self.chat)

    def test_build_writes_the_same_page_as_a_lab(self):
        result = self.run_chat("build")
        self.assertEqual(result.returncode, 0, result.err)
        self.assertEqual(sorted(p.name for p in self.chat.iterdir()), ["index.html", self.supplied.name])
        self.assertIn(self.NOT_CHECKED, result.out)
        self.assertIn(f"wrote {self.chat / 'index.html'}", result.out)
        self.assertEqual((self.chat / "index.html").read_text(encoding="utf-8"), self.build())

    def test_check_and_show(self):
        self.run_chat("build")
        result = self.run_chat("check")
        self.assertEqual(result.returncode, 0, result.err)
        self.assertIn(self.NOT_CHECKED, result.out)
        self.assertIn("Overall: 2 of 4 items done", self.run_chat("show").out)
        self.supplied.write_text(self.supplied.read_text(encoding="utf-8").replace("4 of 10", "5 of 10"), encoding="utf-8")
        result = self.run_chat("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("run build", result.err)

    def test_the_other_rules_still_hold(self):
        self.data["source_plan"] = "../plan.md"
        self.item()["status"] = "done"
        self.item()["note"] = "word " * 31
        self.supplied.write_text(json.dumps(self.data), encoding="utf-8")
        result = self.run_chat("build")
        self.assertEqual(result.returncode, 1)
        for word in ("outside the project", "names no lab record", "31 words"):
            self.assertIn(word, result.err)
        self.assertFalse((self.chat / "index.html").exists())

    def test_supplied_records_are_compared(self):
        self.item(1, 0)["status"] = "done"
        self.item(1, 0)["source"] = "research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0004"
        self.supplied.write_text(json.dumps(self.data), encoding="utf-8")
        excerpt = self.chat / "register excerpt.md"
        excerpt.write_text("| EXP-id | Seeds | Status |\n|---|---|---|\n| EXP-0004 proposed | 9 of 10 | running |\n", encoding="utf-8")
        self.assertEqual(self.run_chat("build").returncode, 0)
        for command in ("build", "check"):
            result = self.run_chat(command, "--records", str(excerpt))
            self.assertEqual(result.returncode, 1, command)
            self.assertIn("the experiment register says running for EXP-0004", result.err)
        result = self.run_chat("build", "--records", str(self.chat / "none.md"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("none.md", result.err)

    def test_a_page_of_another_origin_is_kept(self):
        (self.chat / "index.html").write_text("<!DOCTYPE html>by hand", encoding="utf-8")
        self.assertEqual(self.run_chat("build").returncode, 1)
        self.assertEqual((self.chat / "index.html").read_text(encoding="utf-8"), "<!DOCTYPE html>by hand")

    def test_a_missing_file_and_two_places_at_once(self):
        result = self.run_script("show", "--data", str(self.chat / "none.json"), cwd=self.chat)
        self.assertEqual(result.returncode, 1)
        self.assertIn("none.json does not exist", result.err)
        self.assertNotIn("this lab", result.err)
        self.assertEqual(self.run_chat("show", "--project-root", str(self.root)).returncode, 2)


class TestInstallation(PageCase):
    def copied_plugin(self):
        plugin = self.root / "plugin" / "skills"
        ignore = shutil.ignore_patterns("tests", "__pycache__")
        for name in ("tracking-project-progress", "saving-artifacts"):
            shutil.copytree(SKILL.parent / name, plugin / name, ignore=ignore)
        return plugin

    def test_damaged_installation(self):
        for rel, change, word in (
            ("index.html", lambda p: p.write_text(p.read_text(encoding="utf-8").replace(
                "/* science-ultrapowers:font-faces */", ""), encoding="utf-8"), "font-faces"),
            ("index.html", lambda p: p.unlink(), "index.html"),
            ("fonts/IBMPlexSans-Medium-Latin1.woff2", lambda p: p.unlink(), "IBMPlexSans-Medium-Latin1.woff2"),
            ("README.md", lambda p: p.unlink(), "README.md"),
        ):
            plugin = self.copied_plugin()
            change(plugin / "tracking-project-progress" / "templates" / rel)
            result = self.run_script("build", script=plugin / "tracking-project-progress" / "scripts" / SCRIPT.name)
            self.assertEqual(result.returncode, 1, rel)
            self.assertIn(word, result.err)
            self.assertFalse(self.page.exists(), rel)
            if rel != "README.md":  # check does not read the guide
                result = self.run_script("check", script=plugin / "tracking-project-progress" / "scripts" / SCRIPT.name)
                self.assertEqual(result.returncode, 1, rel)
                self.assertIn(word, result.err)
            shutil.rmtree(plugin)

    def test_check_finds_a_page_of_an_older_template(self):
        self.build()
        plugin = self.copied_plugin()
        template = plugin / "tracking-project-progress" / "templates" / "index.html"
        template.write_bytes(template.read_bytes().replace(b"max-width:860px", b"max-width:870px"))
        result = self.run_script("check", script=plugin / "tracking-project-progress" / "scripts" / SCRIPT.name)
        self.assertEqual(result.returncode, 1)
        self.assertIn("run build", result.err)

    def test_nothing_is_written_under_the_plugin_root(self):
        plugin = self.copied_plugin()
        listing = lambda: {p.relative_to(plugin).as_posix(): p.stat().st_mtime_ns for p in plugin.rglob("*") if p.is_file()}
        before = listing()
        script = plugin / "tracking-project-progress" / "scripts" / SCRIPT.name
        for args in (["build"], ["check"], ["show"]):
            # Without -B, so that bytecode of a loaded script would show.
            result = subprocess.run([sys.executable, str(script), *args], cwd=self.root, capture_output=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(listing(), before)


if __name__ == "__main__":
    unittest.main()
