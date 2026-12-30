"""Generate an auditable legacy record -> related curriculum practice crosswalk.
This is a topical/route mapping, not item-level evidence or curriculum equivalence.
Run: PYTHONPATH=... python tools/map_legacy_curriculum.py /path/to/output.csv
"""
import csv, json, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
MATH={
 'm_count20':'ma-count','m_bond10':'ma-bond','m_addsub10':'ma-addsub',
 'm_bond_to10':'ma-ten','m_teens_addsub':'ma-ten','m_place100':'ma-place',
 'm_clock_hour':'ma-clock','m_mul_meaning':'ma-multiply','m_times_table':'ma-multiply',
 'm_div_meaning':'ma-divide','m_data_bar':'play-data',
}
def classify(row):
 sub,mode,level,skill=row['subject'],row['mode'],row['level'],row['skill']
 if sub=='ma':
  id=MATH.get(skill)
  return (id,'related_area') if id else ('','not_yet_covered')
 if sub=='ko':
  if mode=='spell':return ('ko-context-spell','related_area')
  if mode=='vocab':return ('ko-meaning','related_area')
  if mode=='read':return ('ko-evidence' if level=='L3' else 'ko-reading','related_area')
  return ('','not_yet_covered')
 if sub=='en':
  if mode=='picture_word':return ('en-listen','related_area')
  if mode=='word' and level=='E1':return ('en-word-read','related_area')
  if mode=='sentence':return ('en-sentence','related_area')
  if mode=='phonics' and level=='E0':return ('en-sound','related_area')
  if mode=='phonics' and level=='E1':return ('en-cvc','related_area')
  if mode=='minimal_pair' and level=='E1':return ('en-cvc','related_area')
  return ('','not_yet_covered')
 if sub=='play':
  id={'shape':'play-shapes','story':'play-story','safety':'play-safety'}.get(mode)
  return (id,'related_area') if id else ('','not_yet_covered')
 return ('','not_yet_covered')
def main():
 with tempfile.TemporaryDirectory() as t:
  source=Path(t)/'ledger.csv'
  subprocess.run([sys.executable,str(ROOT/'tools/export_content_ledger.py'),str(source)],check=True,cwd=ROOT)
  with source.open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
 lessons=set(json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify(require("./curriculum-data").skills.map(x=>x.id)))'],cwd=ROOT,text=True)))
 counts=Counter()
 with open(sys.argv[1],'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['subject','mode','level','legacy_id','legacy_skill','curriculum_anchor','link_status','independent_credit'])
  for row in rows:
   anchor,status=classify(row)
   assert not anchor or anchor in lessons,anchor
   counts[(row['subject'],status)]+=1
   w.writerow([row['subject'],row['mode'],row['level'],row['id'],row['skill'],anchor,status,'never'])
 assert sum(counts.values())==len(rows)
 print('Crosswalk:',len(rows), 'records;',sum(n for (sub,status),n in counts.items() if status=='related_area'),'related;',
       sum(n for (sub,status),n in counts.items() if status=='not_yet_covered'),'uncovered')
 print(dict(counts))
if __name__=='__main__':main()
