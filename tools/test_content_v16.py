"""Content regression checks against real deployed data and source."""
import json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def data(f):
 s=(ROOT/f).read_text();return json.loads(s[s.index('= {')+2:s.rindex(';')])
def spell():
 import quickjs
 s=(ROOT/'index.html').read_text();return json.loads(quickjs.Context().eval('JSON.stringify('+re.search(r'var QUESTIONS = (\[.*?\]);',s,re.S)[1]+')'))
class Content(unittest.TestCase):
 def test_cloze_suffix(self):
  q=spell();invalid=[x['id'] for x in q if x['answer'].endswith('다') and re.match('[가-힣]',x['sentence'].split('___')[1])]
  self.assertEqual(invalid,[])
 def test_known_wrong_context(self):
  q={x['id']:x for x in spell()}
  self.assertNotIn('멍멍',q['build']['sentence'])
  self.assertNotIn('도서관',q['beg_borrow_v3']['sentence'])
  self.assertNotIn("받침 'ㅌ'",q['bury']['tip'])
  self.assertNotIn('___ 고개',q['sit_hug']['sentence'])
  self.assertNotIn('___이 뾰족',q['tip_end_v3']['sentence'])
 def test_semantic_double_choice(self):
  q=next(x for x in data('ko-vocab.js')['items'] if x['id']=='catm-005')
  self.assertNotIn('독수리',q['choices'])
 def test_english_homophones_not_listening(self):
  for i in range(1,7):
   d=data(f'en-audio-e{i}.js');w={**d['words'],**d.get('extras',{})}
   for p in d['pairs']:
    self.assertNotEqual(w[p['a']]['ipa'],w[p['b']]['ipa'],p['id'])
 def test_english_picture_semantics(self):
  d={x['w']:x for x in data('en-pic-data.js')['items']}
  self.assertNotEqual(d['hug']['img'],'sit_hug')
  self.assertNotEqual(d['stir']['img'],'wet_stir_v3')
 def test_safety_guidance(self):
  q={x['id']:x for x in data('play-games-data.js')['safety']}
  self.assertNotIn('마른 손으로 만지고',q['sf_wet_outlet']['rule'])
  self.assertNotIn('장갑을 끼고 어른과 함께 옮겨요',q['sf_hot_pot']['rule'])
  self.assertNotIn('젖은 수건',q['sf_fire_stairs']['rule'])
  self.assertIn('어른',q['sf_lifeguard']['situation'])
  self.assertNotIn('깊은 물에서는 구명조끼',q['sf_deep_water']['rule'])
 def test_read_diag_render_shuffles(self):
  s=(ROOT/'index.html').read_text();s1=s[s.index('function koOpenRead(rid)'):s.index('function koReadDone()')]
  self.assertRegex(s1,r'shuffle\(')
  s2=s[s.index('function koDiagPickRound()'):s.index('function koRenderDiagQuestion()')]
  self.assertRegex(s2,r'shuffle\(|koVocabCopyItem\(')
if __name__=='__main__':unittest.main()
