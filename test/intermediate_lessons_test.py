"""Public intermediate examples bind named proofs to real App tutorials."""
from pathlib import Path
import copy,json,importlib.util,unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('lesson_rules',ROOT/'tools/validate_lessons.py');rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(rules)
class IntermediateLessons(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.examples={slug:json.loads((ROOT/'learn'/slug/'examples.json').read_text()) for slug in rules.INTERMEDIATE}
  cls.legacy_xy=json.loads((ROOT/'test/fixtures/legacy_xy_story.json').read_text())
  cls.legacy_xyz=cls.legacy_xy['xyz']
 def test_every_original_example_has_a_complete_named_proof_and_bound_native_story(self):
  for slug,cases in self.examples.items():
   self.assertEqual(len(cases),3)
   self.assertEqual(len({c['grid'] for c in cases}),3)
   for n,c in enumerate(cases,1):
    with self.subTest(slug=slug,example=n):
     rules.unique_solution(c['grid']);rules.PROOFS[slug](c)
     story_path=ROOT/'learn'/slug/f'example-{n}.json';story=json.loads(story_path.read_text())
     if slug in rules._lesson_experience_v5.SLUGS:
      # The original theorem remains a certificate; the current demonstration
      # uses the requested focus-digit placement cover and direct highlights.
      rules.check_svg(ROOT/'learn'/slug/f'example-{n}.svg',story_path,{**c,'slug':slug})
     else:rules._stories.validate_story(story,c)
 def test_removing_trials_targets_or_complete_native_premises_is_rejected(self):
  for slug,cases in self.examples.items():
   e=cases[0]
   changes=[('branches',e['branches'][:-1]),('targets',[]),('frames',e['frames'][:-1]),('labels',e['labels'][:-1])]
   for key,value in changes:
    with self.subTest(slug=slug,key=key):
     changed=copy.deepcopy(e);changed[key]=value
     with self.assertRaises(ValueError):rules.PROOFS[slug](changed)
 def test_native_moves_cannot_skip_copies_forced_double_taps_or_overlays(self):
  for slug in ['xy-wing','xyz-wing']:
   # Preserve the exact legacy parser assertions against its published format.
   e=self.legacy_xy['example']if slug=='xy-wing'else self.legacy_xyz['example']
   base=self.legacy_xy['scenario']if slug=='xy-wing'else self.legacy_xyz['scenario']
   for key,value in [('initialStatus','definite'),('boards',1),('validSlots',[]),('slotFills',[]),('overlays',[]),('notes',[]),('fills',[]),('revealFrameCount',0),('revealLabelCount',0)]:
    with self.subTest(slug=slug,key=key):
     changed=copy.deepcopy(base);changed['expected'][key]=value
     with self.assertRaises(ValueError):rules._stories.validate_story(changed,e)
   for operation in ['copy','single','wheel','overlay','strike','extra','early-single','late-releases']:
    with self.subTest(slug=slug,operation=operation):
     changed=copy.deepcopy(base);frames=changed['frames']
     if operation=='copy':next(f for f in frames if f['do']=='tap')['at']={'part':'slot','slot':1}
     if operation=='single':next(f for f in frames if f['do']=='tap' and f.get('count')==2)['at']['note']=1
     if operation=='wheel':next(f for f in frames if f['do']=='ready')['digit']=0
     if operation=='overlay':next(f for f in frames if f['do']=='move' and f['at'].get('part')=='slot')['at']['slot']=2
     if operation=='strike':[f for f in frames if f['do']=='down'][-1]['inputDelay']=0
     if operation=='extra':frames.append({'do':'undo'})
     if operation=='early-single':next(f for f in frames if f['do']=='tap' and f.get('count')==2)['time']=0
     if operation=='late-releases':
      for f in frames:
       if f['do']=='up':f['time']=changed['presentation']['duration']+1000
     with self.assertRaises(ValueError):rules._stories.validate_story(changed,e)
 def test_action_order_movement_completion_and_end_time_are_independent_guards(self):
  e=self.legacy_xy['example'];base=self.legacy_xy['scenario']
  reordered=copy.deepcopy(base);frames=reordered['frames'];up=next(i for i,f in enumerate(frames) if f['do']=='up');release=frames.pop(up);single=next(i for i,f in enumerate(frames) if f['do']=='tap' and f.get('count')==2);frames.insert(single+1,release)
  for n,f in enumerate(frames):f['time']=500+n*2000
  reordered['presentation']['duration']=frames[-1]['time']+2000
  with self.assertRaisesRegex(ValueError,'released overlay in order'):rules._stories.validate_story(reordered,e)
  overlap=copy.deepcopy(base);frames=overlap['frames'];index=next(i for i,f in enumerate(frames) if f['do']=='move');frames[index]['ms']=frames[index+1]['time']-frames[index]['time']+1
  with self.assertRaisesRegex(ValueError,'Finish each movement'):rules._stories.validate_story(overlap,e)
  shortened=copy.deepcopy(base);shortened['presentation']['duration']=shortened['frames'][-1]['time']-1
  with self.assertRaisesRegex(ValueError,'finish its last action'):rules._stories.validate_story(shortened,e)
 def test_current_focus_sequences_reject_wrong_copy_fill_overlay_strike_and_extra_single(self):
  for slug,key in [('xy-wing','xyWing'),('xyz-wing','xyzWing'),('w-wing','wWing'),('empty-rectangle','emptyRectangle'),('turbot-fish','turbotFish')]:
   fixture=json.loads((ROOT/'test/fixtures/accepted_sky1_public.json').read_text())[key];packet=json.loads(fixture['source']['lessonExperience']['recipeText']);plan=packet['lessonPlan'];certificate=packet['theoremCertificate'];base=json.loads(fixture['sceneText']);lesson=rules._lesson_experience_v5.lesson
   rules.PROOFS[slug](certificate);lesson.validate_scenario(base,plan,certificate)
   for operation in ['copy','wheel','overlay','strike','extra-single','wrong-expectation']:
    changed=copy.deepcopy(base)
    if operation=='copy':next(v for v in changed['steps']if v['op']=='copy')['source']=1
    if operation=='wheel':next(v for v in changed['steps']if v['op']=='place')['choice'][1]=0
    if operation=='overlay':next(v for v in changed['steps']if v['op']=='overlay')['target']=1
    if operation=='strike':next(v for v in changed['steps']if v['op']=='strike')['slot']=1
    if operation=='extra-single':changed['steps'].insert(3,{'op':'forced','slot':1,'choice':[14,1]})
    if operation=='wrong-expectation':changed['expected']['notes'].pop()
    with self.subTest(slug=slug,operation=operation),self.assertRaises(ValueError):lesson.validate_scenario(changed,plan,certificate)
 def test_current_xy_actual_pacing_rejects_overlap_and_release_after_video(self):
  fixture=json.loads((ROOT/'test/fixtures/accepted_sky1_public.json').read_text())['xyWing'];source=fixture['source'];timeline=source['productionTimeline'];scene=json.loads(fixture['sceneText']);lesson=rules._lesson_experience_v5.lesson
  lesson.validate_pacing(timeline['actions'],timeline['durationMs'],source['handDeparture'],scene)
  overlap=copy.deepcopy(timeline['actions']);overlap[2]['endUs']=overlap[3]['startUs']+1
  with self.assertRaises(ValueError):lesson.validate_pacing(overlap,timeline['durationMs'],source['handDeparture'],scene)
  late=copy.deepcopy(source['handDeparture']);late['hiddenUs']=timeline['durationMs']*1000+1
  with self.assertRaises(ValueError):lesson.validate_pacing(timeline['actions'],timeline['durationMs'],late,scene)
 def test_current_naked_triple_keeps_focus_cases_named_forced_moves_and_all_targets(self):
  fixture=json.loads((ROOT/'test/fixtures/accepted_sky1_public.json').read_text())['nakedTriple'];packet=json.loads(fixture['source']['lessonExperience']['recipeText']);plan=packet['lessonPlan'];cert=packet['theoremCertificate'];base=json.loads(fixture['sceneText']);lesson=rules._lesson_experience_v5.lesson
  rules.PROOFS['naked-triple'](cert);lesson.validate_scenario(base,plan,cert)
  for operation in ['copy','focus','forced','overlay','strike','extra-fill','expectation','highlight']:
   changed=copy.deepcopy(base)
   if operation=='copy':next(v for v in changed['steps']if v['op']=='copy')['source']=1
   if operation=='focus':next(v for v in changed['steps']if v['op']=='place')['choice'][1]=2
   if operation=='forced':changed['steps'].remove(next(v for v in changed['steps']if v['op']=='forced'))
   if operation=='overlay':next(v for v in changed['steps']if v['op']=='overlay')['target']=1
   if operation=='strike':next(v for v in changed['steps']if v['op']=='strike')['slot']=1
   if operation=='extra-fill':changed['steps'].insert(-1,{'op':'forced','slot':1,'choice':[0,1]})
   if operation=='expectation':changed['expected']['notes'].pop()
   if operation=='highlight':changed['highlight']['labels'].pop()
   with self.subTest(operation=operation),self.assertRaises(ValueError):lesson.validate_scenario(changed,plan,cert)
 def test_current_hidden_triple_keeps_focus_cases_named_forced_moves_and_all_targets(self):
  fixture=json.loads((ROOT/'test/fixtures/accepted_sky1_public.json').read_text())['hiddenTriple'];packet=json.loads(fixture['source']['lessonExperience']['recipeText']);plan=packet['lessonPlan'];cert=packet['theoremCertificate'];base=json.loads(fixture['sceneText']);lesson=rules._lesson_experience_v5.lesson
  rules.PROOFS['hidden-triple'](cert);lesson.validate_scenario(base,plan,cert)
  for operation in ['copy','focus','forced','overlay','strike','extra-fill','expectation','highlight']:
   changed=copy.deepcopy(base)
   if operation=='copy':next(v for v in changed['steps']if v['op']=='copy')['source']=1
   if operation=='focus':next(v for v in changed['steps']if v['op']=='place')['choice'][1]=2
   if operation=='forced':changed['steps'].remove(next(v for v in changed['steps']if v['op']=='forced'))
   if operation=='overlay':next(v for v in changed['steps']if v['op']=='overlay')['target']=1
   if operation=='strike':next(v for v in changed['steps']if v['op']=='strike')['slot']=1
   if operation=='extra-fill':changed['steps'].insert(-1,{'op':'forced','slot':1,'choice':[0,1]})
   if operation=='expectation':changed['expected']['notes'].pop()
   if operation=='highlight':changed['highlight']['labels'].pop()
   with self.subTest(operation=operation),self.assertRaises(ValueError):lesson.validate_scenario(changed,plan,cert)
if __name__=='__main__':unittest.main()
