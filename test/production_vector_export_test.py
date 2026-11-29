"""Portable owning tests: copy to Site/test; no private files or captures needed.

The tiny positive is a parser-contract fixture, never UI-fidelity evidence.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT/'tools/validate_lessons.py').exists():
 ROOT = Path(__file__).resolve().parents[2]/'sudoku-site'
spec = importlib.util.spec_from_file_location('production_vector_contract',ROOT/'tools/validate_lessons.py')
module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
NS = '{http://www.w3.org/2000/svg}'

class ProductionVectorContract(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.svg=Path(self.temp.name)/'fixture.svg';self.scenario=Path(self.temp.name)/'fixture.json'
  self.scenario.write_text('{}');sha=hashlib.sha256(self.scenario.read_bytes()).hexdigest()
  capture=dict(surface='EnginePlayScreen',method='retained-native-vector',viewport=[390,844],harnessSHA256='a'*64,recordingSHA256='b'*64,traceSHA256='c'*64)
  self.example=dict(slug='brute-force',scenarioSHA256=sha,productionCapture=copy.deepcopy(capture))
  self.source=dict(kind='production-vector',productDirty=False,app='1d3fa459e04d2ddbc5fcba8344fec78474af8c93',content='b7794cfad7e427e85d4a302130dee5a98b9f4b90',story={'sha256':sha},capture=capture,fullScreenRasterFrames=0,strictZeroImages=False,originalArtwork=[])
  self.root=ET.Element(NS+'svg',{'viewBox':'0 0 390 844','data-duration':'1'})
  self.meta=ET.SubElement(self.root,NS+'metadata')
  ET.SubElement(self.root,NS+'path',{'d':'M0 0L10 10','stroke':'#123456'})
 def check(self):
  self.meta.text=json.dumps(self.source);ET.ElementTree(self.root).write(self.svg,encoding='unicode')
  module.check_svg(self.svg,self.scenario,self.example)
 def reject(self,text=None):
  with self.assertRaisesRegex(ValueError,text or '.'):self.check()
 def test_positive_and_display_opacity_transport(self):
  self.check()
  for name,values in [('display',['inline','none']),('opacity',['0','0.5','1'])]:
   for value in values:
    node=ET.SubElement(self.root,NS+'set',{'attributeName':name,'to':value,'begin':'0s','dur':'1s','fill':'remove'})
    self.check();self.root.remove(node)
 def test_zero_opacity_ancestor_does_not_certify_blank_output(self):
  self.root.set('opacity','0.000')
  self.reject('meaningful production vectors')
 def test_forged_anchor_and_wrong_story(self):
  self.source['capture']['traceSHA256']='d'*64;self.reject('anchor')
  self.source['capture']=copy.deepcopy(self.example['productionCapture'])
  self.source['story']['sha256']='0'*64;self.reject('provenance')
 def test_no_raster_or_legacy_painter_fallback(self):
  for kind in [None,'tutorial']:
   self.source['kind']=kind;self.reject('vector')
  self.source['kind']='production-vector';self.source['capture']['method']='RenderRepaintBoundary.toImage';self.reject()
 def test_unknown_art_png_and_forged_descriptors(self):
  defs=ET.SubElement(self.root,NS+'defs')
  image=ET.SubElement(defs,NS+'image',{'id':'original-forged','width':'390','height':'844','href':'data:image/png;base64,YQ=='})
  self.reject()
  image.set('href','data:image/webp;base64,YQ==');self.reject()
  self.source['originalArtwork']=[dict(asset='assets/screen.webp',sha256='0'*64,width=390,height=844)];self.reject()
 def test_duplicate_dangling_cycle_and_external_reference(self):
  for attrs in [{'id':'dup'},{'href':'#missing'},{'id':'cycle','href':'#cycle'},{'href':'https://example.invalid/a.svg'}]:
   nodes=[]
   if attrs.get('id')=='dup':nodes.append(ET.SubElement(self.root,NS+'g',attrs))
   nodes.append(ET.SubElement(self.root,NS+'use',attrs));self.reject()
   for node in nodes:self.root.remove(node)
 def test_smil_other_targets_values_triggers_and_attributes(self):
  for extra in [{'attributeName':'fill','to':'none'},{'attributeName':'x','to':'1'},{'attributeName':'transform','to':'translate(1)'},{'attributeName':'opacity','to':'NaN'},{'attributeName':'opacity','to':'1.1'},{'attributeName':'opacity','to':'-1'},{'begin':'click'},{'href':'#x'}]:
   attrs=dict(attributeName='display',to='inline',begin='0s',dur='1s',fill='remove');attrs.update(extra)
   node=ET.SubElement(self.root,NS+'set',attrs);self.reject();self.root.remove(node)
 def test_generic_xss_font_and_resource_guards_remain(self):
  for tag,attrs,text in [('script',{},''),('g',{'onclick':'x()'},''),('g',{'fill':'url(https://example.invalid/x)'},''),('style',{},'@import "https://example.invalid/a.css";')]:
   node=ET.SubElement(self.root,NS+tag,attrs);node.text=text;self.reject();self.root.remove(node)
 def test_extra_vector_resources_need_local_resolved_references(self):
  defs=ET.SubElement(self.root,NS+'defs')
  for tag in ['mask','linearGradient','radialGradient']:
   ET.SubElement(defs,NS+tag,{'id':tag})
  self.root.find(NS+'path').set('fill','url(#linearGradient)');self.check()
  self.root.find(NS+'path').set('fill','url(#missing)');self.reject('Dangling')

if __name__=='__main__':unittest.main()
