#!/usr/bin/env python3
"""The project tracker of a lab: check its data, build its page and print its counts.

  project_tracker.py build [--project-root DIR] [--replace-unmarked]
  project_tracker.py check [--project-root DIR]
  project_tracker.py show  [--project-root DIR] [--phase ID]
  build | check | show --data FILE    in a chat with supplied files: this data file, with no lab folder
  build | check --records FILE ...    supplied records to compare with, such as an excerpt of the experiment register

The data is research_lab/planning/tracker/project_tracker.json, the only file a role edits. `build` writes
index.html from it, `check` reports every problem of the data and of the page, and `show` prints the counts.
With --data the page goes beside the data file, and no file that the data names is looked for.
Exit codes: 0 no problem; 1 a problem, or a refused build; 2 a usage error, no lab, or a lab in the 0.1 layout.
Standard library only; no network access; nothing is written under the plugin root.
"""

from __future__ import annotations

import argparse
import base64
import html
import importlib.util
import json
import os
import re
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path, PurePosixPath, PureWindowsPath

SKILL_ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS_SCRIPT = SKILL_ROOT.parent / "saving-artifacts" / "scripts" / "artifacts.py"
TRACKER_REL = "research_lab/planning/tracker"
DATA_NAME = "project_tracker.json"
PAGE_NAME = "index.html"
README_NAME = "README.md"
NOT_CHECKED = "not checked: whether the files that 'source' and 'source_plan' name exist, because no lab folder is here"

TEMPLATES = SKILL_ROOT / "templates"
PAGE_START = "<!DOCTYPE html>\n<!-- science-ultrapowers:project-tracker -->\n"
FONT_MARKER = "/* science-ultrapowers:font-faces */"
FONTS = (  # family, weight, file under templates/fonts/
    ("Chakra Petch", 500, "ChakraPetch-Medium-Latin.woff2"),
    ("Chakra Petch", 600, "ChakraPetch-SemiBold-Latin.woff2"),
    ("IBM Plex Sans", 400, "IBMPlexSans-Regular-Latin1.woff2"),
    ("IBM Plex Sans", 500, "IBMPlexSans-Medium-Latin1.woff2"),
)

STATUSES = ("done", "in_progress", "todo", "withdrawn")
NOTE_WORDS = 30
KIND_CHARACTERS = 24
# Field -> required. Every field except the two lists is text.
PROJECT_FIELDS = {"project": True, "updated": True, "source_plan": True, "phases": True}
PHASE_FIELDS = {"id": True, "name": True, "items": True, "period": False, "summary": False}
ITEM_FIELDS = {"name": True, "kind": True, "status": True, "note": False, "source": False}
LISTS = ("phases", "items")

REGISTER_REL = "research_lab/experiments/EXPERIMENT_REGISTER.md"
EXPERIMENT = re.compile(r"\bEXP-\d+\b")
NOT_FINISHED = ("planned", "feasibility", "registered", "running")  # register words for work that is not complete
# A named measure with its value, in either order: "F1 0.87", "accuracy: 91.5%", "0.87 F1". Counts of runs do not match.
_MEASURE = r"(?:f1|f-score|auroc|auprc|auc|accuracy|precision|recall|rmse|mae|mse|r2|r²|iou|dice|bleu|score|result)\b"
_VALUE = r"(?:\d+(?:[.,]\d+)?\s?%|\d*\.\d+|0,\d+)"
RESULT = re.compile(rf"\b{_MEASURE}(?:\s+score\b)?(?:\s+(?:of|is|at)\b|\s*[:=])?\s*{_VALUE}|(?<![\w.]){_VALUE}\s+{_MEASURE}", re.I)

DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
LAB_PATH = re.compile(r"(?<![\w-])research_lab/")
# Where a path can end in running text: not before a letter, a digit, a hyphen, a slash or a further ".md".
PATH_END = re.compile(r"(?<=\S)(?![\w/-]|\.\w)")
FILE_NAME_END = re.compile(r"\.\w{1,8}$")


class TrackerError(Exception):
    """A refusal that the command line prints as it is."""

    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


# --- the lab and its data ----------------------------------------------------------------------------


def load_artifacts():
    """The artifact archive's module, loaded by path, so every lab script finds the lab by one definition."""
    spec = importlib.util.spec_from_file_location("lab_artifacts_store", ARTIFACTS_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["lab_artifacts_store"] = module
    before = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
    except (OSError, SyntaxError, ImportError) as exc:
        raise TrackerError(f"cannot load {ARTIFACTS_SCRIPT}: {exc}", 2) from exc
    finally:
        sys.dont_write_bytecode = before
    return module


def find_root(project_root: Path | None) -> Path:
    """The folder that holds research_lab/."""
    artifacts = load_artifacts()
    if project_root is not None:
        lab = project_root.resolve() / "research_lab"
        if not lab.is_dir():
            raise TrackerError(f"no research_lab/ in {project_root}", 2)
    else:
        try:
            lab = artifacts.find_lab(Path.cwd())
        except artifacts.LabNotFound as exc:
            raise TrackerError(str(exc), 2) from exc
    if artifacts.is_old_layout(lab):
        raise TrackerError(artifacts.OLD_LAYOUT_MESSAGE, 2)
    return lab.parent


def _no_duplicates(pairs: list[tuple[str, object]]) -> dict:
    found: dict = {}
    for key, value in pairs:
        if key in found:
            raise TrackerError(f"{DATA_NAME}: the key {key!r} is written twice in one entry; keep one of them")
        found[key] = value
    return found


def load_data(path: Path) -> object:
    if not path.is_file():
        raise TrackerError(f"{path} does not exist")
    try:
        data = json.loads(path.read_bytes().decode("utf-8-sig"), object_pairs_hook=_no_duplicates)
    except UnicodeDecodeError as exc:
        raise TrackerError(f"{DATA_NAME} is not UTF-8 text; save it again as UTF-8") from exc
    except json.JSONDecodeError as exc:
        raise TrackerError(f"{DATA_NAME} is not valid JSON: {exc}") from exc
    except OSError as exc:
        raise TrackerError(f"cannot read {path}: {exc.strerror}") from exc
    try:
        json.dumps(data, ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError as exc:
        half = ascii(exc.object[exc.start:exc.end])
        raise TrackerError(f"{DATA_NAME} holds {half}, which is not a complete character; write it again") from exc
    return data


# --- the data rules ----------------------------------------------------------------------------------


def _field_problems(entry: object, fields: dict[str, bool], where: str) -> list[str]:
    """The problems of one entry's own fields. `where` is empty for the project itself."""
    prefix = f"{where}: " if where else ""
    if not isinstance(entry, dict):
        return [f"{prefix}must be an object" if where else "the data must be a JSON object"]
    problems = [f"{prefix}missing key {key!r}" for key, required in fields.items() if required and key not in entry]
    problems += [f"{prefix}unknown key {key!r}" for key in entry if key not in fields]
    for key, required in fields.items():
        if key not in entry:
            continue
        value = entry[key]
        if key in LISTS:
            if not isinstance(value, list):
                problems.append(f"{prefix}{key!r} must be a list")
        elif not isinstance(value, str):
            problems.append(f"{prefix}{key!r} must be text")
        elif required and not value.strip():
            problems.append(f"{prefix}{key!r} is empty")
    return problems


def _entries(entry: object, key: str) -> list:
    value = entry.get(key) if isinstance(entry, dict) else None
    return value if isinstance(value, list) else []


def _text(entry: object, key: str) -> str:
    value = entry.get(key) if isinstance(entry, dict) else None
    return value.strip() if isinstance(value, str) else ""


def _places(data: object):
    """Each phase and each item with its place in words: (place, phase, None) or (place, phase, item)."""
    for p, phase in enumerate(_entries(data, "phases"), start=1):
        phase_id = _text(phase, "id")
        where = f"phase {p} ({phase_id})" if phase_id else f"phase {p}"
        yield where, phase, None
        for i, item in enumerate(_entries(phase, "items"), start=1):
            name = _text(item, "name")
            yield f'{where}, item {i} ("{name}")' if name else f"{where}, item {i}", phase, item


def format_problems(data: object) -> list[str]:
    """What stops a count: wrong types, missing or unknown keys, an unknown status, no phase at all."""
    problems = _field_problems(data, PROJECT_FIELDS, "")
    if isinstance(data, dict) and data.get("phases") == []:
        problems.append("the tracker has no phase")
    for where, phase, item in _places(data):
        if item is None:
            problems += _field_problems(phase, PHASE_FIELDS, where)
            continue
        problems += _field_problems(item, ITEM_FIELDS, where)
        status = _text(item, "status")
        if status and item["status"] not in STATUSES:
            problems.append(f"{where}: the status is {item['status']!r}; the four words are {', '.join(STATUSES)}")
    return problems


def missing_paths(source: str, root: Path) -> list[str]:
    """Each research_lab/ path in a free-text source that names nothing on disk.

    People write a section, an anchor, a line number or a full stop after a path, and a file name can hold spaces,
    commas and a number sign. So every place where the path can end is tried, and one that exists is enough."""
    text = source.replace("\\", "/")
    starts = [match.start() for match in LAB_PATH.finditer(text)]
    missing = []
    for start, end in zip(starts, [*starts[1:], len(text)]):
        tail = text[start:end].split("\n", 1)[0]
        paths = [tail[:match.start()] for match in PATH_END.finditer(tail)]
        if not any(os.path.exists(root / path) for path in paths):
            missing.append(next((path for path in paths if FILE_NAME_END.search(path)), paths[0]))
    return missing


def _plan_problem(plan: str, root: Path | None) -> str | None:
    windows = PureWindowsPath(plan)
    if PurePosixPath(plan).is_absolute() or windows.drive or windows.root:
        return "must be a path from the project root"
    relative = os.path.normpath(plan.replace("\\", "/"))
    if relative.split(os.sep)[0] == os.pardir:
        return "names a file outside the project"
    if root is None:
        return None
    if not os.path.exists(root / relative):
        return f"names {plan}, which does not exist"
    if not os.path.isfile(root / relative):
        return f"names {plan}, which is not a file"
    return None


def open_experiments(records: str) -> dict[str, str]:
    """Experiment id -> register word, for each table row of a register whose status says the work is not complete."""
    found = {}
    for line in records.splitlines():
        cells = [cell.strip(" `*_").lower() for cell in line.split("|")[1:]] if line.lstrip().startswith("|") else []
        experiment = EXPERIMENT.search(cells[0].upper()) if cells else None
        status = next((cell for cell in cells[1:] if cell in NOT_FINISHED), None)
        if experiment and status:
            found[experiment.group()] = status
    return found


def lab_records(root: Path | None) -> list[Path]:
    """The records of a lab that the rules compare with: the experiment register, where the lab has one."""
    return [root / REGISTER_REL] if root is not None and (root / REGISTER_REL).is_file() else []


def read_records(files: Sequence[Path]) -> str:
    try:
        return "\n".join(path.read_bytes().decode("utf-8-sig", "replace") for path in files)
    except OSError as exc:
        raise TrackerError(f"cannot read the record {exc.filename}: {exc.strerror}") from exc


def _is_date(text: str) -> bool:
    try:
        return bool(DATE.fullmatch(text)) and bool(date.fromisoformat(text))
    except ValueError:
        return False


def content_problems(data: object, root: Path | None, records: str = "") -> list[str]:
    """What breaks a rule of the tracker. A field that format_problems refuses is passed over here, so the two lists
    together name every problem once. Without a root there is no lab folder, and no named file is looked for.
    `records` is the text of the experiment register, or of the records supplied in a chat."""
    problems = []
    unfinished = open_experiments(records)
    updated, plan = _text(data, "updated"), _text(data, "source_plan")
    if updated and not _is_date(updated):
        problems.append(f"'updated' is {updated!r}; write a date as YYYY-MM-DD")
    problem = _plan_problem(plan, root) if plan else None
    if problem:
        problems.append(f"'source_plan' {problem}")
    ids = set()
    for where, phase, item in _places(data):
        if item is None:
            phase_id = _text(phase, "id")
            if phase_id and phase_id in ids:
                problems.append(f"{where}: the id {phase_id!r} is already in use")
            ids.add(phase_id)
            problems += _result_problem(where, "summary", _text(phase, "summary"))
            continue
        kind, status, source = _text(item, "kind"), _text(item, "status"), _text(item, "source")
        if len(kind) > KIND_CHARACTERS:
            problems.append(f"{where}: the kind has {len(kind)} characters; the limit is {KIND_CHARACTERS}")
        words = len(_text(item, "note").split())
        if words > NOTE_WORDS:
            problems.append(f"{where}: the note has {words} words; the limit is {NOTE_WORDS}")
        problems += _result_problem(where, "note", _text(item, "note"))
        if status == "done" and kind.lower().startswith("experiment"):  # the protocol of an experiment is done earlier
            problems += [f"{where}: the status is done, but the experiment register says {unfinished[experiment]} for {experiment}"
                         for experiment in EXPERIMENT.findall(source) if experiment in unfinished]
        if status in STATUSES and status != "todo" and not source and isinstance(item.get("source", ""), str):
            problems.append(f"{where}: the status is {status}, but 'source' names no lab record")
        if root is not None:
            problems += [f"{where}: the source names {path}, which does not exist" for path in missing_paths(source, root)]
    return problems


def _result_problem(where: str, field: str, text: str) -> list[str]:
    result = RESULT.search(text)
    return [f'{where}: the {field} holds a result ("{result.group().strip()}"); the tracker holds progress only'] if result else []


# --- the counts --------------------------------------------------------------------------------------


def tally(items: list[dict]) -> dict[str, int]:
    """The number of items with each status. `total` leaves withdrawn items out."""
    counts = {status: sum(item["status"] == status for item in items) for status in STATUSES}
    counts["total"] = len(items) - counts["withdrawn"]
    return counts


def phase_state(counts: dict[str, int]) -> str:
    if counts["total"] and counts["done"] == counts["total"]:
        return "complete"
    return "in progress" if counts["done"] + counts["in_progress"] else "not started"


def _count_text(counts: dict[str, int], noun: str) -> str:
    dropped = f", {counts['withdrawn']} withdrawn" if counts["withdrawn"] else ""
    return (f"{counts['done']} of {counts['total']} {noun}, {counts['in_progress']} in progress, "
            f"{counts['todo']} to do{dropped}")


def phase_line(phase: dict) -> str:
    counts = tally(phase["items"])
    return f"{phase['id']} {phase['name']}: {phase_state(counts)}; {_count_text(counts, 'done')}"


def count_lines(data: dict) -> list[str]:
    phases = data["phases"]
    complete = sum(phase_state(tally(phase["items"])) == "complete" for phase in phases)
    every = tally([item for phase in phases for item in phase["items"]])
    return [
        f"{data['project']} (updated {data['updated']}; plan: {data['source_plan']})",
        *map(phase_line, phases),
        f"Overall: {_count_text(every, 'items done')}; {complete} of {len(phases)} phases complete",
    ]


def item_lines(phase: dict) -> list[str]:
    lines = [phase_line(phase)]
    for item in phase["items"]:
        note = " ".join(item.get("note", "").split())
        source = " ".join(item.get("source", "").split())
        lines.append(f"- [{item['status']}] {item['name']} ({item['kind']})"
                     + (f": {note}" if note else "") + (f" | source: {source}" if source else ""))
    return lines


# --- the page ----------------------------------------------------------------------------------------


def _template(name: str) -> bytes:
    try:
        return (TEMPLATES / name).read_bytes()
    except OSError as exc:
        raise TrackerError(f"the plugin installation is damaged: cannot read templates/{name}; install it again") from exc


def font_faces() -> str:
    return "".join(
        f'@font-face{{font-family:"{family}";font-style:normal;font-weight:{weight};'
        f'src:url(data:font/woff2;base64,{base64.b64encode(_template("fonts/" + name)).decode("ascii")}) format("woff2")}}\n'
        for family, weight, name in FONTS
    )


def compose(data: dict) -> str:
    """The page: the template with the title, the font faces and the data put in.

    The template is cut at its own marks, in order, and no text that was put in is read again. So no project name and
    no note can look like a mark."""
    template = _template(PAGE_NAME).decode("utf-8").replace("\r\n", "\n")
    if not template.startswith(PAGE_START):
        raise TrackerError("the plugin installation is damaged: templates/index.html has no tracker mark; install it again")
    title = html.escape(" ".join(data["project"].split()))
    block = json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    page, rest = "", template
    for opening, value, closing in (
        ("<title>", title, "</title>"),
        (FONT_MARKER + "\n", font_faces(), ""),
        ('<script type="application/json" id="tracker-data">\n', block, "\n</script>"),
    ):
        before, _, after = rest.partition(opening)
        if template.count(opening) != 1 or closing not in after:
            raise TrackerError(f"the plugin installation is damaged: templates/index.html needs one {opening.strip()}; "
                               "install it again")
        page += before + ("" if opening.startswith(FONT_MARKER) else opening) + value
        rest = after[after.index(closing):]
    return page + rest


def page_text(page: Path) -> str | None:
    """The page on disk with LF line ends, or None when there is none."""
    if not page.is_file():
        return None
    return page.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")


def page_problems(page: Path, expected: str | None) -> list[str]:
    """`expected` is the page that build would write now; None when the data cannot be built."""
    text = page_text(page)
    if text is None:
        return [f"{PAGE_NAME} does not exist; run build"]
    if not text.startswith(PAGE_START):
        return [f"{PAGE_NAME} was not built by this script: the tracker is not adopted. With the researcher's agreement, "
                "run build --replace-unmarked"]
    if expected is not None and text != expected:
        return [f"{PAGE_NAME} differs from {DATA_NAME} or from the current template; run build"]
    return []


def _write(path: Path, content: bytes) -> None:
    """Write through a file beside the target, so a failed write leaves the old file."""
    beside = path.with_name(path.name + ".tmp")
    try:
        beside.write_bytes(content)
        os.replace(beside, path)
    except OSError as exc:
        beside.unlink(missing_ok=True)
        raise TrackerError(f"cannot write {path}: {exc.strerror}") from exc


# --- the commands ------------------------------------------------------------------------------------


def _refuse(problems: list[str]) -> None:
    if problems:
        raise TrackerError("\n".join(problems))


def build(data_file: Path, root: Path | None, records: str, replace_unmarked: bool) -> list[str]:
    folder = data_file.parent
    data = load_data(data_file)
    problems = format_problems(data) + content_problems(data, root, records)
    if problems:
        raise TrackerError("\n".join([*problems, "nothing was written"]))
    text = page_text(folder / PAGE_NAME)
    if text is not None and not text.startswith(PAGE_START) and not replace_unmarked:
        raise TrackerError(f"{PAGE_NAME} was not built by this script, so nothing was written. With the researcher's "
                           "agreement, run build --replace-unmarked to replace it")
    page, readme = compose(data), _template(README_NAME)
    _write(folder / PAGE_NAME, page.encode("utf-8"))
    if root is None:
        return [*count_lines(data), NOT_CHECKED, f"wrote {folder / PAGE_NAME}"]
    if not (folder / README_NAME).exists():
        _write(folder / README_NAME, readme)
    return [*count_lines(data), f"wrote {TRACKER_REL}/{PAGE_NAME}"]


def check(data_file: Path, root: Path | None, records: str) -> list[str]:
    data = load_data(data_file)
    broken = format_problems(data)
    expected = None if broken else compose(data)
    _refuse(broken + content_problems(data, root, records) + page_problems(data_file.parent / PAGE_NAME, expected))
    return ["the project tracker has no problem"] + ([NOT_CHECKED] if root is None else [])


def show(data_file: Path, phase_id: str | None) -> list[str]:
    data = load_data(data_file)
    _refuse(format_problems(data))
    if phase_id is None:
        return count_lines(data)
    for phase in data["phases"]:
        if phase["id"] == phase_id:
            return item_lines(phase)
    raise TrackerError(f"no phase {phase_id!r}; the phases are {', '.join(p['id'] for p in data['phases'])}", 2)


def parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="project_tracker.py", description="The project tracker of a research lab.")
    commands = parser.add_subparsers(dest="command", required=True)
    build_parser = commands.add_parser("build", help="write index.html from the data")
    build_parser.add_argument("--replace-unmarked", action="store_true",
                              help="replace a page that this script did not build; only with the researcher's agreement")
    check_parser = commands.add_parser("check", help="report every problem of the data and of the page; write nothing")
    for command in (build_parser, check_parser):
        command.add_argument("--records", type=Path, nargs="+", metavar="FILE", default=[],
                             help="supplied records to compare with, such as an excerpt of the experiment register")
    show_parser = commands.add_parser("show", help="print the counts of each phase, or the items of one phase")
    show_parser.add_argument("--phase", metavar="ID", help="print the items of this phase")
    for command in commands.choices.values():
        place = command.add_mutually_exclusive_group()
        place.add_argument("--project-root", type=Path, help="the folder that holds research_lab/ (default: found from here)")
        place.add_argument("--data", type=Path, metavar="FILE", help="a supplied data file, in a chat with no lab folder")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    args = parse_args(argv)
    try:
        root = None if args.data else find_root(args.project_root)
        data_file = args.data.resolve() if args.data else root / TRACKER_REL / DATA_NAME
        if root is not None and not data_file.is_file():
            raise TrackerError(f"this lab has no project tracker: {TRACKER_REL}/{DATA_NAME} does not exist")
        if args.command == "show":
            lines = show(data_file, args.phase)
        else:
            records = read_records([*lab_records(root), *args.records])
            lines = (build(data_file, root, records, args.replace_unmarked) if args.command == "build"
                     else check(data_file, root, records))
    except TrackerError as exc:
        print(exc, file=sys.stderr)
        return exc.code
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
