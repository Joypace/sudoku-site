"""Public production-vector contract. Generic XML/XSS/font/SMIL checks stay owning.

The builder supplies example.productionCapture from private qualified receipts;
this module checks equality, not authenticity of self-declared receipt hashes.
"""
import base64
import binascii
import hashlib
import math
import re

SVG = 'http://www.w3.org/2000/svg'
ARTWORK = {
 'assets/badges/surge.webp': ('73e24f8e995e6c23cd2943e25682c58ed9e731b323eff2120e102985650cf643',128,106),
 'assets/ui/surge-precious.webp': ('a9be3bc616a8f8741861d499f426124d7f0528b59be9721357147a053e375700',505,467),
 'assets/ui/membership/diamond.webp': ('31fcad2b38d803dfdc3dcdc3703eb5daf99f10d1d1f46b1fd79ed2e3cd2e33ff',256,192),
 'assets/content/journey/ui/scroll.webp': ('2296891ee8c7f8b82b1897f4e04c0de82c7aaea670cf5b000c92eb8912258d23',122,179),
 'assets/ui/potion.webp': ('e3fa9a7a07107e414495de3846e40a8795750a2b9bc59e9740cb3a2c1d0a26de',93,128),
 'assets/badges/ice.webp': ('0df5285581ee4c5807501f33f19e8d454d8fc29d7167af0c8cd6f0aaa2406ed1',128,147),
 'assets/content/tips/finger.webp': ('6b240dcfda9a4913d40e476513f29705683442f8cd896139ac72b94befe417d5',256,250),
 'assets/content/tips/finger-2.webp': ('ce4f843d1b4a955723a1d192552ff202631923d3d6f957c450df6384dbd80d74',235,256),
 'assets/content/tips/finger-3.webp': ('fbd6ad9f951db22de32cef5df1df506c6c45de46c0a3020281f4d90b672075b6',248,256),
}
CAPTURE_KEYS = {'surface','method','viewport','harnessSHA256','recordingSHA256','traceSHA256'}
ID = re.compile(r'[A-Za-z_][A-Za-z0-9_.:-]*\Z')
URL = re.compile(r'url\(\s*[\"\']?#([A-Za-z_][A-Za-z0-9_.:-]*)[\"\']?\s*\)', re.I)


def validate(root, source, example, require):
 """Validate an already safely parsed SVG and its generic-checked metadata."""
 require(type(source) is dict and source.get('kind') == 'production-vector', 'Production vector kind required')
 capture = source.get('capture')
 require(type(capture) is dict and set(capture) == CAPTURE_KEYS, 'Invalid production capture schema')
 require(capture['surface'] == 'EnginePlayScreen' and capture['method'] == 'retained-native-vector', 'Actual retained production screen required')
 require(type(capture['viewport']) is list and len(capture['viewport']) == 2 and all(type(v) is int for v in capture['viewport']) and capture['viewport'] == [390,844], 'Invalid production viewport')
 for name in ['harnessSHA256','recordingSHA256','traceSHA256']:
  require(type(capture[name]) is str and re.fullmatch('[a-f0-9]{64}',capture[name]) is not None, 'Invalid production capture hash')
 require(type(example.get('productionCapture')) is dict and capture == example['productionCapture'], 'Production capture anchor mismatch')
 require(type(source.get('fullScreenRasterFrames')) is int and source['fullScreenRasterFrames'] == 0 and source.get('strictZeroImages') is False, 'Only vectors with original artwork allowed')
 require(root.tag == '{'+SVG+'}svg' and root.get('viewBox') == '0 0 390 844', 'Invalid production SVG geometry')
 try:
  duration = float(root.get('data-duration',''))
 except (ValueError,TypeError):
  duration = float('nan')
 require(math.isfinite(duration) and duration > 0, 'Invalid production animation duration')

 descriptors = source.get('originalArtwork')
 require(type(descriptors) is list and len(descriptors) <= len(ARTWORK), 'Invalid original artwork descriptors')
 declared = {}; paths = set()
 for art in descriptors:
  require(type(art) is dict and set(art) == {'asset','sha256','width','height'}, 'Invalid original artwork descriptor schema')
  path = art['asset']
  require(type(path) is str and path in ARTWORK and path not in paths, 'Unknown/duplicate original artwork')
  paths.add(path)
  digest,width,height = ARTWORK[path]
  require(art['sha256'] == digest and type(art['width']) is int and type(art['height']) is int and (art['width'],art['height']) == (width,height), 'Original artwork source mismatch')
  declared['original-'+hashlib.sha256(path.encode()).hexdigest()[:16]] = (digest,width,height)

 nodes = list(root.iter()); parents = {child:node for node in nodes for child in node}
 ids = {}; edges = {node:[] for node in nodes}; used_images = set()
 for node in nodes:
  identifier = node.get('id')
  if identifier is not None:
   require(ID.fullmatch(identifier) is not None and identifier not in ids, 'Duplicate/invalid SVG ID')
   ids[identifier] = node
  edges[node].extend(list(node))
 for node in nodes:
  tag = node.tag.rsplit('}',1)[-1]
  for name,value in node.attrib.items():
   local = name.rsplit('}',1)[-1]
   refs = []
   if local == 'href':
    if tag == 'image':
     require(name == 'href', 'Original image must use canonical href')
    else:
     require(value.startswith('#') and ID.fullmatch(value[1:]) is not None, 'Nonlocal vector reference')
     refs.append(value[1:])
   if 'url(' in value.lower():
    matches = list(URL.finditer(value))
    require(bool(matches) and 'url(' not in URL.sub('',value).lower(), 'Invalid local vector resource')
    refs.extend(m.group(1) for m in matches)
   if local in {'aria-labelledby','aria-describedby'}:
    refs.extend(value.split())
   for ref in refs:
    require(ref in ids, 'Dangling SVG reference')
    edges[node].append(ids[ref])
  if tag == 'image':
   identifier = node.get('id')
   require(identifier in declared and identifier not in used_images and parents.get(node) is not None and parents[node].tag == '{'+SVG+'}defs', 'Images must be unique original definitions')
   require(set(node.attrib) == {'id','width','height','href'}, 'Unexpected original image attributes')
   digest,width,height = declared[identifier]
   require(node.get('width') == str(width) and node.get('height') == str(height), 'Original image dimensions mismatch')
   uri = node.get('href','')
   require(re.fullmatch(r'data:image/webp;base64,[A-Za-z0-9+/]+={0,2}',uri) is not None, 'Only original WebP bytes allowed')
   try:
    data = base64.b64decode(uri.split(',',1)[1],validate=True)
   except (ValueError,binascii.Error):
    require(False,'Invalid original artwork encoding'); return
   require(base64.b64encode(data).decode() == uri.split(',',1)[1] and hashlib.sha256(data).hexdigest() == digest, 'Original artwork bytes mismatch')
   used_images.add(identifier)
 require(used_images == set(declared), 'Artwork descriptors/images mismatch')
 # Containment plus reference edges catches use/gradient/mask recursion too.
 colors = {}
 def visit(node):
  require(colors.get(node) != 1, 'Cyclic SVG reference')
  if colors.get(node) == 2:return
  colors[node] = 1
  for child in edges[node]:visit(child)
  colors[node] = 2
 visit(root)
 def visible_vector(node, hidden=False):
  tag = node.tag.rsplit('}',1)[-1]
  try:alpha=float(node.get('opacity','1'))
  except (ValueError,TypeError):alpha=float('nan')
  require(math.isfinite(alpha) and 0<=alpha<=1,'Invalid static production opacity')
  hidden = hidden or tag in {'defs','clipPath','mask','filter','metadata','style','title'} or node.get('display') == 'none' or alpha==0
  if not hidden and tag == 'text' and ''.join(node.itertext()).strip():return True
  if not hidden and tag == 'path' and node.get('d','').strip():return True
  return any(visible_vector(child,hidden) for child in node)
 require(visible_vector(root), 'Missing meaningful production vectors')
