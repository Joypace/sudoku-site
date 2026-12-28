"""Regression cases for the public learning namespace and export admission."""
from pathlib import Path
import importlib.util,unittest,tempfile,json,shutil,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('lesson_contract',ROOT/'tools/validate_lessons.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Contract(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(prefix='lesson-contract-');self.root=Path(self.temp.name);self.learn=self.root/'learn';self.folder=self.learn/'x-wing';self.folder.mkdir(parents=True)
  for name in ['index.html','learn.css','learn.js']:(self.learn/name).write_text('test')
  (self.folder/'index.html').write_text('test');self.manifest=json.loads((ROOT/'learn/manifest.json').read_text());self.manifest['lessons']=[x for x in self.manifest['lessons'] if x['slug']=='x-wing'];self.cases=json.loads((ROOT/'learn/x-wing/examples.json').read_text())
  # The level-based catalogue adds one required, canonical public data file.
  shutil.copyfile(ROOT/'learn/curriculum.json',self.learn/'curriculum.json')
  for n,c in enumerate(self.cases,1):
   data=(ROOT/f'learn/x-wing/example-{n}.json').read_bytes();(self.folder/f'example-{n}.json').write_bytes(data)
   # Migrated routes must use their current, source-bound production vectors.
   # Keeping the real export makes every mutation test start from valid input.
   shutil.copyfile(ROOT/f'learn/x-wing/example-{n}.svg',self.folder/f'example-{n}.svg')
  self.write()
 def tearDown(self):self.temp.cleanup()
 def write(self):
  (self.learn/'manifest.json').write_text(json.dumps(self.manifest));(self.folder/'examples.json').write_text(json.dumps(self.cases))
 def reject(self,text):
  with self.assertRaisesRegex(ValueError,text):module.validate(self.root)
 def test_valid_native_format_and_current_real_exports(self):
  self.assertEqual(len(module.validate(self.root)),13)
  lessons=json.loads((ROOT/'learn/manifest.json').read_text())['lessons'];self.assertEqual(len(module.validate(ROOT)),5+sum(2+2*len(x['examples']) for x in lessons))
 def test_cli_learn_argument_validates_its_manifest_instead_of_skipping_the_tree(self):
  inventory=subprocess.run([sys.executable,'-B',str(ROOT/'tools/validate_lessons.py'),str(self.root)],capture_output=True,text=True,check=True)
  paths=json.loads(inventory.stdout);self.assertEqual(len(paths),13);self.assertIn('learn/x-wing/example-1.svg',paths)
  (self.learn/'manifest.json').write_text('not valid JSON')
  result=subprocess.run([sys.executable,'-B',str(ROOT/'tools/validate_lessons.py'),str(self.learn)],capture_output=True,text=True)
  self.assertNotEqual(result.returncode,0)
  self.assertIn('Expecting value',result.stderr)
  self.learn.rename(self.root/'real');self.learn.symlink_to(self.root/'real',target_is_directory=True)
  linked=subprocess.run([sys.executable,'-B',str(ROOT/'tools/validate_lessons.py'),str(self.learn)],capture_output=True,text=True)
  self.assertNotEqual(linked.returncode,0);self.assertIn('symlink',linked.stderr)
 def test_search_rejects_painter_only_capture_provenance(self):
  example=json.loads((ROOT/'learn/brute-force/examples.json').read_text())[0]
  scenario=ROOT/'learn/brute-force/example-1.json'
  meta={'app':'1d3fa459e04d2ddbc5fcba8344fec78474af8c93','content':'b7794cfad7e427e85d4a302130dee5a98b9f4b90','productDirty':False,'story':{'sha256':hashlib.sha256(scenario.read_bytes()).hexdigest()}}
  exported=self.root/'painter-only.svg'
  exported.write_text('<svg xmlns="http://www.w3.org/2000/svg" data-duration="1"><metadata>'+json.dumps(meta)+'</metadata></svg>')
  with self.assertRaisesRegex(ValueError,'production play screen'):
   module.check_svg(exported,scenario,example)
  meta.update(capture={'surface':'EnginePlayScreen','method':'RenderRepaintBoundary.toImage','viewport':[390,844],'harnessSHA256':'a'*64,'recordingSHA256':'b'*64},rasterLayers=['full production play screen'])
  exported.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 844" data-duration="1"><metadata>'+json.dumps(meta)+'</metadata></svg>')
  with self.assertRaisesRegex(ValueError,'production play screen vector export'):
   module.check_svg(exported,scenario,example)
 def test_same_publication_date_is_valid_but_duplicate_slug_is_not(self):
  lessons=json.loads((ROOT/'learn/manifest.json').read_text())['lessons'];dates=[x['published'] for x in lessons];self.assertLess(len(set(dates)),len(dates));module.validate(ROOT)
  self.manifest['lessons'].append(dict(self.manifest['lessons'][0]));self.write();self.reject('duplicate')
 def test_root_and_descendant_symlinks_rejected_before_reads(self):
  self.learn.rename(self.root/'real');self.learn.symlink_to(self.root/'real',target_is_directory=True);self.reject('symlink');self.learn.unlink();(self.root/'real').rename(self.learn);p=self.folder/'example-1.json';p.rename(self.root/'outside.json');p.symlink_to(self.root/'outside.json');self.reject('symlinks')
 def test_wrong_share_grid_and_provenance_rejected(self):
  original=self.cases[0]['shareURL'];self.cases[0]['shareURL']=self.cases[1]['shareURL'];self.write();self.reject('Share link');self.cases[0]['shareURL']=original;self.cases[0]['scenarioSHA256']='0'*64;self.write();self.reject('provenance')
 def test_hidden_or_malformed_setup_rejected(self):
  p=self.folder/'example-1.json';d=json.loads(p.read_text());d['setup']='';p.write_text(json.dumps(d));self.reject('hidden setup')
 def test_svg_css_and_animation_url_bypasses_rejected(self):
  p=self.folder/'example-1.svg';original=p.read_text()
  for fragment in ['<style>@im\\70ort "https://example.test/a.css";</style>','<image href="#frame"><set attributeName="href" to="https://example.test/a.svg" begin="0s" fill="freeze"/></image>','<image href="https://example.test/a.png"/>','<g onload="alert(1)"/>','<rect fill="URL(https://example.test/a.svg#paint)"/>','<g style="fill:u\\72l(https://example.test/a.svg#x)"/>','<use xml:base="https://example.test/a.svg" href="#frame"/>','<?xml-stylesheet type="text/css" href="https://example.test/a.css"?>']:
   with self.subTest(fragment=fragment):p.write_text(original.replace('</svg>',fragment+'</svg>'));self.reject('Unsupported|External|forbidden')
 def test_reserved_slugs_ids_and_extra_files_rejected(self):
  self.manifest['lessons'][0]['slug']='index';self.write();self.reject('slug');self.manifest['lessons'][0]['slug']='x-wing';self.manifest['lessons'][0]['examples'][0]['id']='different';self.write();self.reject('ID');self.manifest['lessons'][0]['examples'][0]['id']='example-1';self.write();(self.learn/'private.key').write_text('harmless-test-marker');self.reject('Unapproved')
 def test_advanced_example_rejects_hidden_single_without_naked_single(self):
  # This valid X-Wing has a hidden 9, while every blank still has 2+ notes.
  example={'orientation': 'rows', 'digit': 9, 'bases': [5, 6], 'covers': [2, 7], 'corners': [47, 52, 56, 61], 'targets': [29, 34, 74, 79], 'branches': [[47, 61], [52, 56]], 'grid': '967000000008001907004703000400000000086900270570000006640800002700009618800306000'}
  with self.assertRaisesRegex(ValueError,'forced single'):module.xwing(example)
 def test_advanced_export_requires_initial_dilemma_runtime_assertion(self):
  p=self.folder/'example-1.json';data=json.loads(p.read_text());data['expected'].pop('initialStatus',None);p.write_text(json.dumps(data));self.reject('Dilemma runtime assertion')
 def test_advanced_example_rejects_the_previous_definite_start(self):
  old={'grid':'532790010007000500010205407108000004964020070000069000700906001080152703001340000','orientation':'rows','digit':9,'bases':[2,7],'covers':[2,7],'corners':[20,25,65,70],'targets':[16,34,79],'branches':[[20,70],[25,65]]}
  with self.assertRaisesRegex(ValueError,'forced single'):module.xwing(old)
 def test_duplicate_and_unproved_examples_rejected(self):
  self.cases[1]['grid']=self.cases[0]['grid'];self.write();self.reject('different');self.cases=json.loads((ROOT/'learn/x-wing/examples.json').read_text());self.cases[0]['targets']=[self.cases[0]['corners'][0]];self.write();self.reject('eliminations')
if __name__=='__main__':unittest.main()
