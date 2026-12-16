import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
NAME = "science-ultrapowers"
CLOUD_SKILL = "running-a-lab-in-chat"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def python(*args, cwd=ROOT, check_bytecode=False, **kwargs):
    flags = [] if check_bytecode else ["-B"]
    if check_bytecode:
        kwargs["env"] = {key: value for key, value in os.environ.items() if key != "PYTHONDONTWRITEBYTECODE"}
    return subprocess.run(
        [sys.executable, *flags, *map(str, args)], cwd=cwd,
        check=True, capture_output=True, text=True, encoding="utf-8", **kwargs,
    ).stdout


class Distributions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(prefix="science packages ")
        cls.addClassCleanup(temp.cleanup)
        cls.work = Path(temp.name).resolve()
        cls.release = cls.work / "release"
        python(ROOT / "scripts/build-distributions.py", cls.release)
        cls.market = cls.release / "marketplaces"
        cls.local = cls.market / "plugins" / NAME
        cls.cloud = cls.market / "chatgpt/plugins" / NAME
        cls.version = read_json(ROOT / ".claude-plugin/plugin.json")["version"]

    def test_marketplace_targets_and_zip_containment(self):
        claude_manifest = read_json(ROOT / ".claude-plugin/plugin.json")
        icon = (ROOT / claude_manifest["icon"]).read_bytes()
        for market, package in ((self.market, self.local), (self.market / "chatgpt", self.cloud)):
            entries = read_json(market / ".agents/plugins/marketplace.json")["plugins"]
            self.assertEqual([entry["name"] for entry in entries], [NAME])
            self.assertEqual((market / entries[0]["source"]["path"]).resolve(), package)
            if package == self.local:
                manifest = read_json(package / ".codex-plugin/plugin.json")
                self.assertFalse((package / "plugin.json").exists())
                self.assertEqual(manifest["hooks"], "./hooks/hooks.json")
                interface = manifest["interface"]
            else:
                manifest = read_json(package / "plugin.json")
                interface = manifest["extensions"]["com.openai"]["interface"]
            self.assertEqual((manifest["name"], manifest["version"]), (NAME, self.version))
            for key in ("logo", "composerIcon"):
                self.assertEqual((package / interface[key]).read_bytes(), icon)

        for host in ("claude", "chatgpt"):
            filename = self.release / f"{NAME}-{host}-{self.version}.zip"
            with ZipFile(filename) as archive:
                names = archive.namelist()
                self.assertIsNone(archive.testzip())
                self.assertIn("LICENSE", names)
                self.assertIn(f"skills/{CLOUD_SKILL}/SKILL.md", names)
                self.assertFalse(any(Path(name).is_absolute() or ".." in Path(name).parts for name in names))
                self.assertFalse(any(set(Path(name).parts) & {"tests", ".git", ".env", "__pycache__"} for name in names))
                self.assertFalse(any(name.endswith("marketplace.json") for name in names))
                if host == "claude":
                    self.assertIn("hooks/hooks.json", names)
                    self.assertEqual(archive.getinfo("hooks/run-hook.cmd").external_attr >> 16, 0o100755)
                    self.assertIn(".claude-plugin/plugin.json", names)
                    self.assertIn("agents/academic-supervisor.md", names)
                    packaged_manifest = json.loads(archive.read(".claude-plugin/plugin.json"))
                    self.assertEqual(archive.read(packaged_manifest["icon"].removeprefix("./")), icon)
                else:
                    self.assertIn("plugin.json", names)
                    packaged_manifest = json.loads(archive.read("plugin.json"))
                    packaged_interface = packaged_manifest["extensions"]["com.openai"]["interface"]
                    for key in ("logo", "composerIcon"):
                        self.assertEqual(archive.read(packaged_interface[key].removeprefix("./")), icon)
                    self.assertFalse(any(name.startswith(("hooks/", "agents/", ".claude-plugin/", ".codex-plugin/")) for name in names))
                    self.assertEqual([name for name in names if Path(name).suffix in {".py", ".sh", ".mjs", ".cmd"}],
                                     ["skills/tracking-project-progress/scripts/project_tracker.py"])

    def test_every_package_builds_a_project_tracker(self):
        """The tracker script runs from each package: in a lab (Claude, Codex) and on a supplied file (all three)."""
        template = (ROOT / "skills/tracking-project-progress/templates/index.html").read_text(encoding="utf-8")
        example = template.split('id="tracker-data">\n', 1)[1].split("\n</script>", 1)[0]
        with ZipFile(self.release / f"{NAME}-chatgpt-{self.version}.zip") as archive:
            archive.extractall(self.work / "chatgpt unpacked")
        packages = {"claude": self.release / "claude", "codex": self.local, "chatgpt": self.work / "chatgpt unpacked"}
        pages = {}
        for host, package in packages.items():
            skill = package / "skills/tracking-project-progress"
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual("${CLAUDE_PLUGIN_ROOT}" in text, host == "claude", host)
            self.assertIn("## In a chat with supplied files", text)
            self.assertEqual(len(list((skill / "templates/fonts").glob("*.woff2"))), 4)
            folder = self.work / f"tracker {host}"
            folder.mkdir()
            data = folder / "project_tracker.json"
            data.write_text(example, encoding="utf-8")
            for command in ("build", "check"):
                python(skill / "scripts/project_tracker.py", command, "--data", data)
            pages[host] = (folder / "index.html").read_bytes()
            if host == "chatgpt":
                continue
            for rel in ("project/PROJECT_BRIEF.md", "decisions/DECISION_LOG.md", "literature/SOURCES.csv",
                        "experiments/EXPERIMENT_REGISTER.md", "planning/WORK_PLAN.md"):
                record = folder / "research_lab" / rel
                record.parent.mkdir(parents=True, exist_ok=True)
                record.write_text("x\n", encoding="utf-8")
            tracker = folder / "research_lab/planning/tracker"
            tracker.mkdir()
            shutil.copyfile(data, tracker / data.name)
            for command in ("build", "check"):
                python(skill / "scripts/project_tracker.py", command, "--project-root", folder)
            self.assertEqual((tracker / "index.html").read_bytes(), pages[host])
        self.assertEqual(len(set(pages.values())), 1)

    def test_reproducible_and_nonempty_output_refusal(self):
        other = self.work / "release copy"
        script = ROOT / "scripts/build-distributions.py"
        python(script, other)
        for path in self.release.rglob("*"):
            if path.is_file():
                self.assertEqual(path.read_bytes(), (other / path.relative_to(self.release)).read_bytes(), path)
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            python(script, other)
        self.assertIn("empty", failure.exception.stderr)

    def test_git_checkout_preserves_bash_line_endings(self):
        checkout = self.work / "marketplace with CRLF enabled"
        helper = self.local / "skills/systematic-debugging/find-polluter.sh"
        relative = helper.relative_to(self.market)
        destination = checkout / relative
        destination.parent.mkdir(parents=True)
        destination.write_bytes(helper.read_bytes())
        attributes = self.market / ".gitattributes"
        if attributes.is_file():
            shutil.copyfile(attributes, checkout / ".gitattributes")
        git = ["git", "-C", str(checkout), "-c", "core.autocrlf=true"]
        for args in (["init", "-q"], ["add", "."]):
            subprocess.run([*git, *args], check=True, capture_output=True)
        destination.unlink()
        subprocess.run([*git, "checkout-index", "--", relative.as_posix()], check=True, capture_output=True)
        self.assertEqual(destination.read_bytes().count(b"\r\n"), 0)

    def test_project_roles_and_shared_records(self):
        with tempfile.TemporaryDirectory(prefix="science lab ") as folder:
            project = Path(folder)
            instructions = project / "AGENTS.md"
            instructions.write_bytes(b"# Researcher instructions\r\n")
            override = project / "AGENTS.override.md"
            override.write_bytes(b"# Researcher override\r\n")
            init = self.local / "skills/initializing-a-research-lab/scripts/init_lab.py"
            cmd = [init, "--host", "codex", "--project-root", project, "--name", "Test lab", "--json"]
            dry_run = json.loads(python(*cmd, check_bytecode=True))
            self.assertEqual(dry_run["append"][0], "AGENTS.override.md")
            roles = dry_run["roles"]
            self.assertEqual(len(roles["create"]), 14)
            self.assertFalse((project / "research_lab").exists())
            python(*cmd, "--yes")
            files = list((project / ".codex/agents").glob("*.toml"))
            self.assertEqual(len(files), 14)
            for file in files:
                role = tomllib.loads(file.read_text(encoding="utf-8"))
                self.assertEqual(role["name"], file.stem)
                self.assertIn("TASK REPORT", role["developer_instructions"])
                self.assertIn("science-ultrapowers:running-the-lab", role["developer_instructions"])
            self.assertEqual(instructions.read_bytes(), b"# Researcher instructions\r\n")
            self.assertNotIn(b"@research_lab/", override.read_bytes())
            self.assertTrue(override.read_bytes().startswith(b"# Researcher override\r\n"))
            self.assertIn(b"<!-- science-ultrapowers:begin -->", override.read_bytes())
            self.assertFalse(list(self.local.rglob("__pycache__")))
            self.assertFalse((project / "CLAUDE.md").exists())
            self.assertFalse((project / ".claude").exists())
            record = project / "research_lab/findings/FINDINGS_LOG.md"
            contents = record.read_bytes()
            self.assertEqual(read_json(project / "research_lab/lab.json")["pluginVersion"], self.version)
            researcher_role = files[0]
            researcher_role.write_bytes(researcher_role.read_bytes() + b"\n# Researcher edited this\n")
            edited = researcher_role.read_bytes()
            intact_role = files[1]
            current_intact = intact_role.read_bytes()
            header, body = current_intact.split(b"\n", 1)
            previous_body = body + b"# An older, unchanged generated body\n"
            prefix = header.rsplit(b" ", 1)[0] + b" "
            previous = prefix + hashlib.sha256(previous_body).hexdigest().encode() + b"\n" + previous_body
            intact_role.write_bytes(previous.replace(b"\n", b"\r\n"))
            dry_run = json.loads(python(*cmd))
            self.assertEqual(dry_run["roles"]["refresh"], [intact_role.relative_to(project).as_posix()])
            result = json.loads(python(*cmd, "--yes"))
            self.assertEqual(result["roles"]["preserved"], [researcher_role.relative_to(project).as_posix()])
            self.assertEqual(researcher_role.read_bytes(), edited)
            self.assertEqual(intact_role.read_bytes(), current_intact.replace(b"\n", b"\r\n"))
            self.assertEqual(record.read_bytes(), contents)

    def test_packaged_migration_uses_native_handoff(self):
        with tempfile.TemporaryDirectory(prefix="science migration ") as folder:
            project = Path(folder)
            source = project / "source copy"
            fixtures = ROOT / "skills/migrating-from-claude-science/scripts/tests"
            python(
                "-c", "import sys; sys.path.insert(0, sys.argv[1]); from fixture_db import build_fixture; build_fixture(sys.argv[2])",
                fixtures, source,
            )
            init = self.local / "skills/initializing-a-research-lab/scripts/init_lab.py"
            python(init, "--project-root", project, "--name", "Fixture Study", "--yes")
            migration = self.local / "skills/migrating-from-claude-science"
            lab = project / "research_lab"
            python(
                migration / "scripts/migrate_claude_science.py", "--data-dir", source, "--project", "proj_fix",
                "--lab", lab, "--allow-running", "--synced-skills-dir", project / "no-synced-skills",
                "--config-home", project / "no-config-home",
                check_bytecode=True,
            )
            report = lab / "migration"
            self.assertIn("review for native connector setup", (report / "CONNECTORS.md").read_text(encoding="utf-8"))
            self.assertNotIn("--connectors", (report / "CONNECTORS.md").read_text(encoding="utf-8"))
            self.assertIn("data.example.org", (report / "PERMISSIONS.md").read_text(encoding="utf-8"))
            self.assertNotIn("--permissions", (report / "PERMISSIONS.md").read_text(encoding="utf-8"))
            self.assertTrue((report / "PROFILE_DIFF.md").is_file())
            self.assertFalse((project / ".claude").exists())
            self.assertFalse(list(self.local.rglob("__pycache__")))

    def test_claude_keeps_duplicate_reporting_with_added_domains(self):
        with tempfile.TemporaryDirectory(prefix="science Claude lab ") as folder:
            project = Path(folder)
            duplicate = project / ".claude/agents/academic-supervisor.md"
            duplicate.parent.mkdir(parents=True)
            duplicate.write_text("# Local role instructions", encoding="utf-8")
            init = self.release / "claude/skills/initializing-a-research-lab/scripts/init_lab.py"
            report = json.loads(python(
                init, "--project-root", project, "--name", "Test lab", "--permissions", "--allow-domain",
                "data.example.org", "--json",
            ))
            self.assertIn(duplicate.relative_to(project).as_posix(), report["duplicates"])
            self.assertFalse((project / ".claude/settings.json").exists())

    def test_codex_hooks_use_native_events(self):
        hooks = read_json(self.local / "hooks/hooks.json")["hooks"]
        self.assertEqual(set(hooks), {"SessionStart", "UserPromptSubmit"})
        with tempfile.TemporaryDirectory(prefix="science lab ") as folder:
            project = Path(folder)
            memory = project / "research_lab/memory"
            memory.mkdir(parents=True)
            (memory / "MEMORY.md").touch()
            (memory.parent / "lab.json").write_text('{"pluginVersion":"0.1.0"}', encoding="utf-8")
            hook = self.local / "hooks/lab_context.mjs"
            for event, source, expected in (
                ("SessionStart", "startup", "using-science-ultrapowers"),
                ("SessionStart", "compact", "Lab memory reminder"),
                ("UserPromptSubmit", "", "Lab memory reminder"),
            ):
                payload = {"cwd": str(project), "hook_event_name": event, "source": source}
                command = hooks[event][0]["hooks"][0]["command"]
                result = subprocess.run(
                    command, shell=True, input=json.dumps(payload), cwd=project,
                    env={**os.environ, "PLUGIN_ROOT": str(self.local)},
                    text=True, capture_output=True, check=True, encoding="utf-8",
                )
                output = json.loads(result.stdout)["hookSpecificOutput"]
                self.assertEqual(output["hookEventName"], event)
                self.assertIn(expected, output["additionalContext"])
                if source == "startup":
                    self.assertIn(f"review updates for {self.version}", output["additionalContext"])

            for event, source, off in (("UserPromptSubmit", "", True), ("SessionStart", "fork", False)):
                payload = {"cwd": str(project), "hook_event_name": event, "source": source}
                env = {**os.environ, "SCIENCE_ULTRAPOWERS_NO_MEMORY_REMINDER": str(off).lower()}
                result = subprocess.run(
                    ["node", str(hook)], input=json.dumps(payload), cwd=project, env=env,
                    text=True, capture_output=True, check=True, encoding="utf-8",
                )
                self.assertEqual(result.stdout, "")

            (memory.parent / "lab.json").write_text('{"pluginVersion":"Metadata outside the version format"}', encoding="utf-8")
            result = subprocess.run(
                ["node", str(hook)], input='{"hook_event_name":"SessionStart","source":"startup"}', cwd=project,
                text=True, capture_output=True, check=True, encoding="utf-8",
            )
            self.assertNotIn("Metadata outside the version format", result.stdout)


if __name__ == "__main__":
    unittest.main()
