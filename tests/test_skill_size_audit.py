import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'skills' / 'skill-size-audit'
SKILL = Path(os.environ.get('ORDOKIND_SKILL_DIR', SOURCE))
AUDITOR = SKILL / 'scripts' / 'audit.py'
MIB = 1024 * 1024


class AuditAcceptance(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.workspace = Path(workspace.name)
        self.root = self.workspace / 'skills'
        self.root.mkdir()
        self.baseline = self.workspace / 'before.json'

    def add_skill(self, name):
        folder = self.root / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'SKILL.md').write_text('', encoding='utf-8')
        return folder

    def audit(self, status=0, *args, root=None):
        completed = subprocess.run(
            [sys.executable, '-I', str(AUDITOR), str(root or self.root), *args],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(completed.returncode, status, completed.stderr)
        self.assertFalse(completed.stderr)
        return json.loads(completed.stdout), completed.stdout

    def save_baseline(self, status=0):
        self.baseline.write_text(self.audit(status)[1], encoding='utf-8')

    def test_metadata_only_and_redacted_paths(self):
        folder = self.add_skill('INSTRUCTION_IN_FOLDER')
        name = 'INSTRUCTION_IN_FILENAME\nopen-me.csv'
        (folder / name).write_bytes(b'CONTENT_MUST_NOT_BE_READ')
        report, output = self.audit()
        self.assertNotIn('INSTRUCTION', output)
        self.assertNotIn('CONTENT_MUST_NOT_BE_READ', output)
        self.assertNotIn('path', report['skills'][0])
        self.assertEqual(report['skills'][0]['csv_files'], 1)
        self.assertGreater(report['skills'][0]['allocated_bytes'], 0)
        local, _ = self.audit(0, '--show-paths')
        self.assertEqual(local['largest'][0]['path'], str(Path(folder.name) / name))

    def test_runtime_hint_then_measured_asset_growth(self):
        folder = self.add_skill('dynamic')
        scripts = folder / 'scripts'
        scripts.mkdir()
        (scripts / 'resource-sync.py').write_text('raise SystemExit(97)\n')
        before, output = self.audit()
        self.assertTrue(before['skills'][0]['resource_sync_hint'])
        self.assertNotIn('changes', before)
        self.baseline.write_text(output)
        assets = folder / 'assets'
        assets.mkdir()
        with (assets / 'late.CSV').open('wb') as handle:
            handle.truncate(8 * MIB)
        after, _ = self.audit(1, '--baseline', str(self.baseline), '--top', '1')
        self.assertEqual(after['changes'][0]['bytes'], 8 * MIB)
        self.assertEqual(after['changes'][0]['csv_bytes'], 8 * MIB)
        self.assertEqual(after['changes'][0]['files'], 1)
        self.assertEqual(after['findings'][0]['type'], 'growth')
        self.assertEqual(after['largest'][0]['bytes'], 8 * MIB)

    def test_nested_duplicates_and_exact_size_limit(self):
        outer = self.add_skill('Outer')
        nested = self.add_skill('Outer/outer')
        with (outer / 'same-size').open('wb') as handle:
            handle.truncate(MIB)
        (nested / 'tiny').write_bytes(b'xyz')
        report, _ = self.audit(1, '--max-mib', '1')
        self.assertEqual([skill['bytes'] for skill in report['skills']], [MIB, 3])
        self.assertEqual([f['type'] for f in report['findings']], ['duplicate-folder'] * 2)
        (outer / 'same-size').write_bytes(b'xyz')
        report, _ = self.audit(1, '--max-mib', '0.000001')
        self.assertEqual(sum(f['type'] == 'oversize' for f in report['findings']), 2)

    def test_ignores_private_trees_links_and_special_files(self):
        folder = self.add_skill('visible')
        self.add_skill(Path('visible') / '.private' / 'ignored')
        self.add_skill('visible/.git/ignored')
        (folder / 'loop').symlink_to(self.root, target_is_directory=True)
        (folder / 'symlink.csv').symlink_to(folder / 'missing')
        os.mkfifo(folder / 'pipe')
        report, _ = self.audit()
        self.assertEqual(len(report['skills']), 1)
        self.assertEqual(report['skipped_links'], 2)
        self.assertEqual(report['skills'][0]['files'], 1)
        self.assertEqual(self.audit(2, root=folder / 'loop')[0]['error'], 'INVALID_ROOT')

    def test_rejects_invalid_or_different_root_baseline(self):
        self.add_skill('clean')
        self.save_baseline()
        other = self.add_skill('other')
        for selected in (other, self.workspace):
            report, _ = self.audit(2, '--baseline', str(self.baseline), root=selected)
            self.assertEqual(report['error'], 'INVALID_BASELINE')
        fifo = self.workspace / 'fifo'
        os.mkfifo(fifo)
        report, _ = self.audit(2, '--baseline', str(fifo))
        self.assertEqual(report['error'], 'INVALID_BASELINE')
        self.baseline.write_text('plain text')
        self.assertEqual(self.audit(2, '--baseline', str(self.baseline))[0]['error'], 'INVALID_BASELINE')

    def test_comparison_includes_removed_and_new_skills(self):
        folder = self.add_skill('before')
        self.save_baseline()
        (folder / 'SKILL.md').unlink()
        folder.rmdir()
        report, _ = self.audit(0, '--baseline', str(self.baseline))
        self.assertEqual([change['state'] for change in report['changes']], ['removed'])
        self.assertEqual(self.audit(2)[0]['error'], 'NO_SKILLS')
        self.add_skill('after')
        report, _ = self.audit(0, '--baseline', str(self.baseline))
        self.assertEqual({change['state'] for change in report['changes']}, {'added', 'removed'})


if __name__ == '__main__':
    unittest.main()
