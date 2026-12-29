import json,re,collections,unittest,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def d(f):
 s=(ROOT/f).read_text();return json.loads(s[s.index('= {')+2:s.rindex(';')])
class Expansion(unittest.TestCase):
 def test_story_and_size_pool(self):
  for data in (d('play-games-data.js')['story'],d('toddler-play-data.js')['size']):
   counts=collections.Counter(x['tier'] for x in data)
   self.assertTrue(all(counts[t]>=18 for t in ('easy','mid','hard')),counts)
   self.assertEqual(len(set(x['id'] for x in data)),len(data))
 def test_shape_and_safety_expanded(self):
  p=d('play-games-data.js')
  self.assertGreaterEqual(len(p['shape']),90);self.assertGreaterEqual(len(p['safety']),60)
  for q in p['shape']:self.assertEqual(q['choices'].count(q['answer']),1,q['id'])
 def test_new_vector_assets(self):
  p=d('play-games-data.js')
  for st in p['story']:
   self.assertEqual(len({c['cap'] for c in st['cuts']}),3,st['id'])
   if st.get('art')=='vector':
    for c in st['cuts']: self.assertTrue(ET.fromstring(c['svg']).tag.endswith('svg'))
  for sf in p['safety']:
   if sf.get('art')=='vector':self.assertTrue(ET.fromstring(sf['svg']).tag.endswith('svg'))
 def test_read_expanded(self):
  p=d('ko-read.js')['passages']
  self.assertGreaterEqual(len(p),60)
  for x in p:
   self.assertGreaterEqual(len(x.get('questions',[])),2,x['id'])
   for q in x['questions']:self.assertEqual(q['choices'].count(q['answer']),1,x['id'])
 def test_listen_picture(self):
  s=(ROOT/'index.html').read_text()
  self.assertIn('function startEnPicListen',s)
  self.assertIn('en-learn-piclisten',s)
if __name__=='__main__':unittest.main()
