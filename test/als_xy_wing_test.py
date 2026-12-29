"""The three-group proof and the exact recorded App story are publication gates."""
from pathlib import Path
from itertools import product, combinations
import copy, json, sys, unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import validate_lessons as owner


class ALSXYWing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = json.loads((ROOT / 'learn/als-xy-wing/examples.json').read_bytes())

    def test_every_example_and_its_recorded_story_pass_the_public_gate(self):
        for n, e in enumerate(self.examples, 1):
            owner.PROOFS['als-xy-wing'](e)
            scene = json.loads((ROOT / f'learn/als-xy-wing/example-{n}.json').read_bytes())
            owner.validate_starting_setup('als-xy-wing', scene, e)
            owner._alsxy_stories.validate_story(scene, e, base=owner._intermediate,
                als=owner._als, motion=owner._ideas, proof=owner._alsxy,
                quality=owner._alsxy_quality, unique_root=owner.unique_solution, number=n)

    def test_three_group_reason_excludes_the_target_in_every_legal_assignment(self):
        b = owner._intermediate
        for e in self.examples:
            _, cs = owner._als.starting_position(e, base=b, technique='als-xy-wing')
            targets, groups = owner._alsxy.derive(e['pattern'], cs, base=b, als=owner._als)
            cells = sorted(set().union(*(groups[k][0] for k in ('A', 'M', 'B'))))
            accepted = 0
            for values in product(*(cs[i] for i in cells)):
                a = dict(zip(cells, values))
                if any(a[i] == a[j] and j in b.PEERS[i] for i, j in combinations(cells, 2)):
                    continue
                accepted += 1
                for i, d in targets:
                    self.assertTrue(any(a[j] == d and i in b.PEERS[j] for j in cells))
            self.assertGreater(accepted, 0)

    def test_a_changed_group_missing_target_or_extra_guess_cannot_pass(self):
        edits = [lambda e: e['pattern']['M']['digits'].pop(),
                 lambda e: e['pattern'].__setitem__('y', e['pattern']['x']),
                 lambda e: e['targets'].pop(),
                 lambda e: e['trials'][0]['events'].append({'op': 'guess', 'choice': [0, 2]})]
        for edit in edits:
            e = copy.deepcopy(self.examples[0]); edit(e)
            with self.assertRaises(ValueError):
                owner.PROOFS['als-xy-wing'](e)

    def test_earlier_two_group_cleanup_includes_single_double_and_matching_rules(self):
        q, b = owner._alsxy_quality, owner._intermediate
        common = {0: {1, 3, 8}, 1: {1, 3, 8}, 3: {1, 2, 6},
                  4: {1, 2, 6}, 6: {2, 4, 8}, 7: {2, 4, 8}, 8: {7, 8}}
        w = q.earlier_als_xz(common, [[8, 8]], base=b)
        self.assertEqual((w['rule'], w['target']), ('common-digit', [8, 8]))
        double = {0: {1, 2, 3}, 1: {1, 2, 3}, 9: {1, 2, 4}, 10: {1, 2, 4}, 2: {3, 5}}
        w = q.earlier_als_xz(double, [[2, 3]], base=b)
        self.assertEqual((w['rule'], w['restrictedCommon'], w['target']),
                         ('double-locked-group', [1, 2], [2, 3]))
        self.assertFalse(q.matching([0, 1, 2], {0: {1}, 1: {1}, 2: {2, 3, 4}}))

    def test_hidden_state_extra_warning_and_missing_recorded_strike_are_rejected(self):
        edits = [lambda e: e['coreCheckpoints']['initial']['boards'][0]['notes'].__setitem__(0, not e['coreCheckpoints']['initial']['boards'][0]['notes'][0]),
                 lambda e: e['coreCheckpoints']['copy-1-result']['boards'][1]['warnings'].__setitem__('uniqueness', 1),
                 lambda e: e['coreCheckpoints']['final']['boards'].pop()]
        for edit in edits:
            e = copy.deepcopy(self.examples[0]); edit(e)
            with self.assertRaises(ValueError):
                owner.PROOFS['als-xy-wing'](e)
        e = self.examples[0]
        scene = json.loads((ROOT / 'learn/als-xy-wing/example-1.json').read_bytes())
        down = next(k for k, f in enumerate(scene['frames']) if f['do'] == 'down' and f.get('inputDelay') == 440)
        up = next(k for k in range(down + 1, len(scene['frames'])) if scene['frames'][k]['do'] == 'up')
        del scene['frames'][down:up + 1]
        with self.assertRaises(ValueError):
            owner._alsxy_stories.validate_story(scene, e, base=owner._intermediate,
                als=owner._als, motion=owner._ideas, proof=owner._alsxy,
                quality=owner._alsxy_quality, unique_root=owner.unique_solution, number=1)


if __name__ == '__main__':
    unittest.main()
