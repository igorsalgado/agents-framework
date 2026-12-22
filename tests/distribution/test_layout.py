import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Distribution(unittest.TestCase):
    def test_quality_overlay(self):
        text = (ROOT / 'engine/overlays/aidlc-quality-agent.md').read_text('utf-8')
        for term in ('Playwright', 'Chrome DevTools', 'blocked', 'quality_gate.py'):
            self.assertIn(term, text)

    def test_one_whisper_runtime(self):
        root = ROOT / 'whisper'
        pairs = [('transcribe.py', 'test_transcribe.py'),
                 ('transcribe.ps1', 'test-transcribe.ps1')]
        active = [(root / 'scripts' / run, root / 'tests' / suite)
                  for run, suite in pairs if (root / 'scripts' / run).is_file()]
        self.assertEqual(len(active), 1)
        run, suite = active[0]
        self.assertTrue(suite.is_file())
        self.assertIn(run.name, (root / 'SKILL.md').read_text('utf-8'))
        self.assertTrue((ROOT / 'shared/handoffs/agent-to-whisper.md').is_file())

    def test_retired_paths_are_not_active(self):
        for path in ('qa-browserd/agent.md', 'scripts/validate_handoff.py',
                     'shared/handoffs/dev-to-qa.md', 'scripts/validate_artifacts.py',
                     'plugins', 'aidlc'):
            self.assertFalse((ROOT / path).exists(), path)
        for path in ('AGENTS.md', 'README.md'):
            self.assertNotIn('browserd', (ROOT / path).read_text('utf-8').lower())
