import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sync-skills.sh"


def snapshot(root):
    return {
        str(path.relative_to(root)): (
            ("link", os.readlink(path))
            if path.is_symlink()
            else ("directory", None) if path.is_dir() else ("file", path.read_bytes())
        )
        for path in root.rglob("*")
    }


class SyncSkillsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="sync-skills-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.target = self.root / "target with spaces $() `quotes`"
        self.target.mkdir()
        self.script = self.source / "scripts" / SCRIPT.name
        self.script.parent.mkdir(parents=True)
        shutil.copy2(SCRIPT, self.script)
        self.external = {"source": "example/skills", "computedHash": "new-hash"}
        self.source_lock = {"version": 1, "skills": {"external": self.external}}
        self.write_lock(self.source, self.source_lock)
        for name in ("external", "local"):
            self.write(self.source, f".agents/skills/{name}/SKILL.md", f"new {name}")
            link = self.source / f".claude/skills/{name}"
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(f"../../.agents/skills/{name}")
        self.write(self.source, ".agents/skills/local/assets/template.md", "template")
        (self.source / ".agents/skills/local/template-link").symlink_to("assets/template.md")
        self.write(self.source, ".claude/skills/claude-only/SKILL.md", "claude skill")

    def write(self, root, relative, text):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_lock(self, root, data):
        return self.write(root, "skills-lock.json", json.dumps(data))

    def run_sync(self, *args, target=None, success=True):
        result = subprocess.run(
            [str(self.script), *args, str(target or self.target)],
            cwd=self.root,
            text=True,
            capture_output=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def lock(self):
        return json.loads((self.target / "skills-lock.json").read_text())

    def test_initial_install_preserves_contents_and_relative_links(self):
        source_before = snapshot(self.source)
        self.run_sync()
        for directory in (".agents/skills", ".claude/skills"):
            self.assertEqual(snapshot(self.source / directory), snapshot(self.target / directory))
        link = self.target / ".claude/skills/local"
        self.assertTrue(link.is_symlink())
        self.assertEqual((link / "SKILL.md").read_text(), "new local")
        self.assertEqual(self.lock(), self.source_lock)
        self.assertEqual(snapshot(self.source), source_before)

    def test_replaces_whole_skill_and_removes_stale_files(self):
        self.write(self.target, ".agents/skills/local/SKILL.md", "old")
        self.write(self.target, ".agents/skills/local/obsolete.md", "stale")
        self.write(self.target, ".claude/skills/local/obsolete.md", "stale")
        self.run_sync()
        self.assertFalse((self.target / ".agents/skills/local/obsolete.md").exists())
        self.assertTrue((self.target / ".claude/skills/local").is_symlink())
        self.assertFalse((self.target / ".claude/skills/local/obsolete.md").exists())

    def test_preserves_target_only_skills_settings_and_lock_metadata(self):
        preserved = [
            self.write(self.target, ".agents/skills/target-only/SKILL.md", "custom"),
            self.write(self.target, ".claude/skills/target-only/SKILL.md", "custom"),
            self.write(self.target, "AGENTS.md", "instructions"),
            self.write(self.target, ".claude/settings.json", "{}"),
        ]
        metadata = {"source": "target/skills", "computedHash": "keep"}
        self.write_lock(self.target, {"version": 1, "skills": {"target-only": metadata}, "extra": True})
        before = {path: path.read_bytes() for path in preserved}
        self.run_sync()
        self.assertEqual({path: path.read_bytes() for path in preserved}, before)
        self.assertEqual(self.lock()["skills"]["target-only"], metadata)
        self.assertTrue(self.lock()["extra"])

    def test_merges_external_entries_and_removes_local_skill_lock(self):
        self.write_lock(self.target, {
            "version": 1,
            "skills": {
                "external": {"source": "different/upstream", "computedHash": "old"},
                "local": {"source": "old/upstream"},
                "claude-only": {"source": "old/upstream"},
                "untouched": {"source": "keep/upstream"},
            },
        })
        result = self.run_sync()
        self.assertEqual(self.lock()["skills"], {
            "external": self.external,
            "untouched": {"source": "keep/upstream"},
        })
        self.assertIn("[lock 갱신] external", result.stdout)
        self.assertIn("[lock 삭제] local", result.stdout)
        self.assertIn("[lock 삭제] claude-only", result.stdout)

    def test_dry_run_reports_changes_without_writing(self):
        self.write(self.target, ".agents/skills/local/SKILL.md", "old")
        self.write_lock(self.target, {"version": 1, "skills": {"local": {"source": "old/upstream"}}})
        before = snapshot(self.root)
        result = self.run_sync("--dry-run")
        self.assertEqual(snapshot(self.root), before)
        self.assertIn("[교체] .agents/skills/local", result.stdout)
        self.assertIn("[추가] .claude/skills/local", result.stdout)
        self.assertIn("[lock 추가] external", result.stdout)
        self.assertIn("[lock 삭제] local", result.stdout)

    def test_dry_run_on_empty_target_creates_nothing(self):
        self.run_sync("--dry-run")
        self.assertEqual(list(self.target.iterdir()), [])

    def test_repeated_run_produces_same_files(self):
        self.run_sync()
        before = snapshot(self.target)
        self.run_sync()
        self.assertEqual(snapshot(self.target), before)

    def test_invalid_locks_abort_before_copying(self):
        for invalid in ("{broken", "", "{}", '{"version":2,"skills":{}}', '{"version":1,"skills":[]}', "null"):
            with self.subTest(lock=invalid):
                self.write(self.target, "skills-lock.json", invalid)
                before = snapshot(self.target)
                self.run_sync(success=False)
                self.assertEqual(snapshot(self.target), before)

    def test_invalid_source_lock_aborts_before_copying(self):
        self.write(self.source, "skills-lock.json", "{broken")
        self.run_sync(success=False)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_rejects_self_and_alias_before_writing(self):
        alias = self.root / "source-alias"
        alias.symlink_to(self.source, target_is_directory=True)
        before = snapshot(self.source)
        for target in (self.source, alias):
            with self.subTest(target=target):
                self.run_sync(target=target, success=False)
                self.assertEqual(snapshot(self.source), before)

    def test_rejects_copy_into_source_tree(self):
        target = self.source / "nested-target"
        target.mkdir()
        before = snapshot(self.source)
        self.run_sync(target=target, success=False)
        self.assertEqual(snapshot(self.source), before)

    def test_rejects_deleting_a_directory_containing_source(self):
        destination = self.target / ".agents/skills/local/scaffold"
        destination.parent.mkdir(parents=True)
        shutil.move(self.source, destination)
        self.source = destination
        self.script = destination / "scripts" / SCRIPT.name
        before = snapshot(self.target)
        self.run_sync(success=False)
        self.assertEqual(snapshot(self.target), before)

    def test_rejects_symlinked_parent_paths_without_touching_referents(self):
        outside = self.root / "outside"
        outside.mkdir()
        for parent in (".agents", ".agents/skills", ".claude", ".claude/skills"):
            with self.subTest(parent=parent):
                link = self.target / parent
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(outside, target_is_directory=True)
                before = snapshot(self.root)
                self.run_sync(success=False)
                self.assertEqual(snapshot(self.root), before)
                link.unlink()

    def test_replaces_skill_symlink_without_deleting_its_referent(self):
        outside = self.root / "outside-skill"
        self.write(outside, "SKILL.md", "preserve outside")
        link = self.target / ".agents/skills/local"
        link.parent.mkdir(parents=True)
        link.symlink_to(outside, target_is_directory=True)
        before = snapshot(outside)
        self.run_sync()
        self.assertFalse(link.is_symlink())
        self.assertEqual((link / "SKILL.md").read_text(), "new local")
        self.assertEqual(snapshot(outside), before)

    def test_rejects_lock_symlink_and_non_directory_parent(self):
        outside = self.write(self.root, "outside-lock.json", json.dumps(self.source_lock))
        (self.target / "skills-lock.json").symlink_to(outside)
        before = snapshot(self.root)
        self.run_sync(success=False)
        self.assertEqual(snapshot(self.root), before)
        (self.target / "skills-lock.json").unlink()
        self.write(self.target, ".agents", "file")
        before = snapshot(self.target)
        self.run_sync(success=False)
        self.assertEqual(snapshot(self.target), before)

    def test_rejects_missing_target_and_unknown_option(self):
        self.run_sync(target=self.root / "missing", success=False)
        self.run_sync("--unknown", success=False)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_help_and_option_terminator(self):
        result = self.run_sync("--help")
        self.assertIn("사용법:", result.stdout)
        self.assertEqual(list(self.target.iterdir()), [])
        self.run_sync("--", target=self.target.relative_to(self.root))
        self.assertEqual(self.lock(), self.source_lock)


if __name__ == "__main__":
    unittest.main()
