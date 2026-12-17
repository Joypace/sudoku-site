"""Actual accepted Sky1 data; only public metadata projection is test-authored.
No private paths, converter imports, SDK/Core execution or rendering required.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
SITE = HERE.parent if (HERE.parent/'tools/validate_lessons.py').is_file() else HERE.parent.parent/'sudoku-site'
sys.path.insert(0, str(SITE/'tools'))
import lesson_experience_v5 as v5
spec = importlib.util.spec_from_file_location('v5_public_owning_math', SITE/'tools/validate_lessons.py')
owner = importlib.util.module_from_spec(spec); spec.loader.exec_module(owner)


def fixture(): return json.loads((HERE/'fixtures/accepted_sky1_public.json').read_bytes())
def sha(data): return hashlib.sha256(data).hexdigest()
def canon(v): return v5.lesson.canonical(v).encode('utf-8')


class PublicV5Tests(unittest.TestCase):
    def validate(self, f, **kw):
        opts = dict(scene_bytes=f['sceneText'].encode('utf-8'), trusted_slug='skyscraper',
                    proof=lambda s,e: owner.PROOFS[s](e), position=owner.advanced_position,
                    share_grid=owner.share_grid, require=v5.lesson.require)
        opts.update(kw)
        return v5.validate(json.loads(f['sceneText']), f['example'], f['source'], **opts)

    def reanchor_timeline(self, f):
        f['example']['productionTimelineSHA256'] = sha(canon(f['source']['productionTimeline']))

    def reanchor_packet(self, f, packet):
        raw = json.dumps(packet, ensure_ascii=False, indent=2).encode('utf-8')
        f['source']['lessonExperience']['recipeText'] = raw.decode('utf-8')
        f['source']['recipeSHA256'] = f['example']['productionRecipeSHA256'] = sha(raw)

    def test_owning_validator_imports_without_tools_on_python_path(self):
        # The production owner is also loaded by absolute filename in isolated
        # validation tools. No PYTHONPATH or earlier test may supply its sibling.
        script="import importlib.util,sys;from pathlib import Path;p=Path(sys.argv[1]);s=importlib.util.spec_from_file_location('isolated_owner',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)"
        result=subprocess.run([sys.executable,'-I','-B','-c',script,str(SITE/'tools/validate_lessons.py')],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_actual_accepted_fixture_positive_original_certificate_unchanged(self):
        f = fixture(); before = copy.deepcopy(f); p = self.validate(f)
        self.assertEqual(f, before)
        self.assertEqual(f['acceptedReviewSHA256'], '6bd50addb9f3218fac0ef1b49262571ac4c7834b86cfcc52d45908e3d1f74e80')
        self.assertEqual(p['theoremCertificate']['branches'][0][0], [40,4])
        self.assertEqual(p['lessonPlan']['demonstrationBranches'], [[[4,9],[27,9]],[[40,9]]])
        self.assertNotEqual(p['theoremCertificate']['scenarioSHA256'], f['example']['scenarioSHA256'])

    def test_trusted_skyscraper_route_only_no_old_fallback(self):
        f = fixture()
        with self.assertRaises(ValueError): self.validate(f, trusted_slug='two-string-kite')
        del f['source']['lessonExperience']
        with self.assertRaisesRegex(ValueError, 'v5 metadata'): self.validate(f)

    def test_original_owning_proof_first(self):
        f = fixture(); f['source'].clear(); calls = []
        def fail(slug,e): calls.append(slug); raise ValueError('original owner first')
        with self.assertRaisesRegex(ValueError, 'original owner first'): self.validate(f, proof=fail)
        self.assertEqual(calls, ['skyscraper'])

    def test_exact_raw_recipe_whitespace_and_sha_before_parse(self):
        f = fixture(); f['source']['lessonExperience']['recipeText'] += '\n'
        with self.assertRaisesRegex(ValueError, 'raw recipe SHA'): self.validate(f)
        f = fixture(); f['source']['recipeSHA256'] = '0'*64
        with self.assertRaisesRegex(ValueError, 'raw recipe SHA'): self.validate(f)

    def test_inner_hash_certificate_and_no_operational_packet_fields(self):
        for mutate in [lambda p: p.__setitem__('lessonPlanSHA256','0'*64),
                       lambda p: p['theoremCertificate'].__setitem__('origin','altered'),
                       lambda p: p.__setitem__('privateReceiptPath','/private/fake')]:
            f = fixture(); p = json.loads(f['source']['lessonExperience']['recipeText']); mutate(p)
            self.reanchor_packet(f,p)
            with self.assertRaises(ValueError): self.validate(f)

    def test_wrong_new_raw_scenario_anchor_and_parsed_bytes_mismatch(self):
        f = fixture(); f['example']['scenarioSHA256'] = '0'*64
        with self.assertRaisesRegex(ValueError, 'raw scenario'): self.validate(f)
        f = fixture()
        with self.assertRaisesRegex(ValueError, 'bytes differ'):
            self.validate(f, scene_bytes=b'{}')
        f['sceneText'] += '\n' # Semantically equal JSON is not the installed raw byte anchor.
        with self.assertRaisesRegex(ValueError, 'raw scenario'): self.validate(f)

    def test_only_three_capture_anchors_removed_no_broad_certificate_projection(self):
        for key,value in [('origin','changed'),('sourceFamily','changed'),('grid','0'*81),
                          ('branches',[[[40,9]]]),('targets',[])]:
            f = fixture(); f['example'][key] = value
            with self.assertRaises(ValueError): self.validate(f)

    def test_offfocus_and_missing_cover_with_rebased_inner_and_raw_anchors(self):
        for mutate in [lambda p: p['lessonPlan']['demonstrationBranches'][0].__setitem__(0,[40,4]),
                       lambda p: p['lessonPlan']['coverage']['positions'].pop()]:
            f = fixture(); p = json.loads(f['source']['lessonExperience']['recipeText']); mutate(p)
            p['lessonPlanSHA256'] = sha(canon(p['lessonPlan'])); self.reanchor_packet(f,p)
            with self.assertRaises(ValueError): self.validate(f)

    def test_rebased_timeline_annotation_mutation_and_missing_target_rejected(self):
        for mutate in [lambda t: t['actions'][0]['samples'][20]['state']['boards'][0]['notes'].__setitem__(0,False),
                       lambda t: t['actions'].pop(),
                       lambda t: t['actions'][2].__setitem__('choice',[40,4]),
                       lambda t: t['actions'].insert(1,{'op':'statusTap'})]:
            f = fixture(); mutate(f['source']['productionTimeline']); self.reanchor_timeline(f)
            with self.assertRaises(ValueError): self.validate(f)

    def test_unexpected_guest_fill_root_note_or_tray_delta(self):
        for mutate in [lambda t: t['checkpoints'][3]['state']['boards'][1]['fills'].__setitem__(1,1),
                       lambda t: t['checkpoints'][-1]['state']['boards'][0]['notes'].__setitem__(0,False),
                       lambda t: t['checkpoints'][-2]['state']['boards'][1].__setitem__('host',None)]:
            f = fixture(); mutate(f['source']['productionTimeline']); self.reanchor_timeline(f)
            with self.assertRaises(ValueError): self.validate(f)

    def test_capture_and_timeline_anchors_and_truthful_masks(self):
        for mutate in [lambda f: f['source']['capture'].__setitem__('traceSHA256','0'*64),
                       lambda f: f['example'].__setitem__('productionTimelineSHA256','0'*64),
                       lambda f: f['source'].__setitem__('candidateMaskEvidence','no serialized masks')]:
            f = fixture(); mutate(f)
            with self.assertRaises(ValueError): self.validate(f)

    def test_full_document_admits_indices1_2_3_with_certificate_identity(self):
        for row in fixture()['sourceOnlyOtherProfiles']:
            p = row['plan']; cert = row['certificateText'].encode('utf-8')
            v5.lesson.validate_lesson_document(p,cert,proof=lambda s,e:owner.PROOFS[s](e),
                position=owner.advanced_position,share_grid=owner.share_grid)
            bad = copy.deepcopy(p); bad['index'] = 1
            with self.assertRaises(ValueError):
                v5.lesson.validate_lesson_document(bad,cert,proof=lambda s,e:owner.PROOFS[s](e),
                    position=owner.advanced_position,share_grid=owner.share_grid)


class KiteV5Tests(unittest.TestCase):
    validate = PublicV5Tests.validate
    reanchor_packet = PublicV5Tests.reanchor_packet
    def test_kite_actual_accepted_focus_first_cover(self):
        f=fixture()['kite'];before=copy.deepcopy(f)
        p=self.validate(f,trusted_slug='two-string-kite')
        self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[9,9],[5,9]],[[45,9]]])
        self.assertEqual(p['lessonPlan']['coverage']['positions'],[9,45])
        self.assertEqual(f['acceptedReviewSHA256'],'a23542625e7bd5c689a257a9aa17cb1302141533b0fe76ca555fbcdcb4de30f0')
    def test_kite_old_off_digit_first_move_is_rejected(self):
        f=fixture()['kite'];p=json.loads(f['source']['lessonExperience']['recipeText'])
        p['lessonPlan']['demonstrationBranches'][0][0][1]=3
        p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaisesRegex(ValueError,'FIRST fill'):self.validate(f,trusted_slug='two-string-kite')
    def test_kite_animation_filename_is_derived_from_its_case(self):
        for value in [None,'example-2.svg','../example-1.svg']:
            f=fixture()['kite'];f['example']['animation']=value
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'animation filename'):
                self.validate(f,trusted_slug='two-string-kite')
    def test_kite_full_target_certificate_cannot_be_trimmed(self):
        f=fixture()['kite'];f['example']['targets']=[]
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='two-string-kite')

class XyWingPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_first_cell_and_single_only_tails_keep_all_targets(self):
        expected=[[[[80, 1], [69, 9]], [[80, 2], [75, 9]]], [[[38, 2], [56, 8]], [[38, 4], [46, 8]]], [[[27, 2]], [[27, 3], [34, 6], [53, 2]]]]
        for row,branches in zip(fixture()['xyWingPlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices'])
    def test_missing_case_target_note_or_choice_rejects(self):
        for row in fixture()['xyWingPlans']:
            outside=next(d for d in range(1,10)if d not in row['plan']['techniqueDigits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_unforced_continuation(self):
        row=copy.deepcopy(fixture()['xyWingPlans'][0]);row['plan']['demonstrationBranches'][0][1:]=[[75, 9]]
        with self.assertRaisesRegex(ValueError,'actual SINGLE'):self.admit(row)


class XyWingActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_copies_exhaust_first_cell_with_forced_fills_and_keep_all_targets(self):
        f=fixture()['xyWing'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='xy-wing');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],1);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[80, 1], [69, 9]], [[80, 2], [75, 9]]]);self.assertEqual(p['lessonPlan']['targets'],[[67, 9], [68, 9]])
        self.assertEqual(f['acceptedReviewSHA256'],'902dd75dbf74b2b73ec9957e5b6c48115402a19a3eb1f589506f827a1b2de3a1')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['xyWing'];p=json.loads(f['source']['lessonExperience']['recipeText']);b=p['lessonPlan']['demonstrationBranches'];b[1][0][0]=next(i for i in range(81)if i!=b[0][0][0]);p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='xy-wing')
    def test_old_focus_digit_animation_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['xyWingNonexclusiveLegacy'],trusted_slug='xy-wing')


class SwordfishActualV5Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_accepted_swordfish_complete_states_and_annotation(self):
        f=fixture()['swordfish'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='swordfish')
        self.assertEqual(f,before);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[11,8],[71,8]],[[12,8],[44,8]]])
        self.assertEqual(f['acceptedReviewSHA256'],'0c46d6a843d939af8dd02b1b2eb0f5eecc1a9e75b731e262e3adab48e050bfe9')
    def test_swordfish_cannot_drop_an_exhaustive_case_after_reanchoring(self):
        f=fixture()['swordfish'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'].pop();p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='swordfish')


class SwordfishPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_actual_two_and_three_placement_plan_profiles(self):
        for row in fixture()['swordfishPlans']:
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before)
            self.assertEqual([b[0][0]for b in row['plan']['demonstrationBranches']],row['plan']['coverage']['positions'])
    def test_swordfish_missing_cover_offfocus_wrong_highlight_and_extra_tail(self):
        for row in fixture()['swordfishPlans']:
            for mutate in [lambda p:p['coverage']['positions'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,1),lambda p:p['highlight']['labels'].pop(),lambda p:p['demonstrationBranches'][0].append([0,p['focusDigit']])]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)


class XWingActualV5Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_accepted_xwing_preserves_flat_math_and_full_state(self):
        f=fixture()['xWing'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='x-wing')
        self.assertEqual(f,before);self.assertEqual(p['theoremCertificate']['targets'],[29,34,74,79]);self.assertEqual(p['lessonPlan']['targets'],[[29,9],[34,9],[74,9],[79,9]])
        self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[47,9],[61,9]],[[52,9],[56,9]]]);self.assertEqual(f['acceptedReviewSHA256'],'7e64212df6fbf4f2cb2832a246bbbe1a22c501fc3d6891f25c25e78b9c1170ac')
    def test_flat_theorem_targets_are_not_a_second_presentation_abi(self):
        f=fixture()['xWing'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['targets']=p['theoremCertificate']['targets'];p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='x-wing')


class XWingPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_original_flat_certificates_keep_all_targets_and_diagonal_cases(self):
        for row in fixture()['xWingPlans']:
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before)
            e=row['example'];self.assertEqual(row['plan']['targets'],[[i,e['digit']]for i in e['targets']])
            self.assertEqual(row['plan']['demonstrationBranches'],[[[i,e['digit']],[j,e['digit']]]for i,j in sorted(e['branches'])])
    def test_xwing_normalization_cannot_trim_targets_or_change_focus_geometry(self):
        for row in fixture()['xWingPlans']:
            for mutate in [lambda p:p['targets'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,1),lambda p:p['coverage']['positions'].pop(),lambda p:p['highlight']['labels'].pop()]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)


class NakedPairPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_both_original_assignments_preserved_from_the_same_complete_cell(self):
        for row in fixture()['nakedPairPlans']:
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before)
            self.assertEqual({frozenset(map(tuple,b))for b in row['plan']['demonstrationBranches']},{frozenset(map(tuple,b))for b in row['example']['branches']});self.assertEqual([b[0]for b in row['plan']['demonstrationBranches']],row['plan']['coverage']['choices']);self.assertEqual(row['plan']['coverage']['kind'],'cell')
    def test_complete_cell_choices_forced_partner_and_all_targets_are_required(self):
        for row in fixture()['nakedPairPlans']:
            for mutate in [lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'].pop(),lambda p:p['demonstrationBranches'][1].reverse(),lambda p:p['highlight']['labels'].pop(),lambda p:p['targets'].pop()]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)


class NakedPairCompleteCellActualTests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_pair_permutations_keep_all_targets_and_root_states(self):
        f=fixture()['nakedPair'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='naked-pair')
        self.assertEqual(f,before);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[65,1],[70,9]],[[65,9],[70,1]]]);self.assertEqual(p['lessonPlan']['targets'],[[68,9],[71,1]])
        self.assertEqual(f['acceptedReviewSHA256'],'1275d47f0accb356e2aea566a160e6ba884747c5a4f37a0ba98eaa76eae3b93c')
    def test_second_copy_cannot_start_in_the_other_pair_cell(self):
        f=fixture()['nakedPair'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'][1].reverse();p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='naked-pair')


class HiddenPairPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_full_unit_hidden_digit_cover_and_same_focus_first_copies(self):
        for row in fixture()['hiddenPairPlans']:
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before)
            e=row['example'];p=row['plan'];g,units,cs=owner.advanced_position(e);unit=units[{'row':0,'column':9,'box':18}[e['unit']]+e['unitIndex']]
            self.assertTrue(any(len(cs[i])>2 for i in e['pair']))
            for digit in e['digits']:self.assertEqual({i for i in unit if digit in cs.get(i,())},set(e['pair']))
            self.assertTrue(all(b[0][1]==p['focusDigit']for b in p['demonstrationBranches']));self.assertEqual(p['targets'],e['targets'])
    def test_hidden_pair_cannot_use_bivalue_cell_cue_or_off_focus_copy(self):
        for row in fixture()['hiddenPairPlans']:
            for mutate in [lambda p:p['highlight'].__setitem__('frames',[[i//9,i%9,1,1]for i in row['example']['pair']]),lambda p:p['demonstrationBranches'][1].reverse(),lambda p:p['targets'].pop(),lambda p:p['coverage']['pair'].pop()]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)


class HiddenPairActualV5Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_reserved_digit_cover_preserves_all_extra_notes_as_targets(self):
        f=fixture()['hiddenPair'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='hidden-pair')
        self.assertEqual(f,before);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[43,2],[44,9]],[[44,2],[43,9]]]);self.assertEqual(p['lessonPlan']['targets'],[[43,1],[43,6],[43,8],[44,1]])
        self.assertEqual(f['acceptedReviewSHA256'],'ce329ef383d17a629f49d693dd789777e8aef0efcacd9b8e1470babc4c9e0f4a')
    def test_actual_hidden_pair_does_not_accept_old_off_focus_case_order(self):
        f=fixture()['hiddenPair'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'][1].reverse();p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='hidden-pair')


class PointingPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_two_two_three_complete_source_box_cases_and_flat_math_targets(self):
        for n,row in enumerate(fixture()['pointingPlans']):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(len(p['demonstrationBranches']),[2,2,3][n]);self.assertEqual(p['demonstrationBranches'],[[[i,e['digit']]]for i in sorted(e['positions'])]);self.assertEqual(p['targets'],[[i,e['digit']]for i in e['targets']])
    def test_missing_source_placement_padded_tail_off_focus_and_trimmed_target_reject(self):
        for row in fixture()['pointingPlans']:
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['demonstrationBranches'][0].append([0,p['focusDigit']]),lambda p:p.__setitem__('focusDigit',5),lambda p:p['coverage']['positions'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop()]:
                bad=copy.deepcopy(row)
                mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)


class PointingActualV5Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_source_box_cases_keep_flat_certificate_and_all_targets(self):
        f=fixture()['pointing'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='pointing')
        self.assertEqual(f,before);self.assertEqual(p['theoremCertificate']['targets'],[37,42]);self.assertEqual(p['lessonPlan']['targets'],[[37,6],[42,6]]);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[40,6]],[[41,6]]])
        self.assertEqual(f['acceptedReviewSHA256'],'060855a2ec0e0ef2f04aade7adf0d45e9b75b9804146a1a0dce19b39e17aa4fa')
    def test_actual_pointing_cannot_skip_a_possible_placement_after_reanchoring(self):
        f=fixture()['pointing'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'].pop();p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='pointing')


class ClaimingPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_two_two_three_complete_source_line_cases_and_flat_math_targets(self):
        for n,row in enumerate(fixture()['claimingPlans']):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(len(p['demonstrationBranches']),[2,2,3][n]);self.assertEqual(p['demonstrationBranches'],[[[i,e['digit']]]for i in sorted(e['positions'])]);self.assertEqual(p['targets'],[[i,e['digit']]for i in e['targets']])
    def test_missing_source_placement_padded_tail_off_focus_and_trimmed_target_reject(self):
        for row in fixture()['claimingPlans']:
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['demonstrationBranches'][0].append([0,p['focusDigit']]),lambda p:p.__setitem__('focusDigit',5),lambda p:p['coverage']['positions'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['highlight'].__setitem__('frames',[[row['example']['boxIndex']//3*3,row['example']['boxIndex']%3*3,3,3]])]:
                bad=copy.deepcopy(row)
                mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)


class ClaimingActualV5Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_source_line_cases_keep_flat_certificate_and_all_targets(self):
        f=fixture()['claiming'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='claiming')
        self.assertEqual(f,before);self.assertEqual(p['theoremCertificate']['targets'],[35]);self.assertEqual(p['lessonPlan']['targets'],[[35,1]]);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[42,1]],[[44,1]]])
        self.assertEqual(f['acceptedReviewSHA256'],'a6671024420bc24ee97e9cc14081bc5cfe7ef5c428469765ccb53a7a1b8cf529')
    def test_actual_claiming_cannot_skip_a_possible_placement_after_reanchoring(self):
        f=fixture()['claiming'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'].pop();p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='claiming')


class LockedPairPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_same_cell_covers_keep_both_groups_and_all_targets(self):
        expected=[[[[69,8],[70,9]],[[69,9],[70,8]]],[[[30,1],[48,9]],[[30,9]]],[[[43,7],[44,8]],[[43,8]]]]
        for row,branches in zip(fixture()['lockedPairPlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan'];self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices']);self.assertEqual(p['techniqueDigits'],sorted(e['digits']));self.assertEqual(p['highlight']['labels'],sorted(e['labels']));self.assertEqual(p['highlight']['frames'],sorted([*e['frames'],*[[i//9,i%9,1,1]for i in e['pair']]]))
    def test_missing_case_target_note_choice_or_off_pair_digit_rejects(self):
        for row in fixture()['lockedPairPlans']:
            outside=next(d for d in range(1,10)if d not in row['example']['digits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_partner_fill_after_every_target_is_already_opposed(self):
        for row in fixture()['lockedPairPlans'][1:]:
            bad=copy.deepcopy(row);bad['plan']['demonstrationBranches'][1]=bad['example']['branches'][1]
            with self.assertRaisesRegex(ValueError,'stop at the full goal'):self.admit(bad)


class LockedPairActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_mixed_tails_exhaust_first_cell_and_keep_four_group_targets(self):
        f=fixture()['lockedPair'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='locked-pair');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],2);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[30,1],[48,9]],[[30,9]]]);self.assertEqual(p['lessonPlan']['targets'],[[12,9],[21,9],[31,9],[49,9]])
        self.assertEqual(f['acceptedReviewSHA256'],'d47bf0a67a8f95c12477d5ba8ae8fabdf23835c283bd9f3f99b21fc1997646df')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['lockedPair'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'][1][0][0]=48;p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='locked-pair')


class NakedTriplePlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_first_cell_and_single_only_tails_keep_all_targets(self):
        expected=[[[[39,1],[49,5],[31,3]],[[39,3],[31,5],[49,1]]],[[[4,1]],[[4,4],[58,6],[22,1]]],[[[37,2],[38,9],[39,6]],[[37,6],[39,9],[38,2]]]]
        for row,branches in zip(fixture()['nakedTriplePlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices']);self.assertEqual(p['techniqueDigits'],sorted(e['pattern']['digits']))
    def test_missing_case_target_note_choice_or_off_triple_digit_rejects(self):
        for row in fixture()['nakedTriplePlans']:
            outside=next(d for d in range(1,10)if d not in row['example']['pattern']['digits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_fill_after_the_goal_and_no_unforced_continuation(self):
        row=copy.deepcopy(fixture()['nakedTriplePlans'][1]);row['plan']['demonstrationBranches'][0].append([22,4])
        with self.assertRaisesRegex(ValueError,'stop at the full goal'):self.admit(row)
        row=copy.deepcopy(fixture()['nakedTriplePlans'][0]);row['plan']['demonstrationBranches'][0][1:]=[[31,3],[49,5]]
        with self.assertRaisesRegex(ValueError,'actual SINGLE'):self.admit(row)


class NakedTripleActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_copies_exhaust_first_cell_with_forced_fills_and_keep_all_targets(self):
        f=fixture()['nakedTriple'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='naked-triple');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],1);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[39,1],[49,5],[31,3]],[[39,3],[31,5],[49,1]]]);self.assertEqual(p['lessonPlan']['targets'],[[30,3],[32,3],[48,1],[50,1]])
        self.assertEqual(f['acceptedReviewSHA256'],'bdf9d9b4830534004504fe2ef39c101a52081dc76ae00a5bd1c55cbad9a80010')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['nakedTriple'];p=json.loads(f['source']['lessonExperience']['recipeText']);p['lessonPlan']['demonstrationBranches'][1][0][0]=31;p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='naked-triple')
    def test_old_focus_digit_triple_animation_is_rejected(self):
        with self.assertRaises(ValueError):self.validate(fixture()['nakedTripleNonexclusiveLegacy'],trusted_slug='naked-triple')


class LockedTriplePlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_first_cell_and_single_only_tails_keep_all_targets(self):
        expected=[[[[34, 3], [43, 9], [52, 6]], [[34, 6], [52, 9]], [[34, 9], [52, 6]]], [[[4, 2], [3, 6], [5, 7]], [[4, 6], [5, 7]], [[4, 7], [5, 6]]], [[[57, 4], [66, 8], [75, 9]], [[57, 9], [75, 8]]]]
        for row,branches in zip(fixture()['lockedTriplePlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices'])
    def test_missing_case_target_note_or_choice_rejects(self):
        for row in fixture()['lockedTriplePlans']:
            outside=next(d for d in range(1,10)if d not in row['plan']['techniqueDigits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_unforced_continuation(self):
        row=copy.deepcopy(fixture()['lockedTriplePlans'][0]);row['plan']['demonstrationBranches'][0][1:]=[[52, 9]]
        with self.assertRaisesRegex(ValueError,'actual SINGLE'):self.admit(row)


class LockedTripleActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_copies_exhaust_first_cell_with_forced_fills_and_keep_all_targets(self):
        f=fixture()['lockedTriple'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='locked-triple');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],1);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[34, 3], [43, 9], [52, 6]], [[34, 6], [52, 9]], [[34, 9], [52, 6]]]);self.assertEqual(p['lessonPlan']['targets'],[[7, 6], [16, 6], [33, 6], [35, 6], [35, 9], [44, 9], [61, 6], [61, 9]])
        self.assertEqual(f['acceptedReviewSHA256'],'eaddb98e742b29a3cae059be7ef7f40e602d8df1b1444806db49aeda52639e33')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['lockedTriple'];p=json.loads(f['source']['lessonExperience']['recipeText']);b=p['lessonPlan']['demonstrationBranches'];b[1][0][0]=next(i for i in range(81)if i!=b[0][0][0]);p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='locked-triple')
    def test_old_focus_digit_animation_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['lockedTripleNonexclusiveLegacy'],trusted_slug='locked-triple')


class HiddenTriplePlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_three_cell_reservation_and_all_focus_positions_keep_full_targets(self):
        for row,length in zip(fixture()['hiddenTriplePlans'],[3,3,3]):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['highlight']['frames'],e['frames']);self.assertEqual(p['highlight']['labels'],e['labels']);self.assertEqual([b[0][0]for b in p['demonstrationBranches']],p['coverage']['positions']);self.assertTrue(all(len(b)==length and b[0][1]==p['focusDigit']for b in p['demonstrationBranches']))
    def test_missing_case_target_or_note_and_post_goal_fill_reject(self):
        for row in fixture()['hiddenTriplePlans']:
            outside=next(d for d in range(1,10)if d not in row['example']['pattern']['digits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['positions'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
        row=copy.deepcopy(fixture()['hiddenTriplePlans'][0]);row['plan']['demonstrationBranches'][0].append([0,1])
        with self.assertRaises(ValueError):self.admit(row)


class HiddenTripleActualV5Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_hidden_triple_has_three_focus_first_copies(self):
        f=fixture()['hiddenTriple'];before=copy.deepcopy(f);packet=self.validate(f,trusted_slug='hidden-triple');self.assertEqual(f,before)
        self.assertEqual(packet['lessonPlan']['coverage']['kind'],'hidden-triple-unit-focus-placements');self.assertEqual(len(packet['lessonPlan']['demonstrationBranches']),3);self.assertTrue(all(b[0][1]==8 for b in packet['lessonPlan']['demonstrationBranches']))

    def test_actual_triple_cannot_drop_a_focus_case_after_reanchoring(self):
        f=fixture()['hiddenTriple'];packet=json.loads(f['source']['lessonExperience']['recipeText']);packet['lessonPlan']['demonstrationBranches'].pop();packet['lessonPlanSHA256']=sha(canon(packet['lessonPlan']));self.reanchor_packet(f,packet)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='hidden-triple')


class XyzWingPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_first_cell_and_single_only_tails_keep_all_targets(self):
        expected=[[[[20, 1], [1, 9]], [[20, 8], [24, 9]], [[20, 9]]], [[[50, 1], [45, 6]], [[50, 6]], [[50, 8], [39, 6]]], [[[1, 1], [10, 4]], [[1, 3], [7, 4]], [[1, 4]]]]
        for row,branches in zip(fixture()['xyzWingPlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices'])
    def test_missing_case_target_note_or_choice_rejects(self):
        for row in fixture()['xyzWingPlans']:
            outside=next(d for d in range(1,10)if d not in row['plan']['techniqueDigits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_unforced_continuation(self):
        row=copy.deepcopy(fixture()['xyzWingPlans'][0]);row['plan']['demonstrationBranches'][0][1:]=[[24, 9]]
        with self.assertRaisesRegex(ValueError,'actual SINGLE'):self.admit(row)


class XyzWingActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_copies_exhaust_first_cell_with_forced_fills_and_keep_all_targets(self):
        f=fixture()['xyzWing'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='xyz-wing');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],1);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[20, 1], [1, 9]], [[20, 8], [24, 9]], [[20, 9]]]);self.assertEqual(p['lessonPlan']['targets'],[[18, 9]])
        self.assertEqual(f['acceptedReviewSHA256'],'c455e94fff7158b1040a2982faf80fa188fa4e8fde3ba356d3b2da7764776529')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['xyzWing'];p=json.loads(f['source']['lessonExperience']['recipeText']);b=p['lessonPlan']['demonstrationBranches'];b[1][0][0]=next(i for i in range(81)if i!=b[0][0][0]);p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='xyz-wing')
    def test_old_focus_digit_animation_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['xyzWingNonexclusiveLegacy'],trusted_slug='xyz-wing')


class WWingPlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_first_cell_and_single_only_tails_keep_all_targets(self):
        expected=[[[[70, 2], [8, 2], [1, 8]], [[70, 8]]], [[[10, 1], [31, 1], [39, 6]], [[10, 6]]], [[[39, 4]], [[39, 9], [78, 9], [51, 4]]]]
        for row,branches in zip(fixture()['wWingPlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices'])
    def test_missing_case_target_note_or_choice_rejects(self):
        for row in fixture()['wWingPlans']:
            outside=next(d for d in range(1,10)if d not in row['plan']['techniqueDigits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_unforced_continuation(self):
        row=copy.deepcopy(fixture()['wWingPlans'][0]);row['plan']['demonstrationBranches'][0][1:]=[[1, 8]]
        with self.assertRaisesRegex(ValueError,'actual SINGLE'):self.admit(row)


class WWingActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_copies_exhaust_first_cell_with_forced_fills_and_keep_all_targets(self):
        f=fixture()['wWing'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='w-wing');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],1);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[70, 2], [8, 2], [1, 8]], [[70, 8]]]);self.assertEqual(p['lessonPlan']['targets'],[[64, 8]])
        self.assertEqual(f['acceptedReviewSHA256'],'7f23836910e773f841f458a3c8cd17bb09f4f2f8987169c5f034557981ff8ca6')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['wWing'];p=json.loads(f['source']['lessonExperience']['recipeText']);b=p['lessonPlan']['demonstrationBranches'];b[1][0][0]=next(i for i in range(81)if i!=b[0][0][0]);p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='w-wing')
    def test_old_focus_digit_animation_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['wWingNonexclusiveLegacy'],trusted_slug='w-wing')


class EmptyRectanglePlanTests(unittest.TestCase):
    def admit(self,row):
        return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_complete_first_cell_and_single_only_tails_keep_all_targets(self):
        expected=[[[[28, 4], [63, 4]], [[28, 8], [31, 4]]], [[[42, 4], [25, 4]], [[42, 6], [36, 4]]], [[[78, 3], [72, 7]], [[78, 7], [56, 7], [45, 7]]]]
        for row,branches in zip(fixture()['emptyRectanglePlans'],expected):
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan']
            self.assertEqual(p['targets'],e['targets']);self.assertEqual(p['demonstrationBranches'],branches);self.assertEqual([b[0]for b in branches],p['coverage']['choices'])
    def test_missing_case_target_note_or_choice_rejects(self):
        for row in fixture()['emptyRectanglePlans']:
            outside=next(d for d in range(1,10)if d not in row['plan']['techniqueDigits'])
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,outside)]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)
    def test_no_unforced_continuation(self):
        row=copy.deepcopy(fixture()['emptyRectanglePlans'][0]);row['plan']['demonstrationBranches'][0][1:]=[[1, 1]]
        with self.assertRaisesRegex(ValueError,'actual SINGLE'):self.admit(row)


class EmptyRectangleActualV6Tests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_copies_exhaust_first_cell_with_forced_fills_and_keep_all_targets(self):
        f=fixture()['emptyRectangle'];before=copy.deepcopy(f);p=self.validate(f,trusted_slug='empty-rectangle');self.assertEqual(f,before)
        self.assertEqual(p['lessonPlan']['index'],1);self.assertEqual(p['lessonPlan']['demonstrationBranches'],[[[28, 4], [63, 4]], [[28, 8], [31, 4]]]);self.assertEqual(p['lessonPlan']['targets'],[[67, 4]])
        self.assertEqual(f['acceptedReviewSHA256'],'975e34872ec6b813089302c87371ab60db95240232f15d92d0f7a8b250fd5e25')
    def test_actual_copy_cannot_change_founding_cell_after_reanchoring(self):
        f=fixture()['emptyRectangle'];p=json.loads(f['source']['lessonExperience']['recipeText']);b=p['lessonPlan']['demonstrationBranches'];b[1][0][0]=next(i for i in range(81)if i!=b[0][0][0]);p['lessonPlanSHA256']=sha(canon(p['lessonPlan']));self.reanchor_packet(f,p)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='empty-rectangle')
    def test_old_focus_digit_animation_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['emptyRectangleNonexclusiveLegacy'],trusted_slug='empty-rectangle')


class TurbotPlanTests(unittest.TestCase):
    def admit(self,row):return v5.lesson.validate_lesson_document(row['plan'],canon(row['example']),proof=lambda s,e:owner.PROOFS[s](e),position=owner.advanced_position,share_grid=owner.share_grid)
    def test_both_conjugate_places_start_the_complete_choice_set(self):
        self.assertEqual([len(r['plan']['demonstrationBranches'])for r in fixture()['turbotPlans']],[2,2,2])
        for row in fixture()['turbotPlans']:
            before=copy.deepcopy(row);self.admit(row);self.assertEqual(row,before);e=row['example'];p=row['plan'];d=e['pattern']['digit']
            self.assertEqual([b[0]for b in p['demonstrationBranches']],p['coverage']['choices']);self.assertEqual(p['coverage']['kind'],'unit-digit');self.assertEqual(p['targets'],e['targets'])
    def test_wrong_end_missing_case_off_digit_extra_fill_or_exclusivity_reject(self):
        for row in fixture()['turbotPlans']:
            for mutate in [lambda p:p['demonstrationBranches'].pop(),lambda p:p['coverage']['choices'].pop(),lambda p:p['demonstrationBranches'][0][0].__setitem__(1,1 if p['focusDigit']!=1 else 2),lambda p:p['demonstrationBranches'][0].append([80,p['focusDigit']]),lambda p:p['coverage'].__setitem__('exclusive',True),lambda p:p['targets'].pop(),lambda p:p['highlight']['labels'].pop()]:
                bad=copy.deepcopy(row);mutate(bad['plan'])
                with self.assertRaises(ValueError):self.admit(bad)

class TurbotCompleteConstraintActualTests(unittest.TestCase):
    validate=PublicV5Tests.validate
    reanchor_packet=PublicV5Tests.reanchor_packet
    def test_actual_turbot_exhausts_column_four_then_fills_the_forced_box_endpoint(self):
        f=fixture()['turbotFish'];before=copy.deepcopy(f);packet=self.validate(f,trusted_slug='turbot-fish');self.assertEqual(f,before)
        self.assertEqual(packet['lessonPlan']['demonstrationBranches'],[[[21,4]],[[75,4],[64,4]]]);self.assertEqual(packet['lessonPlan']['targets'],[[19,4]]);self.assertEqual(packet['lessonPlan']['coverage']['choices'],[[21,4],[75,4]])
    def test_missing_constraint_case_after_reanchoring_is_rejected(self):
        f=fixture()['turbotFish'];packet=json.loads(f['source']['lessonExperience']['recipeText']);packet['lessonPlan']['demonstrationBranches'].pop();packet['lessonPlanSHA256']=sha(canon(packet['lessonPlan']));self.reanchor_packet(f,packet)
        with self.assertRaises(ValueError):self.validate(f,trusted_slug='turbot-fish')

class RetiredNonexclusiveTurbotRejected(unittest.TestCase):
    validate=PublicV5Tests.validate
    def test_retired_real_capture_cannot_claim_complete_constraint_qualification(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['turbotNonexclusiveLegacy'],trusted_slug='turbot-fish')

class RetiredNakedPairNonexclusiveRejected(unittest.TestCase):
    validate=PublicV5Tests.validate
    def test_old_two_position_capture_is_not_complete_cell_qualification(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['nakedPairNonexclusiveLegacy'],trusted_slug='naked-pair')

class RetiredLockedPairNonexclusiveRejected(unittest.TestCase):
    validate=PublicV5Tests.validate
    def test_old_same_digit_two_cell_capture_is_not_complete_cell_qualification(self):
        with self.assertRaisesRegex(ValueError,'Expected recorded lesson protocol'):self.validate(fixture()['lockedPairNonexclusiveLegacy'],trusted_slug='locked-pair')


if __name__ == '__main__': unittest.main()
