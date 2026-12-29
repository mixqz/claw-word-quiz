"""Export the current static content review ledger (no child records).
python tools/export_content_ledger.py /tmp/cwq-content-ledger.csv
Source runtime bundles remain canonical; this is a review queue, not proof of expert approval.
"""
import csv,json,sys
from pathlib import Path
from test_content_v16 import data,spell
ROOT=Path(__file__).resolve().parent.parent
rows=[]
def add(subject,mode,id,level,prompt,answer,choices,explain,source,rev=0,image='',audio='',skill='',complete=''):
    rows.append(dict(subject=subject,mode=mode,id=id,level=level,skill=skill,prompt=prompt,answer=answer,choices=json.dumps(choices,ensure_ascii=False),completed_sentence=complete,explanation=explain,source=source,image_id=image,audio_key=audio,content_rev=rev or 0,review_status='revised_candidate' if rev else 'structural_check_only'))
for x in spell():
    add('ko','spell',x['id'],x['level'],x['sentence'],x['answer'],[x['answer'],x['wrong']],x['tip'],'index.html',x.get('contentRev',0),x.get('img',''),'w.'+x['id'],x['cat'],x['sentence'].replace('___',x['answer']))
for x in data('ko-vocab.js')['items']:
    add('ko','vocab',x['id'],x['level'],x['stem'],x['answer'],x['choices'],x['tip'],'ko-vocab.js',x.get('contentRev',0),skill=x['rel'])
for x in data('ko-read.js')['passages']:
    for i,q in enumerate(x['questions']):
        add('ko','read',x['id']+':'+str(i+1),x['level'],' '.join(x['sentences'])+' / '+q['q'],q['answer'],q['choices'],q.get('tip',q.get('explain','')),'ko-read.js',18 if i or x.get('contentRev') else 0,audio='local Korean TTS' if x.get('contentRev') or i else 'r.'+x['id'],skill='reading comprehension')
for x in data('ko-diag.js')['items']:
    add('ko','diagnosis',x['id'],x['tier'],x['stem'],x['answer'],x['choices'],x['tip'],'ko-diag.js',skill=x['kind'])
for stage in range(7):
    f=f'en-audio-e{stage}.js';d=data(f);lev=f'E{stage}'
    for x in d.get('letters',[])+d.get('phonemes',[]):
        add('en','phonics',str(x.get('id',x['letter'])),lev,x['cue'],x['letter'],[],x['desc'],f,audio=f+':'+str(x['start']),skill=x['skill'])
    for w,x in d.get('words',{}).items():
        add('en','word',w,lev,w,x['ko'],[],x['ipa'],f,image=x.get('img',''),audio=f+':'+str(x['start']))
    for x in d.get('pairs',[]):
        add('en','minimal_pair',x['id'],lev,x.get('preview',x.get('focus','')),[x['a'],x['b']],[x['a'],x['b']],x.get('rule',''),f,16 if x['id'] in ('e5p72','e6p43') else 0,skill=x['skill'],audio=f)
    for i,x in enumerate(d.get('sentences',[])):
        add('en','sentence',x.get('id',str(i)),lev,x.get('text',x.get('sentence','')),x.get('ko',''),[],str(x.get('rule','')),f,audio=f+':'+str(x.get('start','')))
for w,x in data('en-audio-hw.js')['words'].items():
    add('en','heartword',w,x['level'],w,w,[],x['tip'],'en-audio-hw.js',audio='en-audio-hw.js:'+str(x['start']),skill=x['skill'])
for x in data('en-pic-data.js')['items']:
    add('en','picture_word',x['w'],x['tier'],x['ko'],x['w'],[],x['ipa'],'en-pic-data.js',16 if x['w'] in {'hug','stir','tail','paw','knee','plate','straw','seed'} else 0,image=x['img'],audio='pic:'+x['w'],skill=x['topic'])
d=data('play-games-data.js')
for x in d['shape']:
    add('play','shape',x['id'],x['tier'],x['prompt'],x['answer'],x['choices'],x['why'],'play-games-data.js',x.get('contentRev',0),skill=x['type'])
for x in d['story']:
    add('play','story',x['id'],x['tier'],x['title'],x.get('allowOrders',[[0,1,2]]),[c['cap'] for c in x['cuts']],'순서에 맞게 배열','play-games-data.js',x.get('contentRev',18 if x.get('art')=='vector' else 0),image=x['id'])
for x in d['safety']:
    add('play','safety',x['id'],x['tier'],x['situation'],x['answer'],['O','X'],x['why']+' / '+x['rule'],'play-games-data.js',x.get('contentRev',0),image=x['id'],audio='safety.'+x['id'],skill=x['cat'])
for x in data('toddler-play-data.js')['size']:
    add('play','size',x['id'],x['tier'],x['prompt'],x['ask'],[c['v'] for c in x['items']],x['label'],'toddler-play-data.js',18 if x['id'].startswith('sz_v18') else 0,skill=x['kind'])
# Dynamic math: record one row per generator skill, independently exercised by the numerical oracle.
import quickjs
ctx=quickjs.Context();ctx.eval('var window={};');ctx.eval((ROOT/'math-units.js').read_text())
units=json.loads(ctx.eval('JSON.stringify(window.CWM_UNITS.units)'))
for u in units:
    for skill in u['skills']:
        add('ma','generated_skill',skill['key'],u['group'],skill['label'],'computed by generator',[],u.get('desc',''),'math-units.js / math-engine.js',18 if u.get('no',0)>=27 else 0,skill=u['id'])
keys=[(x['subject'],x['mode'],x['level'],x['id']) for x in rows]
assert len(keys)==len(set(keys)), 'duplicate ledger key'
# Missing explanations and metadata deliberately remain visible for human review.
with open(sys.argv[1], 'w', encoding='utf-8-sig', newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
print(f'{len(rows)} records, review statuses are candidates, not approvals')
