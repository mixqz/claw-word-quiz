"""Apply reviewed spelling and static content data amendments without altering stable IDs."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parent.parent
if 'mallang-word-quiz-v18' in (ROOT/'sw.js').read_text():
 raise SystemExit('Historical v15→v16 migration; do not apply over the v18 runtime.')
def patch(name, fn):
 p=ROOT/name;s=p.read_text();p.write_text(fn(s))
def decode(name):
 p=ROOT/name;s=p.read_text();a=s.index('= {')+2;b=s.rindex(';');return p,s,a,b,json.loads(s[a:b])
def encode(p,s,a,b,d):
 p.write_text(s[:a]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+s[b:])
# The source-of-truth reviewed overrides are tracked alongside the app.
overrides=json.loads((ROOT/'tools/content_v16_ko.json').read_text())
def fix_index(s):
 for id,o in overrides.items():
  pat=r'(?m)^    \{ id: '+re.escape(json.dumps(id))+r',.*?\},?$'
  m=re.search(pat,s)
  if not m:raise ValueError(id)
  old=m.group();new=old
  for field,val in o.items():
   pat2=rf'({field}: )"(?:[^"\\]|\\.)*"'
   new,n=re.subn(pat2,lambda m:m[1]+json.dumps(val,ensure_ascii=False),new)
   if n!=1:raise ValueError((id,field,n))
  if 'contentRev' not in new:new=new.replace(' },',', contentRev: 16 },') if new.endswith(' },') else new.replace(' }',', contentRev: 16 }')
  s=s[:m.start()]+new+s[m.end():]
 return s
patch('index.html',fix_index)
# Vocabulary: distinguish actual opposites from paired roles; add context and valid distractors.
p,s,a,b,d=decode('ko-vocab.js')
pairs={'ant-023':('봄','가을','계절'),'ant-024':('여름','겨울','계절'),'ant-025':('남자','여자','짝을 이루는 말'),'ant-027':('아빠','엄마','가족'),'ant-028':('할아버지','할머니','가족'),'ant-083':('가르치다','배우다','서로 대응하는 행동'),'ant-085':('듣다','말하다','서로 대응하는 행동'),'ant-086':('읽다','쓰다','서로 대응하는 행동'),'ant-093':('선생님','학생','학교')}
for x in d['items']:
 if x['id']=='catm-005':x.update(choices=['복숭아','다람쥐','연필'],tip='다람쥐는 동물이에요. 복숭아는 과일, 연필은 도구예요.')
 if x['id'] in pairs:
  first,second,cat=pairs[x['id']]
  x.update(stem=f"'{first}'와 짝을 이루는 말은?",tip=f"'{first}'와 '{second}'는 {cat}에서 서로 짝을 이루는 말이에요.")
 if x['id']=='syn-028':
  x.update(answer='웃음 짓다',choices=['웃음 짓다','닦다','세다'],tip='웃다와 웃음 짓다는 기쁘거나 즐거운 모습을 나타내요.')
 if x['id']=='syn-046':
  x.update(answer='깜짝 놀라다',choices=['깜짝 놀라다','지키다','날다'],tip='갑작스러운 일에 놀랄 때 깜짝 놀라다라고 해요.')
 if x['id']=='syn-084':
  x.update(answer='빈번히',choices=['드디어','빈번히','매우'],tip='자주와 빈번히는 같은 일이 여러 번 반복됨을 뜻해요.')
 if x['id']=='ant-042': x.update(stem="방 안으로 '들어가다'의 반대 행동은?", answer='나오다',tip='방으로 들어가는 것과 방에서 나오는 것은 반대로 움직이는 행동이에요.')
 if '학교 곳' in str(x):
  for k,v in list(x.items()):
   if isinstance(v,str):x[k]=v.replace('학교 곳','학교 시설')
   if isinstance(v,list):x[k]=[z.replace('학교 곳','학교 시설') if isinstance(z,str) else z for z in v]
encode(p,s,a,b,d)
# Reading and diagnosis: facts, questions and key/choice match; contentRev invalidates obsolete narration.
p,s,a,b,d=decode('ko-read.js')
for x in d['passages']:
 if x['id']=='r03':
  x['sentences']=['정원에 해바라기 싹이 자라고 있어요.','어린 해바라기는 자라면서 해의 움직임을 따라 고개를 돌려요.'];x['question']['exp']='어린 해바라기는 자라면서 해의 움직임을 따라 고개를 돌려요.';x['contentRev']=16
 if x['id']=='r24':
  x['sentences'][2]='우리는 안전한 대피로를 찾아 몸을 낮추고 빠져나가는 연습을 했어요.';x['contentRev']=16
 if x['id']=='r32':
  x['question'].update(q='등대의 불빛은 누구에게 도움이 되었나요?',choices=['어두운 바다에서 배를 타던 어부','산에서 나무를 심던 사람','도서관에서 책을 읽던 아이'],answer='어두운 바다에서 배를 타던 어부',exp='어부는 등대 불빛을 보고 바다에서 안전한 길을 찾았어요.');x['contentRev']=16
 if x['id']=='r33':
  x['title']='개미가 만든 댐 (상상 이야기)';x['contentRev']=16
 if x['id']=='r38':
  x['question'].update(q='아이가 매일 화분을 돌본 뒤에는 어떤 일이 생겼나요?',choices=['흙 속에서 작은 싹이 나왔어요','화분이 갑자기 말라 버렸어요','도토리가 돌로 변했어요'],answer='흙 속에서 작은 싹이 나왔어요',exp='아이는 꾸준히 화분을 돌보았고 한 달 뒤 작은 싹이 나왔어요.');x['contentRev']=16
encode(p,s,a,b,d)
p,s,a,b,d=decode('ko-diag.js')
for x in d['items']:
 if x['id']=='d07':x.update(stem="의자에 엉덩이를 대고 몸을 낮추는 행동의 기본형은?",choices=['앉다','안다','안자'])
 if x['id']=='d09':x.update(kind='spell',tip="'닭'은 겹받침 ㄺ을 써요. 홀로 읽으면 [닥], '닭을'은 [달글]로 발음해요.")
encode(p,s,a,b,d)
# Same-pronunciation pairs belong to semantic context, not isolated audio spelling.
for i,pid,word1,word2,skill,label,rule in [
 (5,'e5p72','fir','far','E5:ir-ar','ir ↔ ar','fir의 ir는 /fɜr/의 모음, far의 ar은 /fɑr/의 모음으로 소리가 달라요.'),
 (6,'e6p43','knot','knock','E6:cx:knot-knock','knot ↔ knock','knot과 knock은 첫 k를 소리 내지 않아요. 끝소리는 각각 /t/와 /k/예요.')]:
 p,s,a,b,d=decode(f'en-audio-e{i}.js')
 for x in d['pairs']:
  if x['id']==pid:x.update(a=word1,b=word2,skill=skill,skillLabel=label,rule=rule,kind='contrast',focus='contrast',diff=-1,focusLen=0)
 for n,x in enumerate([q for q in d['questions'] if q['pairId']==pid]):
  w,other=(word1,word2) if n==0 else (word2,word1)
  x.update(id=pid+':'+w,target=w,other=other,skill=skill,kind='contrast',focus='contrast',focusLen=0,diff=-1)
 d['skillLabels'][skill]=label
 # keep existing formatting conventions for readable stage source
 p.write_text(s[:a]+json.dumps(d,ensure_ascii=False,indent=1)+s[b:])
# Safety: revise child actions and fallback illustrations where the original picture conflicts.
p,s,a,b,d=decode('play-games-data.js')
edits={
'sf_cross_green':('초록불이 켜진 뒤 멈춰 선 차를 확인하고 횡단보도를 건너요','초록불이어도 차가 완전히 멈췄는지 확인해야 해요.','멈추고 왼쪽·오른쪽·다시 왼쪽을 살핀 뒤 보호자와 건너요.'),
'sf_seatbelt':('차에 탈 때 몸에 맞는 안전장치와 안전벨트를 사용해요','몸에 맞는 안전장치가 충돌 때 몸을 보호해요.','보호자가 알맞은 카시트나 안전벨트를 설치하고 확인해요.'),
'sf_wet_outlet':('젖은 손으로 콘센트를 만져요','콘센트를 직접 만지면 감전될 수 있어요.','콘센트에 손이나 물건을 넣지 말고 이상이 있으면 어른에게 알려요.'),
'sf_hot_pot':('뜨거운 냄비를 맨손으로 잡아요','뜨거운 냄비는 화상을 입힐 수 있어요.','뜨거운 냄비 가까이 가지 말고 도움을 어른에게 부탁해요.'),
'sf_wet_floor':('욕실 바닥이 젖어 있으면 미끄러지지 않게 조심해요','젖은 바닥은 미끄러워요.','뛰지 말고 천천히 움직이며 어른에게 바닥의 물기를 알려요.'),
'sf_lifeguard':('물놀이할 때는 보호자인 어른과 안전요원이 있는 곳에서 놀아요','어른의 가까운 보호와 안전한 장소가 중요해요.','보호자와 함께하고 몸에 맞는 구명조끼를 착용해요.'),
'sf_pool_warmup':('물에 들어가기 전에 보호자와 준비운동을 해요','준비운동과 안전수칙은 물놀이 사고를 줄이는 데 도움을 줘요.','준비운동 후 보호자와 함께 안전한 곳에서 놀아요.'),
'sf_deep_water':('깊은 물에 혼자 들어가요','물의 깊이와 흐름은 겉으로 알기 어려워 위험해요.','깊거나 물살이 빠른 곳에는 들어가지 않아요. 안전한 곳에서 보호자와 구명조끼를 착용하고 놀아요.'),
'sf_dog_permission':('반려동물을 만지기 전에 보호자와 주인에게 허락을 받아요','허락을 받아도 동물이 불편해하면 만지지 않아야 해요.','보호자와 주인에게 확인하고 동물이 피하면 그대로 두어요.'),
'sf_fire_low':('불이 나고 안전한 대피로가 있으면 몸을 낮추고 바로 대피해요','연기를 만나면 낮은 자세로 안전한 대피로를 따라 나가야 해요.','불이 나면 알리고 대피할 수 있는 안전한 길로 지체 없이 나가요. 길이 막히면 안전한 공간에서 도움을 요청해요.'),
'sf_fire_stairs':('불이 났을 때 안전한 계단 대피로를 확인하고 밖으로 나가요','안전한 계단으로 대피하면 엘리베이터에 갇힐 위험을 피할 수 있어요.','연기나 불길로 막힌 길은 피하고 안전한 곳에서 어른과 119의 안내를 따라요.'),
'sf_119_call':('불이 나거나 사람이 크게 다치면 안전한 곳에서 119에 도움을 요청해요','119는 긴급 구조와 구급 도움을 받을 수 있어요.','긴급한 상황에는 안전한 곳에서 어른에게 알리고 119에 신고해요.'),
'sf_gas_switch':('가스 냄새가 나면 불이나 전기 스위치를 켜요','가스가 새는 곳에서 불꽃이 생기면 위험해요.','불이나 전기 스위치를 만지지 말고 안전한 곳에서 어른에게 알려요.'),
'sf_gas_window':('가스 냄새가 나면 불과 전기 스위치를 만지지 않고 밖으로 나가 어른에게 알려요','가스가 새는 곳에서 전기 스위치를 조작하는 것은 위험해요.','어린이는 직접 기구를 만지지 말고 안전한 곳에서 어른에게 알려요.'),
'sf_prank_119':('장난으로 119에 전화해요','장난전화는 실제 긴급한 도움을 늦출 수 있어요.','119는 불이 나거나 크게 다친 긴급 상황에 이용해요.'),
}
for x in d['safety']:
 if x['id'] in edits:
  x['situation'],x['why'],x['rule']=edits[x['id']];x['contentRev']=16
for x in d['shape']:
 if x['id']=='sh_h_feat_rhombus':x['why']='이 그림은 네 변이 같고 각이 직각이 아닌 마름모예요. 정사각형도 네 변이 같은 특별한 마름모예요.'
 if x['id']=='sh_h_comb_square':x.update(prompt='똑같은 직각이등변삼각형 2개를 빗변끼리 붙이면?',why='두 직각이등변삼각형을 빗변끼리 마주 붙이면 네 변이 같은 정사각형이 돼요.')
 if x['id']=='sh_m_comb_diamond':x.update(prompt='똑같은 정삼각형 2개를 한 변끼리 마주 붙이면?',why='정삼각형 두 개를 한 변끼리 붙이면 바깥의 네 변이 같은 마름모가 돼요.')
 if x['id']=='sh_h_comb_sq2':x.update(prompt='가로가 세로의 2배인 직사각형을 가로 가운데에서 세로로 자르면?',why='가로를 반으로 나누면 가로와 세로가 같은 정사각형 두 개가 돼요.')
 if x['id']=='sh_e_feat_star':x['why']='이 별 모양은 바깥으로 뾰족한 부분이 다섯 개예요.'
 if x['id']=='sh_m_feat_rect':x['why']='직사각형은 네 각이 직각이고, 이 그림에서는 가로가 세로보다 길어요.'
 if x['id'] in ('sh_h_comb_square','sh_m_comb_diamond','sh_h_comb_sq2'):x['contentRev']=16
for x in d['story']:
 if x['id']=='st_wash':x['cuts'][2]['cap']='물로 헹군 뒤 수건으로 닦아요';x['contentRev']=16
 if x['id']=='st_morning':
  x['title']='준비하고 학교에 가요';x['allowOrders']=[[0,1,2],[1,0,2]];x['contentRev']=16
 if x['id']=='st_apple':x['cuts'][1]['cap']='어른이 도마에서 잘라 줘요';x['contentRev']=16
 if x['id']=='st_cake':x['cuts'][1]['cap']='어른이 반죽을 오븐에 넣어요';x['contentRev']=16
 if x['id']=='st_birthday':
  x['cuts'][1]['cap']='어른이 케이크에 촛불을 켜요';x['contentRev']=16
encode(p,s,a,b,d)
