"""ALS-XZ counting, complete copies and native full-state story contract."""
from pathlib import Path
from itertools import product, combinations
import unittest, copy, json, sys, time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import validate_lessons as owner


class ALSXZ(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = json.loads((ROOT / 'learn/als-xz/examples.json').read_bytes())

    def test_each_public_example_and_full_state_story_pass_the_owning_gate(self):
        for n, e in enumerate(self.examples, 1):
            owner.PROOFS['als-xz'](e)
            data = json.loads((ROOT / f'learn/als-xz/example-{n}.json').read_bytes())
            owner._als_stories.validate_story(data, e, base=owner._intermediate,
                                               motion=owner._ideas, number=n)

    def test_starting_cleanup_is_proved_complete_and_not_animated(self):
        for n, original in enumerate(self.examples, 1):
            grid, candidates = owner._als.starting_position(original, base=owner._intermediate)
            self.assertFalse(owner._intermediate._forced(grid, candidates))
            for change in ('missing-step', 'invented-removal', 'hidden-fill'):
                e = copy.deepcopy(original)
                if change == 'missing-step':
                    e['startingCleanup'].pop()
                elif change == 'invented-removal':
                    e['startingCleanup'][0]['eliminations'].append([0, 1])
                else:
                    e['startingCleanup'][0]['placement'] = [0, 1]
                with self.subTest(example=n, change=change), self.assertRaises(ValueError):
                    owner._als.starting_position(e, base=owner._intermediate)
            scene = json.loads((ROOT / f'learn/als-xz/example-{n}.json').read_bytes())
            self.assertEqual(scene['setup'], owner._als.starting_setup(original))
            owner.validate_starting_setup('als-xz', scene, original)
            for mutate in ('missing', 'extra-fill', 'wrong-slot'):
                changed = copy.deepcopy(scene)
                if mutate == 'missing': changed['setup'].pop()
                elif mutate == 'extra-fill': changed['setup'].append({'id':'SET_FILL','slot':0})
                else: changed['setup'][0]['slot'] = True
                with self.subTest(example=n, setup=mutate), self.assertRaises(ValueError):
                    owner.validate_starting_setup('als-xz', changed, original)
            with self.assertRaises(ValueError):
                owner.validate_starting_setup('x-wing', scene, original)
            self.assertTrue(all(len(branch) == 1 for branch in original['branches']))

    def test_an_als_xz_start_cannot_be_claimed_as_a_later_prepared_role(self):
        for e in self.examples:
            with self.assertRaisesRegex(ValueError, 'Finish easier note cleanup'):
                owner._als.starting_position(e, base=owner._intermediate,
                                            technique='als-xy-wing')
        with self.assertRaisesRegex(ValueError, 'Trusted prepared-start technique'):
            owner._als.starting_position(self.examples[0], base=owner._intermediate,
                                        technique='untrusted-role')

    def test_incomplete_groups_unrestricted_x_and_missing_copy_are_rejected(self):
        original = self.examples[0]
        edits = [lambda e: e['pattern']['A']['digits'].pop(),
                 lambda e: e['pattern'].__setitem__('x', True),
                 lambda e: e['pattern']['rccUnit'].__setitem__('unitIndex', True),
                 lambda e: e['branches'].pop(),
                 lambda e: e['branchCoverage']['constraint']['choices'].pop(),
                 lambda e: e['branchOutcomes'][0].__setitem__('lockedGroup', 'unknown')]
        for edit in edits:
            e = copy.deepcopy(original)
            edit(e)
            with self.assertRaises(ValueError):
                owner.PROOFS['als-xz'](e)

    def test_native_checkpoints_forbid_hidden_fills_notes_missing_boards_and_extra_warnings(self):
        original = self.examples[0]
        edits = [lambda s: s['boards'][1]['fills'].__setitem__(0, 8),
                 lambda s: s['boards'][0]['notes'].__setitem__(0, False),
                 lambda s: s['boards'][1]['warnings'].__setitem__('crowded', 1),
                 lambda s: s['boards'].pop(),
                 lambda s: s.__setitem__('displaySlot', 0)]
        for edit in edits:
            e = copy.deepcopy(original)
            edit(e['coreCheckpoints']['copy-1-result'])
            with self.assertRaises(ValueError):
                owner.PROOFS['als-xz'](e)

    def test_story_rejects_an_omitted_strike_changed_fill_or_unbound_checkpoint(self):
        e = self.examples[0]
        original = json.loads((ROOT / 'learn/als-xz/example-1.json').read_bytes())
        def omit_strike(s):
            start = next(i for i, frame in enumerate(s['frames']) if frame['do'] == 'down' and frame.get('inputDelay') == 440)
            end = next(i for i in range(start + 1, len(s['frames'])) if s['frames'][i]['do'] == 'up')
            del s['frames'][start:end + 1]
        edits = [omit_strike,
                 lambda s: s['expected']['slotFills'][0].__setitem__(3, 5),
                 lambda s: s['presentation']['searchCheckpoints'].pop()]
        for edit in edits:
            scene = copy.deepcopy(original)
            edit(scene)
            with self.assertRaises(ValueError):
                owner._als_stories.validate_story(scene, e, base=owner._intermediate,
                                                  motion=owner._ideas, number=1)

    def test_counting_rule_agrees_with_every_legal_local_assignment(self):
        cs = {3: {1, 2, 3}, 4: {2, 3}, 0: {1, 3, 4}, 9: {3, 4}, 1: {3, 6}}
        p = {'kind': 'als-xz-single-linked',
             'A': {'unit': 'row', 'unitIndex': 0, 'cells': [3, 4], 'digits': [1, 2, 3]},
             'B': {'unit': 'box', 'unitIndex': 0, 'cells': [0, 9], 'digits': [1, 3, 4]},
             'x': 1, 'z': 3, 'rccUnit': {'unit': 'row', 'unitIndex': 0}}
        targets, _, _, places = owner._als.derive(p, cs, base=owner._intermediate)
        self.assertEqual((targets, places), ({(1, 3)}, [0, 3]))
        cells = [0, 3, 4, 9]
        accepted = []
        for values in product(*(cs[i] for i in cells)):
            a = dict(zip(cells, values))
            if any(a[i] == a[j] and j in owner._intermediate.PEERS[i]
                   for i, j in combinations(cells, 2)):
                continue
            accepted.append(a)
            self.assertTrue(any(a[i] == 3 for i in cells))
        self.assertTrue(accepted)
        self.assertTrue(any(a[0] == 1 for a in accepted))
        self.assertTrue(any(a[3] == 1 for a in accepted))
        with self.assertRaisesRegex(ValueError, 'see each other'):
            owner._als.derive(p, {**cs, 9: {1, 3, 4}}, base=owner._intermediate)
        with self.assertRaisesRegex(ValueError, 'exhaust'):
            owner._als.derive(p, {**cs, 6: {1, 8}}, base=owner._intermediate)

    def test_earlier_rule_enumerates_each_published_profile_and_cannot_pass_a_deadline(self):
        for e in self.examples:
            cs = owner._intermediate._candidates(list(map(int, e['grid'])))
            found = list(owner._als.earlier_deductions(cs, base=owner._intermediate, deadline=time.monotonic() + 10))
            self.assertTrue(any(item['pattern'] == e['pattern'] and item['targets'] == set(map(tuple, e['targets'])) for item in found))
        with self.assertRaises(TimeoutError):
            list(owner._als.earlier_deductions(cs, base=owner._intermediate, deadline=-1))

    def test_later_catalogue_lessons_cannot_relabel_an_als_xz_elimination(self):
        e = self.examples[0]
        catalogue = json.loads((ROOT / 'learn/curriculum.json').read_bytes())
        self.assertEqual(owner._expert_prior.audit(e, catalogue=catalogue, unique_root=owner.unique_solution,
                                                  technique='als-xz', max_seconds=30)['state'], 'PASS')
        later = owner._expert_prior.audit(e, catalogue=catalogue, unique_root=owner.unique_solution,
                                         technique='als-xy-wing', max_seconds=30)
        self.assertEqual(later['state'], 'REJECT')
        self.assertEqual(later['witness']['technique'], 'als-xz')


if __name__ == '__main__':
    unittest.main()
