import tempfile
import unittest
from pathlib import Path

from codeguard.core import ROOT, load_json
from pr_gate import gate


class PRGateTests(unittest.TestCase):
    def candidate(self, variant):
        labels = load_json(ROOT / "data/private/labels.json")
        manifest = load_json(ROOT / "data/manifest.json")
        selected = next(r for r in manifest if r['problem_id'] == '10055'
                        and labels[r['sample_id']]['variant'] == variant)
        return ROOT / selected['file']

    def test_normal_correct(self):
        self.assertEqual(gate(self.candidate('A'))['verdict'], 'PASS')

    def test_noncanonical_correct(self):
        self.assertEqual(gate(self.candidate('B'))['verdict'], 'PASS')

    def test_hidden_bug(self):
        result = gate(self.candidate('D'))
        self.assertEqual(result['traditional']['decision'], 'PASS')
        self.assertEqual(result['counterexample']['status'], 'REPRODUCED')
        self.assertEqual(result['verdict'], 'BLOCK')

    def test_unknown_code_never_executed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'candidate.py'
            path.write_text('raise RuntimeError("must not run")\n', encoding='utf-8')
            result = gate(path)
        self.assertEqual(result['verdict'], 'REVIEW')
        self.assertNotIn('unit', result)


if __name__ == '__main__':
    unittest.main()
