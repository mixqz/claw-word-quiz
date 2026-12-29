"""Reviewed v18 content additions. Native SVGs are intentional illustration assets, not fallback gaps."""
import json, math, random
from pathlib import Path
from build_play_data import C,R,EL,PG,PA,LN,svg,sun,cloud,raindrop,leaf_shape,_kid,P
ROOT=Path(__file__).resolve().parent.parent
def load(name):
 p=ROOT/name;s=p.read_text();a=s.index('= {')+2;b=s.rindex(';');return p,s,a,b,json.loads(s[a:b])
def save(p,s,a,b,d):p.write_text(s[:a]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+s[b:])
palette=[P['coral'],P['sky'],P['sun'],P['mint'],P['lav'],P['pink']]
def art_symbol(token):
 """100×100 icon with no labels. Stage-specific states are explicit."""
 code,*args=token.split(':');v=int(args[0]) if args else 0
 if code=='stack':
  return ''.join(R(25,80-i*18,50,16,palette[i%6],3) for i in range(v))
 if code=='cup':
  return PA('M25 13 L35 85 Q50 91 65 85 L75 13 Z',P['white'])+ (R(36,84-16*v,28,16*v,P['water'],2,'none') if v else '')+LN(25,13,75,13)
 if code=='puzzle':
  return R(12,12,76,76,P['white'],8)+''.join(R(15+(i%2)*36,15+(i//2)*36,34,34,palette[i],5) for i in range(v))
 if code=='sand':
  return R(10,78,80,15,P['sand'],6,'none')+('' if v==0 else R(28,50,44,29,P['sand'],3))+('' if v<2 else R(35,25,30,25,P['sand'],2)+PG('35,25 50,10 65,25',P['sand']))
 if code=='banana':
  if v==0:return PA('M20 25 Q35 78 78 28 Q89 74 54 86 Q20 85 20 25Z',P['sun'])
  if v==1:return PA('M42 12 Q33 32 50 65 Q67 39 59 12Z','#F7DBA2')+PA('M50 60 Q10 90 17 42 M50 60 Q90 90 83 42','none',P['sun'],12)
  return PA('M50 43 Q11 91 17 43 M50 43 Q89 91 83 43','none',P['sun'],12)
 if code=='apple':
  if v==0:return C(50,52,32,P['red'])+LN(50,22,51,11,P['brown'],6)+leaf_shape(52,15,.65,-25)
  if v==1:return PA('M20 40 Q30 10 50 28 Q70 10 80 40 Q82 78 50 86 Q18 78 20 40Z','#F6D2A0',P['red'],5)+C(47,48,3,P['brown'],'none')+C(54,56,3,P['brown'],'none')
  return PA('M32 24 Q50 32 68 24 L60 46 Q52 55 60 64 L68 85 Q50 76 32 85 L40 63 Q48 55 40 46Z','#F6D2A0',P['red'],4)+LN(50,25,50,9,P['brown'],5)
 if code=='ice':
  return EL(50,81,39,9,P['water'],'none')+(R(30,22+v*18,40,56-v*20,P['sky'],6) if v<2 else '')+('' if v else sparkle_local(64,28))
 if code=='balloon':
  return EL(50,45,10+v*13,14+v*13,P['coral'])+PA('M50 60 Q35 84 50 96','none',P['brown'],2)
 if code=='pot':
  st=PG('19,55 81,55 69,90 31,90',P['wood'])+R(16,48,68,11,P['brown'],4)
  if v==0:return st+EL(50,46,8,4,P['sand'])
  st+=LN(50,48,50,23 if v==1 else 12,P['leaf'],5)+leaf_shape(44,32,.55,180)+leaf_shape(50,21,.55,-20)
  if v==2:st+=''.join(C(50+13*math.cos(k*math.pi/3),18+13*math.sin(k*math.pi/3),8,P['pink'],'none') for k in range(6))+C(50,18,7,P['sun'])
  return st
 if code=='tree':
  st=R(44,44,12,49,P['brown'],3)+C(50,32,28,P['leaf'])+C(27,43,18,P['leaf'])+C(73,43,18,P['leaf'])
  if v==1:st+=''.join(C(x,y,6,P['pink'],'none') for x,y in [(29,35),(53,26),(70,46)])
  if v==2:st+=''.join(C(x,y,8,P['red']) for x,y in [(29,35),(53,26),(70,46)])
  return st
 if code=='caterpillar':
  if v==0:return LN(16,68,85,68,P['leaf'],8)+''.join(C(22+12*i,53+(i%2)*3,12,P['leaf']) for i in range(5))
  if v==1:return LN(50,9,50,25,P['brown'],4)+EL(50,52,16,31,P['mint'])
  return EL(32,37,22,28,P['lav'])+EL(68,37,22,28,P['pink'])+EL(32,65,19,18,P['pink'])+EL(68,65,19,18,P['lav'])+R(46,23,8,56,P['brown'],4)
 if code=='frog':
  if v==0:return EL(50,55,40,22,P['water'],'none')+''.join(C(25+(i%4)*16,43+(i//4)*16,7,P['white'])+C(25+(i%4)*16,43+(i//4)*16,2,P['ink'],'none') for i in range(8))
  if v==1:return EL(45,45,20,17,P['dark'])+PA('M65 45 Q96 49 82 76','none',P['dark'],8)
  return EL(50,60,31,25,P['leaf'])+C(29,38,12,P['leaf'])+C(71,38,12,P['leaf'])+C(29,36,3,P['ink'],'none')+C(71,36,3,P['ink'],'none')+EL(22,84,16,8,P['leaf'])+EL(78,84,16,8,P['leaf'])
 if code=='sandwich':
  layers=[('#D9A066',70),('#6FBF73',58),('#EE6B6B',47),('#D9A066',35)]
  return ''.join(R(17,y,66,12,col,5) for col,y in layers[:(1,3,4)[v]])
 if code=='bead':
  if v==0:return ''.join(C(22+28*i,35+(i%2)*28,9,palette[i]) for i in range(3))
  if v==1:return PA('M10 54 Q50 78 90 54','none',P['brown'],3)+''.join(C(26+24*i,60,9,palette[i]) for i in range(3))
  return EL(50,51,35,30,'none',P['brown'],3)+''.join(C(50+35*math.cos(i*math.pi/4),51+30*math.sin(i*math.pi/4),8,palette[i%6]) for i in range(8))
 if code=='box':
  base=R(15,40,70,46,P['wood'],3)
  if v==0:return base+PG('15,40 30,15 70,15 85,40',P['sand'])+LN(50,15,50,40)
  if v==1:return base+C(39,47,12,P['red'])+C(62,48,12,P['sky'])
  return base+PG('15,40 30,27 70,27 85,40',P['sand'])+LN(50,27,50,40)+R(46,28,8,58,P['yellow'],1,'none')
 if code=='book':
  if v==0:return R(24,12,52,76,P['lav'],6)+R(30,20,39,18,P['white'],2)
  if v==1:return PG('8,21 48,26 50,88 10,78',P['white'])+PG('48,26 92,21 90,78 50,88',P['white'])+''.join(LN(16,36+10*i,43,40+10*i,P['gray'],2)+LN(56,40+10*i,84,36+10*i,P['gray'],2) for i in range(4))
  return R(24,12,52,76,P['lav'],6)+R(30,20,39,18,P['white'],2)+PG('61,13 68,13 68,46 64,40 61,46',P['coral'],'none')
 if code=='paint':
  if v==0:return R(15,15,70,70,P['white'],4)+LN(22,81,79,22,P['coral'],7)
  if v==1:return R(15,15,70,70,P['white'],4)+C(50,50,25,P['sun'])+LN(20,80,79,22,P['coral'],7)
  return R(15,15,70,70,P['white'],4)+C(48,42,20,P['sun'])+R(23,66,54,10,P['leaf'],3,'none')
 if code=='clock':
  return C(50,50,37,P['white'])+''.join(C(50+29*math.sin(i*math.pi/6),50-29*math.cos(i*math.pi/6),2,P['ink'],'none') for i in range(12))+LN(50,50,50+22*math.sin(v*math.pi/6),50-22*math.cos(v*math.pi/6),P['ink'],5)+LN(50,50,50,18,P['coral'],3)
 if code=='sun':
  return R(0,72,100,28,P['leaf'],0,'none')+sun(16+v*34,62 if v!=1 else 22,13)
 if code=='cloud':
  return cloud(50,25,.75)+(''.join(raindrop(20+i*15,55,.7) for i in range(5)) if v==1 else EL(50,84,38,10,P['water'],'none') if v==2 else '')
 if code=='leaf':
  return LN(50,90,50,37,P['brown'],5)+leaf_shape(29,32,1.2,20,fill=[P['leaf'],P['yellow'],P['brown']][v])
 if code=='brush':
  return R(12,70,76,10,P['wood'],3)+R(28,15,12,55,P['coral'],6)+R(22,8,24,15,P['white'],4)+(''.join(C(40+i*9,28+i*4,6,P['white']) for i in range(v*2)) if v else '')
 if code=='paper':
  if v==0:return R(20,12,60,76,P['white'],3)
  if v==1:return PG('20,13 80,13 80,87',P['sky'])+PG('20,13 20,87 80,87',P['white'])
  return PG('15,50 86,12 61,88 49,60',P['white'])+LN(49,60,86,12)
 if code=='recycle':
  bottle=R(25,18,24,64,P['sky'],8)+R(31,10,12,10,P['blue'],3)
  if v==0:return bottle
  if v==1:return bottle+R(51,40,39,49,P['mint'],3)+LN(49,39,93,39)
  return R(22,25,56,62,P['mint'],5)+LN(19,24,81,24)+PG('50,37 61,49 54,49 54,65 44,65 44,49 38,49',P['white'],'none')
 if code=='shoe':
  base=PA('M13 59 Q30 64 42 37 L69 37 L73 62 Q85 63 90 78 L90 86 L11 86 Z',P['sky'])
  return base+(''.join(LN(42,43+i*6,67,43+i*6,P['white'],2) for i in range(4)) if v>=1 else '')+ (PA('M54 43 Q26 23 40 28 Q58 29 54 43 Q84 22 78 35 Q72 44 54 43','none',P['coral'],3) if v==2 else '')
 if code=='laundry':
  return (R(17,36,66,48,P['wood'],8)+''.join(R(27+i*16,29-i*5,15,22,palette[i],3) for i in range(3)) if v==0 else R(17,10,66,78,P['white'],5)+C(50,52,24,P['sky'])+C(50,52,15,P['water'],'none') if v==1 else LN(8,20,92,20)+''.join(R(12+i*28,21,22,55,palette[i],2) for i in range(3)))
 if code=='gift':
  st=R(20,37,60,52,P['pink'],4)+R(16,28,68,13,P['lav'],3)
  if v>=1:st+=R(46,27,8,62,P['coral'],1,'none')+R(18,53,64,8,P['coral'],1,'none')
  if v>=2:st+=PA('M50 28 Q15 4 32 10 Q50 10 50 28 Q85 4 68 10 Q50 10 50 28','none',P['coral'],5)
  return st
 if code=='snow':
  if v==0:return C(50,68,28,P['white'])
  st=C(50,69,25,P['white'])+C(50,31,17,P['white'])
  if v==2:st+=C(44,28,2,P['ink'],'none')+C(56,28,2,P['ink'],'none')+PG('50,31 65,35 50,38',P['orange'],'none')+R(34,43,32,6,P['coral'],2)
  return st
 if code=='key':
  return C(29,20,13,P['sun'])+C(29,20,5,P['white'])+R(25,31,7,46,P['sun'],2)+R(29,64,13,6,P['sun'],1)+R(57,26,27,60,P['wood'],3)+C(64,56,3,P['ink'],'none')+('' if v==0 else R(73,28,8,54,P['white'],1,'none') if v==2 else LN(32,50,63,55,P['sun'],7))
 if code=='bag':
  st=R(23,30,54,60,P['sky'],10)+PA('M35 30 Q50 3 65 30','none',P['ink'],4)
  if v==0:return st+R(30,33,40,12,P['white'],4)
  if v==1:return st+R(34,10,24,42,P['lav'],3)+R(30,36,40,18,P['white'],4)
  return st+R(33,54,34,25,P['lav'],5)+LN(31,44,70,44)
 if code=='umbrella':
  if v==0:return PA('M50 14 L50 79 Q50 91 39 81','none',P['ink'],4)+PG('50,14 40,62 60,62',P['lav'])
  return PA('M8 48 A42 32 0 0 1 92 48 Q71 39 50 48 Q29 39 8 48Z',P['lav'])+PA('M50 48 L50 80 Q50 93 38 83','none',P['ink'],4)+(''.join(raindrop(i*18+10,9,.5) for i in range(5)) if v==2 else '')
 if code=='mail':
  if v==0:return R(23,12,54,76,P['white'],3)+''.join(LN(33,27+12*i,67,27+12*i,P['gray'],2) for i in range(4))
  if v==1:return R(13,27,74,53,P['white'],4)+PG('13,27 50,58 87,27',P['lav'])
  return R(25,23,50,65,P['coral'],6)+R(32,31,36,7,P['ink'],2)+R(41,14,25,13,P['white'],2)
 if code=='rainboot':
  st=PA('M26 17 L56 17 L56 59 Q81 57 86 76 L86 86 L18 86 L18 59 L26 59Z',P['sun'])
  if v>=1:st+=EL(50,90,48,5,P['water'],'none')
  if v==2:st+=''.join(raindrop(x,7,.6) for x in (10,70,92))
  return st
 if code=='sort':
  if v==0:return ''.join(C(x,y,9,col) for (x,y,col) in [(20,23,P['red']),(70,25,P['blue']),(47,45,P['red']),(23,73,P['blue']),(80,72,P['red'])])
  if v==1:return R(4,12,42,78,P['white'],5)+R(54,12,42,78,P['white'],5)+''.join(C(25,28+24*i,8,P['red']) for i in range(3))+''.join(C(75,40+24*i,8,P['blue']) for i in range(2))
  return R(4,12,42,78,P['red'],5)+R(54,12,42,78,P['blue'],5)
 if code=='battery':
  return R(13,29,72,41,P['white'],4)+R(85,41,7,17,P['ink'],2)+''.join(R(18+16*i,34,14,31,P['leaf'],2,'none') for i in range(v))
 if code=='plantwater':
  return art_symbol('pot:1')+('' if v==0 else ''.join(raindrop(80,10+i*10,.5) for i in range(2)) if v==1 else sparkle_local(70,16))
 if code=='wheel':
  st=C(50,52,30,P['gray'])+C(50,52,18,P['white'])+C(50,52,5,P['ink'])
  return st+('' if v==0 else LN(50,52,50,11,P['coral'],5) if v==1 else PA('M12 30 Q40 2 83 31','none',P['coral'],4)+PG('82,31 70,29 79,19',P['coral'],'none'))
 if code=='brushpaint':
  return R(12,15,74,69,P['white'],3)+('' if v==0 else PA('M25 60 Q45 15 66 57','none',P['coral'],8) if v==1 else PA('M25 60 Q45 15 66 57','none',P['coral'],8)+PA('M32 65 Q58 20 77 64','none',P['blue'],8))
 if code=='seed':
  return EL(50,65,34,20,P['soil'],'none')+ (EL(50,60,10,6,P['sand']) if v==0 else LN(50,60,50,25,P['leaf'],5)+leaf_shape(45,36,.6,180) if v==1 else LN(50,60,50,12,P['leaf'],5)+leaf_shape(45,27,.75,180)+leaf_shape(50,21,.75,-10))
 if code=='kid':
  return '<g transform="translate(-9 -18) scale(.75)">'+_kid(72,76,P['sky'])+'</g>'
 if code=='outlet':return R(22,29,56,46,P['white'],6)+R(39,39,5,16,P['ink'],1)+R(56,39,5,16,P['ink'],1)
 if code=='stove':return R(10,63,80,25,P['gray'],4)+EL(50,35,30,11,P['coral'])+R(20,35,60,27,P['coral'],5)
 if code=='phone':return R(28,8,44,84,P['dark'],6)+R(33,15,34,64,P['sky'],2)+C(50,85,3,P['white'],'none')
 if code=='traffic':return R(35,8,30,65,P['dark'],5)+C(50,19,8,P['red'] if v==0 else P['gray'])+C(50,40,8,P['yellow'] if v==1 else P['gray'])+C(50,61,8,P['leaf'] if v==2 else P['gray'])+LN(50,73,50,95)
 if code=='helmet':return PA('M14 50 A36 36 0 0 1 86 50 L76 65 L16 65Z',P['yellow'])+PA('M28 64 Q50 96 72 64','none',P['ink'],4)
 if code=='vest':return PG('30,10 43,22 57,22 70,10 88,30 75,47 75,92 25,92 25,47 12,30',P['orange'])+LN(50,27,50,91)+R(24,52,52,9,P['dark'],2)+R(24,70,52,9,P['dark'],2)
 if code=='door':return R(23,7,54,89,P['wood'],3)+C(65,52,3,P['ink'],'none')
 if code=='stairs':return PA('M5 90 H25 V70 H45 V50 H65 V30 H85 V10 H95 V90Z',P['wood'])+PA('M8 63 L81 4','none',P['ink'],3)
 if code=='water':return EL(50,63,46,27,P['water'],'none')+PA('M5 65 Q20 56 35 65 T65 65 T95 65','none',P['blue'],3)
 if code=='medicine':return R(28,26,44,63,P['white'],7)+R(33,12,34,15,P['mint'],3)+R(43,42,14,31,P['coral'],2)+R(34,50,32,14,P['coral'],2)
 if code=='glass':return PG('21,16 60,16 53,47 78,75 38,88 18,55',P['sky'])+LN(60,16,38,88,P['white'],3)
 if code=='dog':return EL(50,69,31,24,P['wood'])+C(50,39,24,P['sand'])+EL(27,33,9,20,P['brown'])+EL(73,33,9,20,P['brown'])+C(43,38,3,P['ink'],'none')+C(57,38,3,P['ink'],'none')+C(50,48,4,P['ink'])
 if code=='bike':return C(22,71,17,'none')+C(78,71,17,'none')+PA('M22 71 L44 38 L59 71 L22 71 L78 71 L64 28','none',P['blue'],4)+LN(56,28,73,28)+LN(35,38,51,38)
 if code=='bin':return PG('22,24 78,24 69,90 31,90',P['mint'])+R(17,15,66,10,P['leaf'],3)
 if code=='table':return R(12,28,76,12,P['wood'],4)+R(18,40,8,48,P['brown'],2)+R(74,40,8,48,P['brown'],2)
 if code=='shoeprint':return EL(39,60,13,31,P['brown'])+EL(62,39,13,31,P['brown'])
 if code=='sign':return R(13,12,74,50,P['mint'],5)+PA('M27 38 H68 M54 25 L68 38 L54 51','none',P['white'],5)+LN(50,62,50,97)
 if code=='thermo':return R(45,7,10,69,P['white'],5)+C(50,80,12,P['coral'])+R(47,28,6,50,P['coral'],2,'none')
 raise ValueError(token)
def sparkle_local(x,y):
 return PG(f'{x},{y-8} {x+3},{y-3} {x+8},{y} {x+3},{y+3} {x},{y+8} {x-3},{y+3} {x-8},{y} {x-3},{y-3}',P['sun'],'none')
def scene(tokens,bg=None):
 n=len(tokens)
 if n==1:return svg('<g transform="translate(45 12) scale(1.12)">'+art_symbol(tokens[0])+'</g>',bg or P['bg'])
 out=''
 for i,t in enumerate(tokens):
  scale=.8 if n==2 else .56
  x=10+i*(180/n)
  out+=f'<g transform="translate({x} 25) scale({scale})">'+art_symbol(t)+'</g>'
 return svg(out,bg or P['bg'])
# Each chronological triple has visibly distinct object states; no arbitrary caption sequence.
STORIES=[
 ('easy','blocks','블록 탑','블록 한 개를 놓아요|블록을 두 개 쌓아요|세 개를 쌓아 탑을 만들어요','stack:1|stack:2|stack:3'),
 ('easy','cup','컵에 물 따르기','빈 컵을 준비해요|물을 조금 따라요|물을 알맞게 채워요','cup:0|cup:2|cup:4'),
 ('easy','puzzle','퍼즐 완성','빈 퍼즐판이 있어요|두 조각을 끼워요|네 조각을 모두 끼워요','puzzle:0|puzzle:2|puzzle:4'),
 ('easy','sand','모래성','모래를 모아요|모래를 틀에 쌓아요|높은 모래성을 만들어요','sand:0|sand:1|sand:2'),
 ('easy','banana','바나나 간식','바나나를 가져와요|껍질을 벗겨요|바나나를 먹고 껍질이 남아요','banana:0|banana:1|banana:2'),
 ('easy','ice','얼음이 녹아요','물에 얼음을 넣어요|얼음이 작아져요|얼음이 녹아 물이 돼요','ice:0|ice:1|ice:2'),
 ('easy','balloon','풍선 부풀기','작은 풍선이 있어요|공기를 조금 넣어요|풍선이 커져요','balloon:0|balloon:1|balloon:2'),
 ('easy','sandwich','샌드위치','빵 한 장을 놓아요|채소와 속 재료를 올려요|빵을 덮어 샌드위치를 만들어요','sandwich:0|sandwich:1|sandwich:2'),
 ('easy','gift','선물 꾸미기','상자를 준비해요|리본을 둘러요|리본을 묶어 선물을 완성해요','gift:0|gift:1|gift:2'),
 ('easy','bag','가방 준비','빈 가방을 열어요|책을 넣어요|가방을 닫아요','bag:0|bag:1|bag:2'),
 ('easy','sort','색깔 정리','공이 섞여 있어요|같은 색끼리 나눠 담아요|뚜껑을 닫아 정리해요','sort:0|sort:1|sort:2'),
 ('easy','snow','눈사람의 얼굴','큰 눈덩이를 만들어요|작은 눈덩이를 올려요|눈과 코를 만들어 꾸며요','snow:0|snow:1|snow:2'),
 ('mid','bead','구슬 팔찌','구슬을 골라요|끈에 구슬을 꿰어요|끝을 묶어 팔찌를 만들어요','bead:0|bead:1|bead:2'),
 ('mid','box','장난감 택배','빈 상자를 열어요|장난감을 넣어요|상자를 닫고 테이프로 붙여요','box:0|box:1|box:2'),
 ('mid','book','책 읽고 표시하기','책을 꺼내요|책을 펼쳐 읽어요|책갈피를 꽂고 책을 닫아요','book:0|book:1|book:2'),
 ('mid','paint','그림 완성','종이에 선을 그어요|해를 동그랗게 그려요|풀밭까지 그려 완성해요','paint:0|paint:1|paint:2'),
 ('mid','sun','하루의 해','아침 해가 떠요|한낮에 해가 높아요|저녁 해가 져요','sun:0|sun:1|sun:2'),
 ('mid','rain','구름과 웅덩이','구름이 모여요|비가 내리고 있어요|비가 그치고 웅덩이가 남아요','cloud:0|cloud:1|cloud:2'),
 ('mid','leaf','계절의 잎','초록 잎이 자라요|가을에 잎이 노랗게 물들어요|갈색 마른 잎이 돼요','leaf:0|leaf:1|leaf:2'),
 ('mid','recycle','재활용품 정리','빈 병을 찾아요|재활용 통으로 가져가요|병을 알맞게 분리해요','recycle:0|recycle:1|recycle:2'),
 ('mid','shoes','신발끈 묶기','신발을 신어요|끈을 당겨 정리해요|고리를 묶어 완성해요','shoe:0|shoe:1|shoe:2'),
 ('mid','laundry','빨래에서 건조까지','옷을 모아요|세탁기로 빨아요|옷을 널어 말려요','laundry:0|laundry:1|laundry:2'),
 ('mid','umbrella','우산 펼치기','접힌 우산을 꺼내요|우산을 펼쳐요|비가 올 때 우산을 사용해요','umbrella:0|umbrella:1|umbrella:2'),
 ('mid','apple','사과 먹은 뒤','사과 한 개가 있어요|어른이 잘라 줘요|먹은 뒤 심이 남아요','apple:0|apple:1|apple:2'),
 ('hard','flower','화분의 성장','흙에 씨앗을 심어요|잎이 자라요|꽃이 피어요','pot:0|pot:1|pot:2'),
 ('hard','fruit','과일나무','잎이 무성해요|꽃이 피어요|꽃이 진 자리에서 열매가 자라요','tree:0|tree:1|tree:2'),
 ('hard','butterfly','나비의 변화','애벌레가 잎을 먹어요|번데기가 돼요|나비가 나와요','caterpillar:0|caterpillar:1|caterpillar:2'),
 ('hard','frog','개구리의 성장','물속에 알이 있어요|올챙이가 나와요|개구리로 자라요','frog:0|frog:1|frog:2'),
 ('hard','clock','시간 순서','아침 여덟 시예요|열 시가 돼요|열두 시가 돼요','clock:8|clock:10|clock:12'),
 ('hard','paper','종이 접기','종이를 펼쳐요|가운데를 접어 모양을 잡아요|종이비행기를 완성해요','paper:0|paper:1|paper:2'),
 ('hard','mail','편지를 보내요','편지를 써요|봉투에 넣어요|우체통에 넣어요','mail:0|mail:1|mail:2'),
 ('hard','battery','충전 표시 읽기','충전 표시가 거의 비었어요|표시가 두 칸 채워져요|표시가 모두 채워져요','battery:0|battery:2|battery:4'),
 ('hard','rainboot','비 오는 외출','장화를 준비해요|장화를 신고 웅덩이를 건너요|비가 와도 장화가 발을 보호해요','rainboot:0|rainboot:1|rainboot:2'),
 ('hard','paintmix','두 색 그림','빈 종이가 있어요|빨간색 선을 그려요|파란색 선도 그려요','brushpaint:0|brushpaint:1|brushpaint:2'),
 ('hard','seed','땅속 씨앗','흙 속에 씨앗이 있어요|새싹이 나와요|잎이 더 커져요','seed:0|seed:1|seed:2'),
 ('hard','key','문을 열어요','닫힌 문과 열쇠가 있어요|열쇠를 자물쇠에 넣어요|문을 열어요','key:0|key:1|key:2')
]
p,s,a,b,d=load('play-games-data.js')
d['story']=[x for x in d['story'] if not x['id'].startswith('st_v18_')]
for tier,id,title,caps,tokens in STORIES:
 d['story'].append({'id':'st_v18_'+id,'tier':tier,'title':title,'theme':id,'art':'vector','contentRev':18,'cuts':[{'cap':cap,'svg':scene([tok])} for cap,tok in zip(caps.split('|'),tokens.split('|'))]})
# New shape tasks: name/visual match, comparison, and defining properties.
shapes={'circle':('원',0),'triangle':('삼각형',3),'square':('정사각형',4),'rectangle':('직사각형',4),'diamond':('마름모',4),'pentagon':('오각형',5),'hexagon':('육각형',6),'star':('별 모양',10),'heart':('하트 모양',0),'semicircle':('반원',0)}
def drawshape(k,rot=0):
 if k=='circle':z=C(50,50,30,P['sky'])
 elif k=='square':z=R(24,24,52,52,P['sky'],0)
 elif k=='rectangle':z=R(17,31,66,38,P['sky'],0)
 elif k=='diamond':z=PG('50,14 82,50 50,86 18,50',P['sky'])
 elif k=='semicircle':z=PA('M15 63 A35 35 0 0 1 85 63Z',P['sky'])
 elif k=='heart':z=PA('M50 81 C3 48 17 10 50 36 C83 10 97 48 50 81Z',P['sky'])
 else:
  n=shapes[k][1];pts=[]
  for i in range(n):
   r=33 if k!='star' or i%2==0 else 15;ang=-math.pi/2+2*math.pi*i/n
   pts.append(f'{50+r*math.cos(ang):.2f},{50+r*math.sin(ang):.2f}')
  z=PG(' '.join(pts),P['sky'])
 return svg('<g transform="translate(45 12) scale(1.12) rotate('+str(rot)+' 50 50)">'+z+'</g>')
props={
 'circle':['곧은 변이 없고 둥근 도형은?','원을 닮은 도형을 찾아요.'],
 'triangle':['곧은 변이 세 개이고 꼭짓점도 세 개인 도형은?','세 변이 서로 이어져 닫힌 도형을 찾아요.'],
 'square':['네 변의 길이가 모두 같고 네 각이 직각인 도형은?','같은 길이의 네 변과 직각 네 개를 가진 도형은?'],
 'rectangle':['긴 변 두 개와 짧은 변 두 개가 있고 네 각이 직각인 도형은?','가로와 세로 길이가 다른 직각 네모를 찾아요.'],
 'diamond':['네 변이 같고 각이 직각이 아닌 그림은?','이 보기 중 기울어진 네 변의 길이가 같은 도형은?'],
 'pentagon':['곧은 변 다섯 개로 이루어진 도형은?','꼭짓점이 다섯 개인 다각형은?'],
 'hexagon':['곧은 변 여섯 개로 이루어진 도형은?','꼭짓점이 여섯 개인 다각형은?'],
 'star':['바깥쪽으로 뾰족한 다섯 갈래가 있는 모양은?','반짝이는 다섯 갈래 모양을 골라요.'],
 'heart':['위쪽 두 굴곡과 아래쪽 한 뾰족한 끝이 있는 모양은?','사랑을 표현할 때 흔히 쓰는 모양은?'],
 'semicircle':['원의 반을 닮은 도형은?','원호 하나와 곧은 지름 한 개로 둘러싸인 도형은?']}
d['shape']=[x for x in d['shape'] if not x['id'].startswith('sh_v18_')]
for i,(k,(name,_)) in enumerate(shapes.items()):
 for ti,tier in enumerate(('easy','mid','hard')):
  for j in range(2):
   other=[z for z in shapes if z!=k and not(k in ('pentagon','hexagon') and z=='star') and not(k=='heart' and z=='star')]
   rng=random.Random(610+i*100+ti*10+j);rng.shuffle(other)
   choices=[k]+other[:2 if tier=='easy' else 3]
   if tier=='easy':
    fig=drawshape(k,0 if j==0 else 25)
    prompt='위 그림과 같은 도형을 찾아요.' if j==0 else '돌려도 같은 모양인 도형을 찾아요.'
   elif tier=='mid':
    fig=None;prompt=props[k][j]
   else:
    fig=drawshape(k,35 if j==0 else 70)
    prompt=props[k][j]+' 위 그림도 살펴봐요.'
   row={'id':f'sh_v18_{tier}_{k}_{j}','tier':tier,'type':'feature','prompt':prompt,'choices':choices,'answer':k,'why':f'정답은 {name}이에요. 방향이나 색이 바뀌어도 도형의 특징은 그대로예요.','contentRev':18}
   if fig:row['fig']=fig
   d['shape'].append(row)
# Safety illustrations are neutral cue diagrams: question text determines safe/unsafe.
SAFETY=[
 ('easy','hold_hand','교통','길을 건널 때 보호자의 손을 잡아요','O','차량을 살피고 보호자와 함께 안전하게 건너요.','traffic:2|kid'),
 ('easy','road_ball','교통','공을 주우려고 차도로 갑자기 뛰어가요','X','차도로 가지 말고 어른에게 공을 주워 달라고 해요.','traffic:0|kid'),
 ('easy','bike_helmet','교통','자전거를 타기 전에 몸에 맞는 헬멧을 써요','O','보호자와 헬멧 끈을 잘 채워요.','bike|helmet'),
 ('easy','socket_object','집 안','콘센트에 젓가락을 넣어요','X','콘센트에는 아무 물건도 넣지 않아요.','outlet'),
 ('easy','medicine_alone','집 안','어른에게 말하지 않고 약을 혼자 먹어요','X','약은 보호자가 정해진 방법과 양을 확인한 뒤 먹어요.','medicine'),
 ('easy','water_adult','외출·공공장소','물놀이할 때 어른과 가까이 함께 있어요','O','보호자와 안전한 얕은 곳에서 몸에 맞는 구명조끼를 착용해요.','water|vest'),
 ('easy','stairs_rail','외출·공공장소','계단을 천천히 걸으며 손잡이를 잡아요','O','뛰지 않고 한 칸씩 이동해요.','stairs'),
 ('easy','hot_touch','집 안','뜨거운 냄비에 가까이 가서 손을 뻗어요','X','뜨거운 물건은 직접 만지지 않고 어른에게 부탁해요.','stove'),
 ('mid','cross_stop','교통','보행자 신호가 초록색이라도 차가 멈췄는지 확인해요','O','멈추고 살피고 안전할 때 보호자와 건너요.','traffic:2'),
 ('mid','phone_road','교통','길을 건너며 휴대전화 화면만 봐요','X','길을 건널 때는 화면을 보지 말고 주변을 살펴요.','phone|traffic:2'),
 ('mid','stranger_lost','외출·공공장소','길을 잃으면 안전한 곳에서 안내 직원이나 믿을 수 있는 어른께 도움을 요청해요','O','혼자 멀리 가지 말고 안내 직원에게 보호자 연락을 부탁해요.','kid|sign'),
 ('mid','pool_run','외출·공공장소','수영장 가장자리에서 뛰어요','X','물가에서는 미끄러지지 않도록 천천히 걸어요.','water|shoeprint'),
 ('mid','broken_glass2','집 안','깨진 유리를 발견하면 바닥에 손을 대지 않고 어른을 불러요','O','유리 조각은 어른이 안전하게 치우도록 해요.','glass|kid'),
 ('mid','dog_chase','외출·공공장소','겁먹고 달아나는 강아지를 쫓아가요','X','동물이 싫어하면 멈추고 보호자에게 알려요.','dog|kid'),
 ('mid','slip_floor','집 안','물기가 있는 바닥을 빠르게 달려가요','X','미끄러운 곳에서는 뛰지 않고 어른에게 알려요.','water|shoeprint'),
 ('mid','safe_seat','교통','차가 움직이기 전에 보호자에게 안전장치가 잘 채워졌는지 확인받아요','O','몸에 맞는 카시트나 안전벨트를 보호자가 확인해요.','kid'),
 ('hard','fire_route','재난·응급','불이 나고 대피로가 안전하면 지체하지 않고 밖으로 대피해요','O','안전한 대피로가 있을 때 몸을 낮추어 대피하고 어른과 119 안내를 따라요.','sign|stairs'),
 ('hard','fire_return','재난·응급','불이 나서 밖으로 대피한 뒤 장난감을 가지러 다시 들어가요','X','다시 들어가지 말고 안전한 곳에서 구조를 기다려요.','door|kid'),
 ('hard','fire_blocked','재난·응급','불길이나 연기로 길이 막히면 무리하게 들어가지 않고 안전한 곳에서 도움을 요청해요','O','상황에 맞게 대피공간을 이용하고 어른과 119의 안내를 따라요.','phone|door'),
 ('hard','water_rescue','재난·응급','친구가 물에 빠졌을 때 어린이가 혼자 물에 뛰어들어 구해요','X','직접 물에 뛰어들지 말고 주변 어른과 119에 도움을 요청해요.','water|phone'),
 ('hard','quake_desk2','재난·응급','지진으로 흔들릴 때 튼튼한 책상 아래에서 머리를 보호해요','O','흔들리는 동안 머리를 보호하고 안내에 따라 이동해요.','table'),
 ('hard','gas_electric','집 안','가스 냄새가 나는 곳에서 전기 스위치를 켜요','X','스위치를 만지지 않고 안전한 곳에서 어른에게 알려요.','outlet|stove'),
 ('hard','urgent_adult','재난·응급','사람이 크게 다쳤을 때 안전한 곳에서 어른과 119에 도움을 요청해요','O','긴급한 상황에는 어른에게 알리고 119에 도움을 요청해요.','phone|kid'),
 ('hard','deep_current','외출·공공장소','보호자가 없는데 깊고 물살이 센 곳에 들어가요','X','깊은 물이나 빠른 물살에는 들어가지 않아요.','water')
]
d['safety']=[x for x in d['safety'] if not x['id'].startswith('sf_v18_')]
for tier,id,cat,situation,answer,rule,tokens in SAFETY:
 d['safety'].append({'id':'sf_v18_'+id,'tier':tier,'cat':cat,'situation':situation,'answer':answer,'why':rule,'rule':rule,'art':'vector','contentRev':18,'svg':scene(tokens.split('|'))})
save(p,s,a,b,d)
# Size: 12 additional distinct scenarios per tier. Existing exact clay asset color keys reused.
p,s,a,b,d=load('toddler-play-data.js')
d['size']=[x for x in d['size'] if not x['id'].startswith('sz_v18_')]
base=d['size'][:]
for tier in ('easy','mid','hard'):
 pool=[x for x in base if x['tier']==tier and x['kind']!='clay']
 for n in range(12):
  q=json.loads(json.dumps(pool[n%len(pool)]));q['id']=f'sz_v18_{tier}_{n+1}'
  # size gaps remain perceivable even on compact screens; change ratios and direction independently.
  q['items'][0]['v']=1.0
  if len(q['items'])==2:q['items'][1]['v']=[.39,.46,.54,.59,.63,.65][n%6]
  else:q['items'][1]['v']=[.78,.72,.66][n%3];q['items'][2]['v']=[.38,.45,.51][n%3]
  if (n//len(pool))%2:
   q['ask']='min' if q['ask']=='max' else 'max'
   for x,y in [('클','작을'),('작을','클'),('긴','짧은'),('짧은','긴'),('높은','낮은'),('낮은','높은'),('큰','작은'),('작은','큰')]:
    if x in q['prompt']:q['prompt']=q['prompt'].replace(x,y,1);break
   q['label']= ('가장 ' if tier=='hard' else '') + ('큰 쪽' if q['ask']=='max' else '작은 쪽')
   if q['kind'] in ('pencil','ribbon'):q['label']='긴 쪽' if q['ask']=='max' else '짧은 쪽'
   if q['kind'] in ('tower','tree'):q['label']='높은 쪽' if q['ask']=='max' else '낮은 쪽'
  d['size'].append(q)
save(p,s,a,b,d)
