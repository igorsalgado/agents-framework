import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Distribution(unittest.TestCase):
    def test_quality_overlay(self):
        text = (ROOT / 'engine/overlays/aidlc-quality-agent.md').read_text('utf-8')
        for term in ('Playwright', 'Chrome DevTools', 'blocked', 'quality_gate.py'):
            self.assertIn(term, text)

    def test_whisper_only_reads_transcripts(self):
        root = ROOT / 'whisper'
        self.assertEqual([p.name for p in root.rglob('*') if p.is_file()], ['SKILL.md'])
        text = (root / 'SKILL.md').read_text('utf-8')
        for term in ('github.com/igorsalgado/whisper-box', 'transcricao.txt', 'Não grave, não transcreva'):
            self.assertIn(term, text)

    def test_retired_paths_are_not_active(self):
        for path in ('qa-browserd/agent.md', 'scripts/validate_handoff.py',
                     'shared/handoffs/dev-to-qa.md', 'scripts/validate_artifacts.py',
                     'plugins', 'aidlc', 'shared/handoffs/agent-to-whisper.md'):
            self.assertFalse((ROOT / path).exists(), path)
        for path in ('AGENTS.md', 'README.md'):
            self.assertNotIn('browserd', (ROOT / path).read_text('utf-8').lower())
