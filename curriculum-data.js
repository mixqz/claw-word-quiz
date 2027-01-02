/* 말랑 배움길 v19. Original micro-lessons; assets reused from v18.
   Variant IDs describe genuinely different stimuli; never change meaning without bumping rev. */
(function(root,factory){
  var data=factory();
  if(typeof module==='object' && module.exports) module.exports=data;
  else root.CWQCurriculumData=data;
})(typeof window!=='undefined'?window:globalThis,function(){
  'use strict';
  const skills=[];
  const subjects={ko:'국어',ma:'수학',en:'영어',play:'탐구·놀이'};
  const stages={A:'입문',B:'기초',C:'준비',D:'초등 독립',E:'확장',F:'응용'};
  const N=(n)=>String(n);
  function choice(id,prompt,answer,options,feedback,extra={}) {
    // Fixed rotating option order. No position cue or duplicate options.
    const list=[...new Set(options.concat(answer))];const offset=[...id].reduce((s,c)=>s+c.charCodeAt(0),0)%list.length;
    return {...extra,id,kind:'choice',prompt,answer,options:list.slice(offset).concat(list.slice(0,offset)),feedback};
  }
  function tiles(id,prompt,answer,options,feedback,extra={}){
    return {...extra,id,kind:'tiles',prompt,answer,options,feedback};
  }
  function lesson(id,subject,stage,title,goal,prereq,example,activity,variants,minutes=6){
    skills.push({id,rev:1,subject,stage,title,goal,prereq,example,activity,variants,minutes,
      reviewStatus:'자체 제작·내부 검수 / 교육 효과 미검증'});
  }
  // Korean: visible syllable blocks, not an oral phonological-awareness test.
  const syllables=['사과','바나나','토마토','수박','나비','자동차','오리','해바라기','기차','강아지','연필','무지개'];
  lesson('ko-syllable','ko','A','글자를 한 덩이씩','낱말의 글자 덩이를 하나씩 짚고 몇 덩이인지 알아요.',[],
    '사과는 사·과, 두 덩이예요. 각각 한 번씩 짚어 보세요.','집에서 이름을 천천히 말하며 한 음절씩 손뼉을 쳐 보세요. 읽기가 어려우면 어른이 먼저 읽어 주세요.',
    syllables.map((word,i)=>({id:'syll-'+word,kind:'count',prompt:'글자 덩이를 하나씩 짚어 세어 보세요.',display:word,objects:[...word],answer:N(word.length),feedback:[...word].join(' · ')+' : '+word.length+'덩이예요.',transfer:i>=4,objectLabel:'글자',spoken:word})),5);
  const cvWords=['가','나','마','바','소','두','이','모','루','하','보','지'];
  const initial=[...'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'], vowel=[...'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'], final=[...' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'];
  function decompose(ch){const n=ch.charCodeAt(0)-0xAC00;return [initial[Math.floor(n/588)],vowel[Math.floor(n%588/28)],final[n%28]].filter(c=>c&&c!==' ');}
  function hangul(ch,i,hasCoda){
    const parts=decompose(ch), alt=hasCoda?['ㄴ','ㄱ','ㅁ','ㅂ','ㅏ','ㅗ','ㅜ','ㅣ']:['ㄱ','ㄴ','ㅁ','ㅂ','ㅏ','ㅗ','ㅜ','ㅣ'];
    return tiles((hasCoda?'coda-':'cv-')+ch,'이 글자를 이루는 '+(hasCoda?'첫소리·가운데·받침':'자음과 모음')+'을 순서대로 놓아요.',parts,[...new Set(alt.concat(parts))].sort(),
      parts.join(' + ')+' → '+ch,{display:ch,tileLabels:hasCoda?['첫소리','가운데','받침']:['자음','모음'],transfer:i>=3,spoken:ch,hangul:true,vowelBelow:'ㅗㅛㅜㅠㅡ'.includes(parts[1])});
  }
  lesson('ko-cv','ko','B','자음과 모음 합치기','받침 없는 글자를 자음과 모음으로 나누고 다시 만들어요.',['ko-syllable'],
    'ㄱ과 ㅏ를 한 덩이로 만들면 가가 돼요. 모음에 따라 옆이나 아래에 놓여요.','종이에 자음과 모음을 따로 써서 새로운 글자를 만들어 보세요.',
    cvWords.map((w,i)=>hangul(w,i,false)),7);
  const codaWords=['간','감','밤','문','손','집','밥','산','곰','길','물','눈'];
  lesson('ko-coda','ko','C','받침 자리 채우기','받침은 글자의 아래 칸에 놓이는 글자임을 알고 조합해요.',['ko-cv'],
    '가 아래에 ㄴ을 놓으면 간이 돼요. 받침이 더해지면 글자가 달라져요.','집 안 물건의 이름에서 받침 있는 글자를 찾아 아래 칸에 동그라미를 그려요.',
    codaWords.map((w,i)=>hangul(w,i,true)),7);
  // Count every object once. Distinct arrangements and everyday objects, not answer position.
  const counts=[[3,'🍎','사과'],[4,'⭐','별'],[2,'🐟','물고기'],[5,'🟠','공'],[6,'🖍️','색연필'],[7,'🍐','배'],[8,'🌼','꽃'],[5,'🍓','딸기'],[9,'🐚','조개'],[4,'🧸','곰 인형'],[10,'🔵','단추'],[6,'🥕','당근']];
  lesson('ma-count','ma','A','하나씩 세기','사물을 빠짐없이 한 번씩 세어 수를 나타내요.',[],
    '사과를 하나씩 짚으며 하나, 둘, 셋. 마지막에 말한 셋이 모두의 개수예요.','수저 세 개를 한 개씩 짚고 개수를 말해 보세요.',
    counts.map(([n,emoji,name],i)=>({id:'count-'+n+'-'+name,kind:'count',prompt:name+'을 한 번씩 짚어 모두 몇 개인지 세어요.',objects:Array(n).fill(emoji),objectLabel:name,answer:N(n),feedback:name+' '+n+'개예요. 같은 것을 두 번 세지 않아요.',transfer:i>=4})),5);
  const bonds=[[8,5,'🔵','블록'],[8,4,'🟠','블록'],[8,6,'🔵','블록'],[7,3,'🟢','구슬'],[9,5,'🍎','사과'],[10,7,'🖍️','색연필'],[6,2,'🐚','조개'],[8,2,'🍓','딸기'],[10,4,'🔵','블록'],[9,6,'⭐','별'],[7,5,'🥕','당근'],[6,3,'🟠','공']];
  lesson('ma-bond','ma','B','수를 모으고 가르기','10 이하의 수를 두 부분으로 가르고 다시 합쳐요.',['ma-count'],
    '8개 중 5개를 왼쪽에 놓으면 3개는 오른쪽에 남아요. 5와 3을 합치면 8이에요.','단추나 블록을 8개 모아 두 그릇으로 나누고 서로 다른 방법을 찾아 보세요.',
    bonds.map(([n,a,emoji,name],i)=>[4,6,8,10].includes(i)?
      tiles('bond-equation-'+n+'-'+a,'두 묶음을 합치면 '+n+'이에요. 빈칸을 채워요.',[String(n-a)],Array.from({length:10},(_,j)=>String(j+1)),a+' + '+(n-a)+' = '+n+' · 두 묶음을 합치면 처음 수가 돼요.',{display:n+' = '+a+' + □',tileLabels:['나머지 부분'],transfer:true}):
      ({id:'bond-'+n+'-'+a+'-'+name,kind:'split',prompt:name+' '+n+'개를 왼쪽 '+a+'개, 나머지는 오른쪽에 놓아요.',total:n,left:a,emoji,objectLabel:name,answer:[a,n-a],feedback:a+' + '+(n-a)+' = '+n+' · 두 묶음을 합치면 처음 수가 돼요.',transfer:i>=4})),7);
  const hours=[3,5,8,2,6,11,4,9,1,7,10,12];
  lesson('ma-clock','ma','D','시계로 정각 읽기','긴바늘이 12에 있을 때 짧은바늘을 보고 몇 시인지 알아요.',[],
    '긴바늘이 12에 있고 짧은바늘이 3에 있으면 3시예요. 짧은바늘이 몇 시를 알려 줘요.','집에 있는 시계나 종이 시계에서 정각을 찾아 보세요.',
    hours.map((h,i)=>i%2===0 ? choice('clock-read-'+h,'시계는 몇 시를 가리킬까요?',N(h),[N(h),N(h%12+1),N((h+3)%12+1),N((h+7)%12+1)],'긴바늘은 12, 짧은바늘은 '+h+' → '+h+'시예요.',{hour:h,transfer:i>=4}) : {id:'clock-set-'+h,kind:'clock',prompt:(i>=4?'출발할 시간은 ':'시계를 ')+h+'시'+(i>=4?'예요. 짧은바늘을 움직여요.':'로 맞춰요.'),answer:N(h),feedback:'짧은바늘 '+h+', 긴바늘 12 → '+h+'시예요.',transfer:i>=4}),7);
  // Existing offline audio sprite keys from en-audio-e0/e1.js, validated by tests.
  const vocabulary=[['cat','🐈','고양이'],['dog','🐕','개'],['cup','☕','컵'],['pig','🐖','돼지'],['bag','🎒','가방'],['hat','👒','챙 모자'],['map','🗺️','지도'],['box','📦','상자'],['pen','🖊️','펜'],['bed','🛏️','침대'],['fox','🦊','여우'],['pot','🍲','냄비']];
  // Use Korean nouns alongside symbol (emoji alone is ambiguous).
  function wordVisual(row){return row[1]+' '+row[2];}
  lesson('en-listen','en','A','듣고 뜻 찾기','익숙한 영어 낱말을 듣고 우리말 뜻과 연결해요.',[],
    'cat을 들으면 고양이를 찾아요. 먼저 소리를 듣고 그림과 연결해요.','주변 물건 한 가지의 영어 이름을 같이 듣고 찾아 보세요.',
    vocabulary.map((row,i)=>choice('listen-'+row[0],'영어 낱말을 듣고 뜻을 찾아요.',wordVisual(row),[row,vocabulary[(i+3)%12],vocabulary[(i+5)%12],vocabulary[(i+8)%12]].map(wordVisual),row[0]+' = '+row[2],{audio:{stage:'E1',key:row[0]},transfer:i>=4,answerText:row[0]})),6);
  const letters=['c','d','b','p','m','f','h','s','t','l','r','n'];
  const cues=['cat','dog','ball','pig','map','fish','hat','sun','top','lion','rabbit','nest'];
  lesson('en-sound','en','B','첫소리와 알파벳','영어 단어 첫소리를 듣고 대표 글자와 연결해요.',['en-listen'],
    'cat은 /k/ 소리로 시작해요. 이 낱말에서는 c가 그 소리를 나타내요. 글자 이름과 소리는 달라요.','영어 이름을 아는 물건의 첫소리를 찾아 보세요. 같은 소리에 다른 철자가 쓰이기도 해요.',
    letters.map((l,i)=>choice('first-'+cues[i],'영어 낱말을 듣고 첫 글자를 골라요.',l,[l,letters[(i+3)%12],letters[(i+5)%12],letters[(i+8)%12]],cues[i]+'의 첫 글자는 '+l+'예요.',{audio:{stage:'E0',key:l},transfer:i>=4,answerText:cues[i]})),6);
  const cvc=[['cat','🐈','고양이'],['mat','▧','매트'],['hat','👒','모자'],['map','🗺️','지도'],['pig','🐖','돼지'],['cup','☕','컵'],['bag','🎒','가방'],['dog','🐕','개'],['pen','🖊️','펜'],['bed','🛏️','침대'],['pot','🍲','냄비'],['cap','🧢','야구 모자']];
  lesson('en-cvc','en','C','소리를 듣고 낱말 만들기','세 글자 규칙 낱말을 듣고 소리 순서대로 철자를 놓아요.',['en-sound'],
    'cat은 /k/ · /æ/ · /t/ 세 소리를 이어 내는 낱말이에요. c-a-t를 차례로 놓고 한 번에 읽어 보세요.','완성한 단어를 천천히 소리 내어 읽어 보세요. 앱은 발음을 채점하지 않아요.',
    cvc.map((row,i)=>tiles('spell-'+row[0],'낱말을 듣고 글자를 차례로 놓아요.',[...row[0]],[...new Set([...row[0],'a','e','i','o','u','m','t','p'])].sort(),row[0]+' · '+row[2]+' — 왼쪽에서 오른쪽으로 소리를 이어 읽어요.',{display:row[1]+' '+row[2],audio:{stage:'E1',key:row[0]},transfer:i>=4,answerText:row[0]})),7);
  // Everyday sorting / patterned sequences / safety decisions. No diagnosis claims.
  const sortRows=[
    ['과일','🍎 사과',['🍎 사과','🚗 자동차','🧦 양말','✏️ 연필'],'사과는 먹는 과일이에요.'],
    ['교통수단','🚌 버스',['🧸 인형','🚌 버스','🥕 당근','👟 운동화'],'버스는 사람을 태워 옮겨요.'],
    ['옷','🧥 외투',['🧥 외투','🍐 배','📗 책','🐈 고양이'],'외투는 몸에 입어요.'],
    ['학용품','✏️ 연필',['🍇 포도','🪥 칫솔','✏️ 연필','🛏️ 침대'],'연필은 쓰고 그릴 때 써요.'],
    ['동물','🐕 개',['🐕 개','🍓 딸기','📦 상자','🚲 자전거'],'개는 동물이에요.'],
    ['음식을 담는 물건','🥣 그릇',['🥣 그릇','🧦 양말','🖍️ 색연필','🧸 인형'],'그릇에 음식을 담아요.'],
    ['손을 씻을 때 쓰는 물건','🧼 비누',['🧼 비누','📚 책','🍽️ 접시','🚂 기차'],'비누는 손을 씻을 때 써요.'],
    ['비 오는 날 쓰는 물건','☂️ 우산',['☂️ 우산','🍎 사과','✏️ 연필','🪑 의자'],'우산은 비를 막아 줘요.'],
    ['발에 신는 물건','👟 운동화',['👟 운동화','🧢 모자','🧤 장갑','🧣 목도리'],'운동화는 발에 신어요.'],
    ['이를 닦을 때 쓰는 물건','🪥 칫솔',['🪥 칫솔','🖍️ 색연필','🎈 풍선','🍴 포크'],'칫솔로 이를 닦아요.'],
    ['바다에 사는 동물','🐙 문어',['🐙 문어','🐈 고양이','🐑 양','🐇 토끼'],'문어는 바다에 살아요.'],
    ['시간을 알려 주는 물건','🕰️ 시계',['🕰️ 시계','📦 상자','🪁 연','🥕 당근'],'시계는 시간을 알려 줘요.']
  ];
  lesson('play-sort','play','A','같은 무리 찾기','사물의 종류나 쓰임에 따라 분류해요.',[],
    '사과와 바나나는 모두 과일이에요. 자동차는 타는 물건이라 다른 무리예요.','장난감이나 옷을 함께 나누고 왜 같은 무리인지 이야기해 보세요.',
    sortRows.map((r,i)=>choice('sort-'+i,r[0]+'에 맞는 것을 찾아요.',r[1],r[2],r[3],{transfer:i>=4})),5);
  const patterns=[['🔴','🔵'],['🐶','🐱'],['⭐','🌙'],['🍎','🍎','🍐'],['🟢','🟡','🔴'],['🐟','🐚','🐚'],['△','○'],['🟪','🟪','🟨'],['🚗','🚌','🚲'],['🍓','🍌'],['○','□','△'],['🧸','🎈','🎈']];
  lesson('play-pattern','play','B','규칙으로 이어 붙이기','반복되는 묶음을 찾아 다음 두 칸을 완성해요.',['play-sort'],
    '빨강, 파랑, 빨강, 파랑… 같은 묶음이 계속 나타나요. 다음은 빨강, 그리고 파랑이에요.','손뼉·무릎 치기처럼 두 가지 동작을 반복해 보세요.',
    patterns.map((p,i)=>{const shown=p.concat(p);const answer=[p[0],p[1]];return tiles('pattern-'+i,'반복되는 규칙을 보고 다음 두 칸을 채워요.',answer,[...new Set(p.concat(['◇','★']))],'반복 묶음은 '+p.join(' ')+' · 다음은 '+answer.join(' ')+'예요.',{sequence:shown,transfer:i>=4});}),6);
  const safety=[
    ['횡단보도 앞에 왔어요. 빨간불이에요.','멈추고 어른과 기다려요.','차를 보지 않고 뛰어요.','바로 건너요.','차가 멈췄는지 확인하고 초록불에 안전하게 건너요.'],
    ['공이 차도로 굴러갔어요.','도로 밖에서 어른에게 도움을 청해요.','공을 따라 달려가요.','차를 멈추게 손짓하며 들어가요.','공보다 내가 안전한 것이 먼저예요.'],
    ['물놀이를 시작하려고 해요.','보호자와 안전장비를 확인해요.','혼자 깊은 곳에 들어가요.','어른 몰래 먼저 뛰어들어요.','물가에서는 보호자와 함께 안전을 확인해요.'],
    ['뜨거운 냄비에서 김이 나요.','떨어져서 어른에게 알려요.','뚜껑을 열어 봐요.','맨손으로 잡아요.','뜨거운 김과 냄비는 화상을 입힐 수 있어요.'],
    ['놀이터에서 친구가 넘어져 울어요.','안전한 곳에서 어른에게 알려요.','무리하게 일으켜 세워요.','못 본 척해요.','다치면 어른이 상태를 확인하도록 도와요.'],
    ['모르는 사람이 함께 가자고 해요.','따라가지 않고 믿을 수 있는 어른에게 알려요.','선물을 받으러 따라가요.','혼자 멀리 가요.','안전한 장소에서 보호자나 믿을 만한 어른을 찾아요.'],
    ['계단 바닥에 물이 있어요.','천천히 피하고 어른에게 알려요.','뛰어서 넘어가요.','물 위에서 미끄럼 놀이해요.','젖은 바닥은 미끄러울 수 있어요.'],
    ['콘센트에 작은 물체를 넣고 싶어요.','넣지 않고 어른에게 물어요.','젓가락을 넣어요.','손가락으로 눌러 봐요.','콘센트는 전기가 흐르는 곳이에요.'],
    ['자전거를 타기 전이에요.','헬멧을 쓰고 안전한 장소를 확인해요.','헬멧 없이 차도로 가요.','브레이크를 확인하지 않아요.','헬멧과 안전한 장소부터 확인해요.'],
    ['가게에서 보호자를 놓쳤어요.','가까운 직원에게 도움을 요청해요.','아무 사람이나 따라 나가요.','가게 밖으로 혼자 뛰어요.','안전한 곳에서 직원 등 믿을 수 있는 어른에게 알려요.'],
    ['바닥에 깨진 유리 조각이 있어요.','손대지 않고 어른에게 알려요.','손으로 주워요.','맨발로 밟아 봐요.','유리는 베일 수 있으니 가까이 가지 않아요.'],
    ['약이 사탕처럼 보여요.','먹지 않고 보호자에게 물어요.','맛을 봐요.','친구에게 나눠 줘요.','약은 보호자와 의료진의 안내에 따라 먹어요.']
  ];
  lesson('play-safety','play','C','안전한 다음 행동','생활 속 상황에서 안전한 다음 행동과 이유를 알아요.',[],
    '빨간불에는 건너지 않고 기다려요. 차가 다니는 곳에서 먼저 멈추고 상황을 확인해요.','실제 위험 행동은 연습하지 않아요. 보호자와 도움을 청할 사람과 장소를 이야기해 보세요.',
    safety.map((r,i)=>i<7?choice('safe-'+i,r[0]+' 다음에는 어떻게 할까요?',r[1],[r[1],r[2],r[3]],r[4],{transfer:i>=4}):
      choice('safe-why-'+i,r[0]+' '+r[1]+' 왜 이렇게 행동할까요?',r[4],[r[4],'빨리 끝내는 것이 가장 중요해서요.','어른의 도움 없이 혼자 하는 것이 언제나 더 좋아서요.'],r[4],{transfer:true})),7);

  // Four more complete bridges toward school-age learning, not a claim of
  // exhaustive national-curriculum coverage.
  const passages=[
    ['미나는 밖에 나가려고 했어요. 창문을 보니 비가 왔어요. 미나는 우산을 챙겼어요.','미나가 우산을 챙긴 까닭은?','비가 왔기 때문이에요.','날이 더워서요.','우산을 버리려고요.'],
    ['준이는 씨앗에 물을 주었어요. 며칠 뒤 작은 싹이 나왔어요.','처음에 준이가 한 일은?','씨앗에 물을 주었어요.','싹을 뽑았어요.','꽃을 꺾었어요.'],
    ['수아는 책을 빌렸어요. 다 읽은 뒤 도서관 책 반납함에 넣었어요.','책을 다 읽은 뒤 무엇을 했나요?','반납했어요.','새 책을 샀어요.','책을 버렸어요.'],
    ['하늘이가 공원에서 꽃을 보았어요. 꽃 위에 벌이 앉아 있어 가까이 가지 않았어요.','꽃에 가까이 가지 않은 이유는?','벌이 있었기 때문이에요.','꽃이 안 보여서요.','밤이 되어서요.'],
    ['아침에 서준이가 냉장고를 열었어요. 우유가 없어서 물을 마셨어요.','서준이가 물을 마신 이유는?','우유가 없었어요.','물이 얼었어요.','물병이 비었어요.'],
    ['지우는 친구의 생일 선물을 준비했어요. 선물을 상자에 넣고 리본을 묶었어요.','리본을 묶기 전에 한 일은?','선물을 상자에 넣었어요.','친구에게 전화했어요.','리본을 풀었어요.'],
    ['민재는 놀이터에 갔지만 문이 닫혀 있었어요. 그래서 근처 공원에서 산책했어요.','민재가 산책한 이유는?','놀이터 문이 닫혀 있었어요.','공원 문이 닫혀 있었어요.','놀이터에서 공을 잃었어요.'],
    ['은행나무 잎은 여름에 초록색이에요. 가을이 되면 노란색으로 바뀌고 떨어져요.','가을에 은행나무 잎은 어떻게 되나요?','노랗게 바뀌고 떨어져요.','하얀 꽃이 돼요.','더 짙은 초록색이 돼요.'],
    ['유나가 물고기 그림을 그리고 있었어요. 파란 색연필이 부러져서 새 색연필을 꺼냈어요.','새 색연필을 꺼낸 까닭은?','쓰던 색연필이 부러졌어요.','그림을 이미 다 그렸어요.','색연필을 잃어버렸어요.'],
    ['마른 수건과 젖은 수건을 햇빛에 널었어요. 한 시간 뒤 젖은 수건이 조금 말랐어요.','시간이 지나면서 젖은 수건은 어떻게 되었나요?','조금 말랐어요.','얼었어요.','더 젖었어요.'],
    ['지민이는 약속 시간보다 일찍 도착했어요. 친구가 올 때까지 벤치에 앉아 기다렸어요.','왜 벤치에 앉았을까요?','친구를 기다리려고요.','집으로 가려고요.','운동장을 달리려고요.'],
    ['학교 앞에서 공사 중이라는 표지판을 보았어요. 은우는 안내된 다른 길로 돌아갔어요.','은우가 다른 길로 간 이유는?','공사 중이라는 안내를 보았어요.','학교에 가기 싫었어요.','친구를 찾았어요.']
  ];
  lesson('ko-reading','ko','D','글에서 이유와 순서 찾기','짧은 글을 읽고 글 속 단서를 이용해 이유·사실·순서를 설명해요.',['ko-coda'],
    '글에서 먼저 일어난 일을 찾고, 질문과 관련 있는 문장을 다시 읽어요. 생각만으로 답하지 않고 글에 있는 단서를 찾아요.',
    '함께 짧은 글을 읽고 “왜 그렇게 했을까?”, “어느 문장에서 알 수 있지?”라고 물어보세요.',
    passages.map((r,i)=>choice('read-'+i,r[1],r[2],[r[2],r[3],r[4]],'글에서 확인해요: '+r[0]+' 따라서 '+r[2],{passage:r[0],reading:true,transfer:i>=4})),8);
  const places=[[2,3],[1,5],[3,2],[4,0],[1,8],[5,4],[9,1],[2,0],[6,7],[7,3],[8,0],[4,9]];
  lesson('ma-place','ma','E','십의 자리와 일의 자리','10개 묶음과 낱개를 두 자리 수로 나타내고 각 자리의 뜻을 알아요.',['ma-bond'],
    '10개씩 묶은 블록 2묶음과 낱개 3개는 23이에요. 2는 십의 자리, 3은 일의 자리예요.',
    '빨대나 색연필을 10개씩 묶어 두 자리 수를 만들어 보세요. 10개 묶음 한 개는 낱개 열 개예요.',
    places.map(([t,o],i)=>tiles('place-'+t+'-'+o,i>=4?'10개씩 묶은 것과 낱개를 보고 두 자리 수를 만들어요.':'블록을 보고 십의 자리와 일의 자리를 채워요.',[String(t),String(o)],Array.from({length:10},(_,x)=>String(x)),t+'묶음은 '+(t*10)+', 낱개 '+o+'개를 합하면 '+(10*t+o)+'이에요.',{tens:t,ones:o,tileLabels:['십의 자리','일의 자리'],transfer:i>=4})),8);
  const englishSentences=[
    ['s1','The cat is on the mat.','고양이는 어디에 있나요?','매트 위','상자 안','문 옆'],
    ['s2','The pig is in the box.','돼지는 어디에 있나요?','상자 안','매트 위','나무 아래'],
    ['s3','The pot is hot.','냄비는 어떤가요?','뜨거워요','차가워요','비어 있어요'],
    ['s4','The cop has a cap.','경찰관에게 있는 것은?','모자','지도','컵'],
    ['s5','The van is big.','밴은 어떤가요?','커요','작아요','빨라요'],
    ['s6','The rat sat on the mat.','매트 위에 앉은 동물은?','쥐','고양이','돼지'],
    ['s7','Dad has a fat pig.','아빠에게 있는 동물은?','돼지','개','쥐'],
    ['s8','The kid can pat the dog.','아이는 어떤 동물을 토닥일 수 있나요?','개','돼지','고양이'],
    ['s9','The man has a tin cup.','남자에게 있는 물건은?','양철 컵','모자','냄비'],
    ['s10','The big lid is on the pot.','큰 뚜껑은 어디에 있나요?','냄비 위','상자 안','매트 아래'],
    ['s11','The sad rat is in the box.','슬픈 쥐는 어디에 있나요?','상자 안','매트 위','냄비 옆']
  ];
  lesson('en-sentence','en','D','짧은 영어 문장 듣고 이해하기','친숙한 낱말로 이루어진 문장을 듣고 위치·물건·상태를 알아요.',['en-listen','en-cvc'],
    'The cat is on the mat. cat은 고양이, on은 위에 있다는 뜻이에요. 문장 전체를 듣고 누가 어디 있는지 알아봐요.',
    '아는 물건을 책 위나 상자 안에 넣고 on, in 표현을 같이 말해 보세요.',
    englishSentences.map((r,i)=>choice('sentence-'+r[0],r[2],r[3],[r[3],r[4],r[5]],r[1]+' · '+r[3]+'가 정답이에요.',{audio:{stage:'E1',key:r[0],kind:'sentence'},answerText:r[1],transfer:i>=4})),8);
  const stories=[
    ['손 씻기','물을 묻혀요','비누로 손을 문질러요','물로 깨끗이 헹궈요'],
    ['편지 보내기','편지를 써요','봉투에 넣어요','우체통에 넣어요'],
    ['씨앗 심기','흙에 작은 구멍을 내요','씨앗을 넣어요','흙을 덮고 물을 줘요'],
    ['그림 완성하기','종이를 준비해요','그림을 그려요','색을 칠해요'],
    ['외출 준비','신발을 찾아요','발에 신어요','문을 나서요'],
    ['책 빌리고 반납하기','도서관에서 빌려요','책을 읽어요','도서관에 반납해요'],
    ['주스 마시기','컵을 준비해요','주스를 컵에 따라요','컵에 담긴 주스를 마셔요'],
    ['선물 준비하기','선물을 상자에 넣어요','상자를 포장해요','친구에게 건네요'],
    ['비 오는 날 외출하기','창밖에 비를 확인해요','우산을 펴요','비 오는 길을 걸어요'],
    ['우유를 냉장고에 두기','우유를 사요','집으로 가져와요','냉장고에 넣어요'],
    ['블록 탑 만들기','블록을 가져와요','블록을 쌓아요','완성된 탑을 살펴봐요'],
    ['친구에게 그림 선물하기','그림을 그려요','그림을 봉투에 넣어요','친구에게 줘요']
  ];
  lesson('play-story','play','D','일의 순서 연결하기','생활 속 행동의 자연스러운 앞뒤 관계를 생각하고 순서대로 배치해요.',['play-pattern'],
    '편지를 보내려면 먼저 글을 쓰고, 다음에 봉투에 넣고, 마지막에 발송해요. 앞 단계가 있어야 다음 단계가 가능해요.',
    '일상에서 세 가지 행동의 순서를 설명해 보세요. 여러 순서가 가능한 상황에서는 이유를 존중해요.',
    stories.map((r,i)=>tiles('story-'+i,r[0]+' · '+(i===3?'종이에 밑그림을 먼저 그리고 그 그림을 칠하는 순서로 놓아요.':i===8?'비를 확인하고 젖지 않게 나가는 순서로 놓아요.':'앞 단계가 있어야 다음 단계가 가능한 순서로 놓아요.'),r.slice(1),i%2?[r[2],r[3],r[1]]:[r[3],r[1],r[2]],r.slice(1).join(' → '),{tileLabels:['먼저','다음','마지막'],transfer:i>=4})),7);

  // v21 expansion: append (never reorder existing variants or change saved IDs).
  function extend(id,variants){skills.find(l=>l.id===id).variants.push(...variants);}
  const moreBonds=[[5,1],[5,2],[6,1],[7,2],[8,3],[9,4],[10,2],[10,6]];
  extend('ma-bond',moreBonds.map(([n,a],i)=>i%2===0?
    {id:'bond-v21-split-'+n+'-'+a,kind:'split',prompt:'구슬 '+n+'개를 왼쪽 '+a+'개, 나머지는 오른쪽에 놓아요.',total:n,left:a,emoji:'🔵',objectLabel:'구슬',answer:[a,n-a],feedback:a+' + '+(n-a)+' = '+n,transfer:true}:
    tiles('bond-v21-equation-'+n+'-'+a,'두 묶음을 합치면 '+n+'이에요. 빈칸을 채워요.',[N(n-a)],Array.from({length:10},(_,j)=>N(j+1)),a+' + '+(n-a)+' = '+n,{display:n+' = '+a+' + □',tileLabels:['나머지 부분'],transfer:true})));
  const listenExtra=[['fan','🌀','선풍기'],['bat','🦇','박쥐'],['rat','🐀','쥐'],['van','🚐','승합차'],['pan','🍳','프라이팬'],['mop','🧹','대걸레'],['log','🪵','통나무'],['kid','🧒','아이']];
  extend('en-listen',listenExtra.map((r,i)=>choice('listen-v21-'+r[0],'영어 낱말을 듣고 뜻을 찾아요.',wordVisual(r),[r,listenExtra[(i+2)%8],listenExtra[(i+5)%8],listenExtra[(i+7)%8]].map(wordVisual),r[0]+' = '+r[2],{audio:{stage:'E1',key:r[0]},transfer:true,answerText:r[0]})));
  // English word 'bat' is polysemous: the audio alone cannot distinguish a
  // flying animal from a sports implement. Only one possible meaning is offered.
  const makeChoices=(prefix,rows)=>rows.map((r,i)=>choice(prefix+'-'+i,r[0],r[1],r.slice(1,4),r[4],{transfer:i>=3,...(r[5]||{})}));
  lesson('ko-meaning','ko','C','문장에 어울리는 낱말','앞뒤 문장을 보고 알맞은 뜻의 낱말을 골라요.',['ko-cv'],
    '“문을 닫았어요”의 반대 행동은 문을 여는 거예요. 무엇을 하는지 문장 속에서 살펴봐요.',
    '집 안에서 반대 행동을 찾아 두 문장으로 말해 보세요.',makeChoices('meaning',[
      ['문을 열다의 반대는?','문을 닫다','문을 그리다','문을 만들다','열다와 닫다는 반대 행동이에요.'],
      ['큰 상자와 반대 크기의 상자는?','작은 상자','무거운 상자','새 상자','크다와 작다는 크기를 비교하는 말이에요.'],
      ['해가 뜨는 때는 아침이에요. 해가 지는 때는?','저녁','점심','새벽','해가 넘어갈 때는 저녁이에요.'],
      ['간식을 다 먹고 빈 접시가 되었어요. 먹기 전 접시는?','간식이 담긴 접시','깨진 접시','떨어진 접시','먹기 전에는 간식이 접시에 있었어요.'],
      ['목이 말라요. 무슨 행동이 어울릴까요?','물을 마셔요','책을 접어요','신발을 신어요','목이 마를 때 물을 마셔요.'],
      ['비가 그치고 구름 사이로 해가 나왔어요. 날씨는?','맑아졌어요','눈이 와요','비가 더 많이 와요','해가 나왔으므로 맑아지는 날씨예요.'],
      ['반가운 친구를 보고 활짝 웃었어요. 어떤 마음일까요?','기뻐요','무서워요','지루해요','반가운 마음은 기쁜 표정으로 나타날 수 있어요.'],
      ['길을 잘 몰라 헤맸어요. 어떤 행동이 도움이 될까요?','길을 물어요','눈을 감아요','신발을 벗어요','길을 물으면 방향을 알 수 있어요.'],
      ['바닥에 물을 쏟았어요. 무엇을 해야 할까요?','물을 닦아요','물을 더 쏟아요','종이를 찢어요','미끄럽지 않게 물을 닦아요.'],
      ['친구와 약속을 했어요. 약속 시간에 늦는다면?','늦는다고 알려요','친구를 잊어요','시계를 숨겨요','기다리는 친구에게 상황을 알려요.'],
      ['종이가 찢어지지 않게 가방에 넣었어요. 어떤 모습인가요?','조심스럽게 넣어요','세게 잡아당겨요','아무렇게나 던져요','조심스럽게 하면 종이가 보호돼요.'],
      ['똑같은 모양을 하나 더 찾으려고 해요. 무엇을 비교할까요?','모양','냄새','소리','같은 모양인지 눈으로 비교해요.']
    ]),6);
  lesson('ko-context-spell','ko','E','문맥 속 맞춤법','발음이 비슷한 낱말이라도 문장 뜻에 맞게 써요.',['ko-coda','ko-reading'],
    '“책을 읽어요”에서 글자를 보고 뜻을 알아내는 행동은 읽다예요. 소리와 뜻을 함께 확인해요.',
    '생활 속 낱말을 한 문장씩 만들어 뜻을 비교해 보세요.',makeChoices('context-spell',[
      ['도서관에서 책을 ___.','읽어요','잃어요','익어요','책을 보고 내용을 이해하는 것은 읽어요.'],
      ['숙제할 때 연필로 글씨를 ___.','써요','서요','쏘아요','글씨는 쓰는 것이에요.'],
      ['친구가 오기를 문 앞에서 ___.','기다려요','기달려요','기다라요','기다리다의 활용은 기다려요예요.'],
      ['비가 올 것 같아 우산을 ___.','챙겨요','챙겨여','챙겨요요','챙기다에 -어요를 붙인 챙겨요가 맞아요.'],
      ['달력으로 오늘의 날짜를 ___.','확인해요','화긴해요','확인헤요','확인하다가 기본 낱말이에요.'],
      ['아픈 친구가 빨리 ___.','낫기를 바라요','낮기를 바라요','낳기를 바라요','병이나 상처가 좋아지는 것은 낫다예요.'],
      ['잃어버린 열쇠를 드디어 ___.','찾았어요','찼았어요','차잤어요','찾다에 -았어요를 붙여 찾았어요라고 써요.'],
      ['친구에게 선물을 ___.','줬어요','줘써요','주어써요','주었어요를 줄이면 줬어요예요.'],
      ['밤하늘에 별이 많이 ___.','보여요','보여여','보이어요요','보이다를 활용하면 보여요예요.'],
      ['물병에 물을 가득 ___.','채워요','체워요','채워여','비어 있는 부분을 가득하게 하는 말은 채우다예요.'],
      ['친구와 힘을 합쳐 어려운 일을 ___.','해냈어요','해냇어요','해낫어요','해내다에 -었어요를 붙이면 해냈어요예요.'],
      ['종이비행기가 하늘로 ___.','날아가요','나라가요','날라가요','날다와 가다를 합쳐 날아가요라고 써요.']
    ]),7);
  lesson('ko-evidence','ko','F','글에서 단서 찾기','짧은 글의 정보로 결론을 추론하고 그 근거를 찾을 수 있어요.',['ko-reading'],
    '“우산이 젖어 있었어요. 바닥에 빗물이 고였어요.”라는 글은 비가 왔음을 알려 주는 단서가 있어요.',
    '짧은 글을 읽고 결론을 내릴 때 글 속 어느 부분을 사용했는지 말해 보세요.',makeChoices('evidence',[
      ['무엇을 가장 자연스럽게 짐작할 수 있나요?','밖에 비가 왔어요.','눈이 많이 왔어요.','햇볕이 강했어요.','젖은 우산과 빗물이 단서예요.',{passage:'현관에 젖은 우산이 세워져 있었어요. 바닥에 빗물이 조금 고여 있었어요.',reading:true}],
      ['준이가 한 행동의 까닭은?','책이 젖지 않게 하려고요.','책을 숨기려고요.','가방을 버리려고요.','비가 올 때 책을 비닐에 넣었다는 내용이 단서예요.',{passage:'비가 오기 시작했어요. 준이는 빌려 온 책을 비닐에 넣은 뒤 가방에 넣었어요.',reading:true}],
      ['어느 말이 근거인가요?','씨앗에서 작은 싹이 나왔다.','화분이 파란색이다.','화분 이름이 다르다.','싹이 나온 것은 씨앗이 자란 증거예요.',{passage:'민지는 화분에 씨앗을 심었어요. 며칠 뒤 작은 싹이 나왔어요. 파란 화분이에요.',reading:true}],
      ['가장 알맞은 제목은?','도서관 책을 빌리고 반납했어요','새 장난감을 샀어요','친구와 운동했어요','글 전체는 책의 대여와 반납을 다뤄요.',{passage:'수지는 도서관에서 책을 빌렸어요. 집에서 읽고 일주일 뒤 도서관에 돌려주었어요.',reading:true}],
      ['어떤 행동이 다음에 알맞을까요?','방송을 듣고 안내 장소로 가요.','안내를 듣지 않고 아무 길로 가요.','방송 기계를 끄러 가요.','장소가 바뀌었다는 안내를 따라야 해요.',{passage:'운동장 행사가 비 때문에 강당으로 바뀌었다고 방송했어요. 학생들은 방송을 들었어요.',reading:true}],
      ['소윤이는 왜 시간을 확인했나요?','버스 출발에 늦지 않으려고요.','학교 시간을 바꾸려고요.','시계를 고치려고요.','버스가 곧 출발한다는 내용이 단서예요.',{passage:'버스가 10분 뒤 출발한다고 안내판에 적혀 있었어요. 소윤이는 손목시계를 보았어요.',reading:true}],
      ['한 시간 뒤 아직 축축한 것은?','처음 젖어 있던 수건','처음 말라 있던 수건','두 수건 모두','젖은 수건은 아직 축축하다고 글에서 말해요.',{passage:'마른 수건과 젖은 수건을 널었어요. 한 시간 뒤 마른 수건은 그대로 말라 있고 젖은 수건은 아직 축축했어요.',reading:true}],
      ['민호의 계획이 바뀐 이유는?','놀이터가 닫혀 있었기 때문이에요.','공원에 꽃이 없었어요.','친구가 이사했어요.','놀이터 문이 닫혀 있었다는 문장이 이유예요.',{passage:'민호는 놀이터에 가려 했어요. 문에 오늘 휴무라고 적혀 있었어요. 그래서 공원으로 향했어요.',reading:true}],
      ['어떤 정보를 확인해야 하나요?','대여 기간과 반납일','책 표지의 색만','도서관 창문의 크기','책을 제때 반납하려면 반납일을 알아야 해요.',{passage:'책을 빌리는 수빈에게 사서 선생님이 반납일이 적힌 종이를 건넸어요.',reading:true}],
      ['지우에게 필요한 물건은?','우산','선풍기','수영모','외출할 때 비가 올 것이라는 예보가 단서예요.',{passage:'지우는 밖에 나갈 준비를 했어요. 날씨 예보는 몇 분 뒤 비가 온다고 했어요.',reading:true}],
      ['글에서 알 수 없는 것은?','화분을 누가 샀는지','잎이 시들었다는 사실','물을 주었다는 사실','누가 화분을 샀는지는 글에 나오지 않아요.',{passage:'화분의 잎이 시들어 있었어요. 영희는 흙에 물을 주고 창가로 옮겼어요.',reading:true}],
      ['가장 알맞은 결론은?','물건을 사용한 뒤 제자리에 두면 찾기 쉬워요.','물건은 버려야 해요.','모든 물건은 책상 위에만 둬요.','연필을 연필통에 두자 다음 날 바로 찾았어요.',{passage:'어제 민지는 연필을 연필통에 넣었어요. 오늘 숙제를 할 때 연필통에서 바로 찾았어요.',reading:true}]
    ]),8);
  // Arithmetic variants are generated from transparent, bounded inputs. Every
  // choice includes one computed answer; transfer uses a real-life context.
  function numOpts(n){const pool=[n,n+1,n-1,n+2,n+3,n-2].filter(x=>x>=0);return [...new Set(pool)].slice(0,4).map(N);}
  const addsub=[[2,3,1],[5,2,-1],[4,3,1],[6,2,-1],[3,4,1],[9,4,-1],[1,6,1],[8,5,-1],[2,7,1],[10,3,-1],[6,3,1],[7,4,-1]];
  lesson('ma-addsub','ma','C','더하고 덜어 내기','10 이내의 덧셈과 뺄셈을 상황과 식으로 연결해요.',['ma-bond'],
    '사과 2개에 3개를 더하면 5개예요. 5개 중 2개를 덜어 내면 3개가 남아요.',
    '단추 6개로 몇 개를 더하거나 덜어 보세요.',addsub.map(([a,b,op],i)=>{
      const n=a+op*b,sign=op===1?'+':'−';
      return choice('addsub-'+i,i<4?'계산해 보세요.':op===1?'연필 '+a+'자루에 '+b+'자루를 더 가져왔어요. 모두 몇 자루일까요?':'연필 '+a+'자루 중 '+b+'자루를 나눠 주었어요. 몇 자루 남을까요?',N(n),numOpts(n),a+' '+sign+' '+b+' = '+n,{...(i<4?{display:a+' '+sign+' '+b+' = □'}:{}),transfer:i>=4});
    }),6);
  const tenNums=[1,2,3,4,5,6,7,8,9,10,11,12];
  lesson('ma-ten','ma','D','10을 만들고 넘기기','10을 기준으로 수를 모아 두 자리 수와 덧셈을 이해해요.',['ma-bond','ma-addsub'],
    '8에 2를 더하면 10이에요. 8+5는 8+2+3으로 생각하면 13이에요.',
    '물건 열 개를 한 묶음으로 만들고 남은 개수를 세어 보세요.',tenNums.map((a,i)=>{
      const x=i<5?a:i%5+6,y=i<5?10-a:4+i%4,n=x+y;
      return choice('ten-v21-'+i,i<5?'10이 되려면 몇 개를 더해야 할까요?':'구슬 '+x+'개와 '+y+'개를 한데 모으면 몇 개일까요?',N(i<5?y:n),numOpts(i<5?y:n),i<5?x+' + '+y+' = 10':x+' + '+y+' = '+n+(x+y>=10?' (10개 묶음과 낱개 '+(n-10)+'개)':''),{...(i<5?{display:x+' + □ = 10'}:{}),transfer:i>=4});
    }),7);
  // v23 content revisions: retain the exact v22 IDs for migration/audit.
  // Replaced items get new identities; old evidence is retained separately.
  const evidence23=skills.find(l=>l.id==='ko-evidence');
  evidence23.previousIds=evidence23.variants.map(q=>q.id);
  evidence23.rev=2;
  evidence23.revisionEvidence=['evidence-v23-growth','evidence-v23-hall','evidence-v23-return'];
  evidence23.variants[2]=choice('evidence-v23-growth','씨앗이 자랐다는 것을 보여 주는 문장을 골라요.','며칠 뒤 작은 싹이 나왔어요.',
    ['민지는 화분에 씨앗을 심었어요.','며칠 뒤 작은 싹이 나왔어요.','파란 화분이에요.'],'작은 싹이 나왔다는 문장이 씨앗이 자란 근거예요.',
    {passage:evidence23.variants[2].passage,reading:true,transfer:true});
  evidence23.variants[4]=choice('evidence-v23-hall','방송을 들은 학생들은 행사에 가려면 어디로 가야 하나요?','강당',
    ['강당','운동장','교실'],'운동장 행사가 비 때문에 강당으로 바뀌었다고 방송했어요.',
    {passage:evidence23.variants[4].passage,reading:true,transfer:true});
  // Clarify the purpose of checking the lent book without guessing context.
  evidence23.variants[8]=choice('evidence-v23-return','책을 제때 반납하려면 종이에서 무엇을 확인해야 하나요?','반납일',
    ['반납일','책 표지의 색','도서관 창문의 크기'],'반납일을 알면 책을 제때 돌려줄 수 있어요.',
    {passage:evidence23.variants[8].passage,reading:true,transfer:true});
  const ten23=skills.find(l=>l.id==='ma-ten');
  ten23.previousIds=ten23.variants.map(q=>q.id);
  ten23.rev=2;
  ten23.requiredTransfer='tenframe';
  function tenFrame(id,a,b){
    const moved=10-a,ones=a+b-10;
    return {id,kind:'tenframe',prompt:'10칸을 가득 채우고 십의 자리와 일의 자리를 골라요.',startCount:a,poolCount:b,
      answer:[moved,1,ones],feedback:a+'개에 '+moved+'개를 옮겨 10을 만들어요. 남은 '+ones+'개와 합쳐 '+(a+b)+'개(10 한 묶음, 낱개 '+ones+'개)예요.',transfer:true};
  }
  const oldModels=ten23.variants.slice(0,2);
  ten23.variants[0]=tenFrame('ten-v23-model',8,5);
  ten23.variants[1]=tenFrame('ten-v23-guided',7,4);
  ten23.variants.push(...oldModels);
  const pairs=[[1,9],[2,9],[3,7],[4,8],[5,5],[6,7],[7,3],[7,8],[8,2],[8,4],[9,1],[9,9],[6,4],[5,9],[4,6],[3,9]];
  ten23.variants.push(...pairs.map(([a,b])=>tenFrame('ten-v23-'+a+'-'+b,a,b)));
  const groups=[[2,3],[3,2],[2,4],[4,2],[3,4],[4,3],[5,2],[2,5],[3,5],[5,3],[4,4],[6,2]];
  lesson('ma-multiply','ma','E','같은 수씩 묶어 곱하기','같은 개수의 묶음을 반복 덧셈과 곱셈으로 나타내요.',['ma-addsub'],
    '3개씩 2그릇에 담으면 3+3, 또는 2×3으로 모두 6개예요.',
    '간식을 같은 개수씩 여러 접시에 놓고 전체 개수를 세어 보세요.',groups.map(([g,n],i)=>
      choice('multiply-'+i,i<4?'모두 몇 개일까요?':'접시 '+g+'개에 사과를 '+n+'개씩 놓았어요. 모두 몇 개일까요?',N(g*n),numOpts(g*n),g+'묶음에 '+n+'개씩: '+Array(g).fill(n).join(' + ')+' = '+g*n,{...(i<4?{display:Array(g).fill('●'.repeat(n)).join(' / '),visualGroups:Array(g).fill(n)}:{}),transfer:i>=4})),7);
  const divisions=[[6,2],[8,2],[9,3],[12,3],[15,3],[16,4],[18,3],[20,4],[10,2],[12,4],[21,3],[24,4]];
  lesson('ma-divide','ma','F','똑같이 나누기','나머지 없이 똑같이 나누고 곱셈으로 답을 확인해요.',['ma-multiply'],
    '12개를 3명에게 똑같이 나누면 한 사람에 4개씩이에요. 3×4=12로 확인해요.',
    '실제로 블록을 2~4개의 같은 묶음으로 나누어 보세요.',divisions.map(([n,g],i)=>
      choice('divide-'+i,i<4?'한 묶음에 몇 개씩 들어갈까요?':'사탕 '+n+'개를 친구 '+g+'명에게 똑같이 나눠요. 한 명에 몇 개씩인가요?',N(n/g),numOpts(n/g),n+' ÷ '+g+' = '+n/g+' · '+g+' × '+n/g+' = '+n,{...(i<4?{display:n+' ÷ '+g+' = □'}:{}),transfer:i>=4})),7);
  const mixedLetters='AaBbCcDdEeFfGgHhIiJjKkLl'.match(/../g);
  lesson('en-letter-case','en','B','알파벳 대문자와 소문자','같은 알파벳의 대문자와 소문자를 연결해요.',['en-listen'],
    'A와 a는 모양이 다르지만 같은 알파벳이에요. B와 b도 짝이에요.',
    '상자나 책에서 대문자와 소문자를 찾아 같은 글자끼리 짝지어 보세요.',mixedLetters.map((x,i)=>{
      const upper=i%2===0,shown=x[upper?0:1],answer=x[upper?1:0],pool=mixedLetters.map(y=>y[upper?1:0]);
      return choice('case-'+i,upper?'같은 글자의 소문자를 골라요.':'같은 글자의 대문자를 골라요.',answer,[answer,pool[(i+3)%12],pool[(i+6)%12],pool[(i+9)%12]],x[0]+'와 '+x[1]+'는 같은 알파벳이에요.',{display:shown,transfer:i>=3});
    }),5);
  const readWords=[['hat','모자'],['bed','침대'],['map','지도'],['fox','여우'],['cup','컵'],['bag','가방'],['pen','펜'],['pig','돼지'],['dog','개'],['cat','고양이'],['box','상자'],['pot','냄비']];
  lesson('en-word-read','en','E','영어 낱말 읽고 뜻 연결하기','짧은 영어 철자를 읽고 낱말의 뜻을 찾아요.',['en-cvc','en-listen'],
    'c-a-t를 이어 읽으면 cat, 고양이라는 뜻이에요. 소리와 철자를 연결해 읽어 봐요.',
    '배운 영어 낱말을 종이에 적고 물건이나 그림을 찾아보세요.',readWords.map((r,i)=>
      choice('word-read-'+r[0],'영어 낱말을 읽고 뜻을 골라요.',r[1],[r[1],readWords[(i+3)%12][1],readWords[(i+6)%12][1],readWords[(i+9)%12][1]],r[0]+' = '+r[1],{display:r[0],transfer:i>=3})),6);
  lesson('en-text-read','en','F','영어 문장 읽고 정보 찾기','짧은 영어 문장에서 사람·물건·위치·상태 정보를 찾을 수 있어요.',['en-word-read','en-sentence'],
    'The cat is in the box. cat은 고양이, in the box는 상자 안을 뜻해요.',
    '집에서 물건의 위치를 짧은 영어 문장으로 읽어 보세요.',makeChoices('en-text',[
      ['어디에 있나요?','상자 안','상자 위','책상 아래','in the box = 상자 안',{passage:'The cat is in the box.'}],
      ['어떤 동물인가요?','개','고양이','돼지','dog = 개',{passage:'I see a dog.'}],
      ['무엇을 가지고 있나요?','펜','지도','컵','a pen = 펜',{passage:'I have a pen.'}],
      ['무슨 색인가요?','빨간색','파란색','초록색','red = 빨간색',{passage:'The bag is red.'}],
      ['어디에 있나요?','침대 위','상자 안','문 옆','on the bed = 침대 위',{passage:'The hat is on the bed.'}],
      ['어떤 상태인가요?','뜨거워요','차가워요','작아요','hot = 뜨거운',{passage:'The cup is hot.'}],
      ['어떤 동물을 보나요?','돼지','개','여우','pig = 돼지',{passage:'She sees a pig.'}],
      ['무엇을 가지고 있나요?','지도','냄비','모자','a map = 지도',{passage:'He has a map.'}],
      ['어떤 크기인가요?','작아요','커요','길어요','small = 작은',{passage:'The box is small.'}],
      ['어디에 있나요?','의자 아래','의자 위','상자 안','under the chair = 의자 아래',{passage:'The dog is under the chair.'}],
      ['몇 개 있나요?','두 개','한 개','세 개','two = 둘',{passage:'I have two cups.'}],
      ['무엇을 원하나요?','물','펜','가방','water = 물',{passage:'I want water.'}]
    ]),8);
  lesson('play-shapes','play','E','도형의 특징으로 분류하기','평면도형의 변과 꼭짓점을 관찰하고 특징으로 분류해요.',['play-sort'],
    '세모는 직선 세 개와 꼭짓점 세 개로 이루어져요. 크기나 색이 달라도 특징은 같아요.',
    '종이 위나 집에서 삼각형, 사각형, 원을 찾아 특징을 이야기해 보세요.',makeChoices('shape-feature',[
      ['직선 변이 3개인 도형은?','△ 삼각형','○ 원','□ 사각형','삼각형은 변이 3개예요.'],
      ['직선 변과 꼭짓점이 없는 도형은?','○ 원','△ 삼각형','□ 사각형','원은 둥근 곡선으로 이어져요.'],
      ['직선 변이 4개인 도형은?','□ 사각형','△ 삼각형','○ 원','사각형은 변이 4개예요.'],
      ['삼각형 꼭짓점은 몇 개인가요?','3개','2개','4개','삼각형에는 꼭짓점 3개가 있어요.'],
      ['정사각형의 네 변 길이는?','모두 같아요','한 변만 길어요','모두 달라요','정사각형은 네 변이 모두 같아요.'],
      ['아래 중 정사각형과 변의 개수가 같은 도형은?','▭ 직사각형','△ 삼각형','○ 원','정사각형과 직사각형은 모두 변이 4개예요.'],
      ['둥근 접시의 테두리와 가까운 모양은?','○ 원','△ 삼각형','□ 사각형','동그란 접시의 테두리는 원 모양이에요.'],
      ['꼭짓점 5개, 변 5개 도형은?','오각형','삼각형','사각형','오각형은 변과 꼭짓점이 각각 5개예요.'],
      ['꼭짓점 6개인 다각형의 변은 몇 개?','6개','5개','7개','닫힌 다각형에서 변과 꼭짓점의 개수는 같아요.'],
      ['삼각형을 돌려 놓으면 변의 개수는?','그대로 3개','4개가 돼요','2개가 돼요','방향이 달라져도 도형의 변은 그대로예요.'],
      ['원 두 개의 크기가 달라요. 공통점은?','둘 다 곡선 둘레예요','둘 다 변이 3개예요','둘 다 꼭짓점이 있어요','크기가 달라도 원은 둥근 곡선으로 이어져요.'],
      ['직사각형 색칠을 바꿨어요. 꼭짓점 개수는?','그대로 4개','3개가 돼요','0개가 돼요','색은 도형의 변과 꼭짓점을 바꾸지 않아요.']
    ]),7);
  const observations=[
    ['사과 4개, 배 2개, 귤 3개','어떤 과일이 가장 많나요?','사과','배','귤','4가 3과 2보다 많아요.'],
    ['빨강 2개, 파랑 5개, 초록 3개','어떤 색이 가장 많나요?','파랑','빨강','초록','5가 가장 큰 수예요.'],
    ['월요일 3쪽, 화요일 5쪽, 수요일 2쪽','어느 날 가장 적게 읽었나요?','수요일','월요일','화요일','2가 가장 작은 수예요.'],
    ['고양이 2표, 강아지 6표, 토끼 3표','어떤 동물이 가장 많은 표를 받았나요?','강아지','고양이','토끼','6표가 가장 많아요.'],
    ['연필 4개, 지우개 2개, 자 1개','연필과 지우개를 합치면?','6개','5개','7개','4+2=6이에요.'],
    ['빨대 A 8cm, B 5cm, C 6cm','가장 짧은 빨대는?','B','A','C','5cm가 가장 짧아요.'],
    ['사탕 7개, 쿠키 4개, 과자 2개','사탕은 쿠키보다 몇 개 많나요?','3개','2개','4개','7−4=3이에요.'],
    ['민지 3권, 준이 4권, 수아 5권','세 사람이 읽은 책은 모두 몇 권?','12권','11권','13권','3+4+5=12예요.'],
    ['기온: 오전 12도, 낮 19도, 저녁 15도','어느 때 가장 따뜻했나요?','낮','오전','저녁','19도가 가장 높아요.'],
    ['버스 10대, 자동차 7대, 자전거 5대','버스와 자동차의 차이는?','3대','5대','2대','10−7=3이에요.'],
    ['상자 A 2개, B 4개, C 6개','B와 C를 합치면?','10개','8개','12개','4+6=10이에요.'],
    ['식물 A 9cm, B 12cm, C 7cm','가장 큰 식물과 작은 식물의 길이 차이는?','5cm','3cm','2cm','12−7=5cm예요.']
  ];
  lesson('play-data','play','F','관찰한 자료로 판단하기','표처럼 정리된 자료에서 비교하고 근거를 말할 수 있어요.',['play-sort'],
    '조사한 수량을 나란히 적으면 비교하기 쉬워요. 가장 큰 수와 작은 수를 찾아 보세요.',
    '가족의 좋아하는 과일을 표로 정리하고 가장 많은 항목을 찾아 보세요.',observations.map((r,i)=>
      choice('data-'+i,r[1],r[2],r.slice(2,5),r[5],{passage:r[0],dataRows:r[0].split(', ').map(part=>{const m=part.match(/^(.*?)\s*(\d+)(개|쪽|표|cm|권|도|대)$/);return {label:m[1].trim(),value:Number(m[2]),unit:m[3]};}),transfer:i>=3})),8);

  const basis={
    ko:{scope:'한글 자모·음절·받침 및 초등 기초 독해',sources:['https://eric.ed.gov/?id=EJ860915','https://ies.ed.gov/ncee/WWC/PracticeGuide/21']},
    ma:{scope:'누리과정 수량, 1~2학년군 수의 구성·자릿값·시각',sources:['https://ies.ed.gov/ncee/wwc/PracticeGuide/18','https://ies.ed.gov/ncee/wwc/PracticeGuide/26']},
    en:{scope:'영어 선택 노출·기초 파닉스 및 듣기 (모국어 과정과 구별)',sources:['https://ies.ed.gov/ncee/WWC/PracticeGuide/21','https://abc.duolingo.com/how-we-teach']},
    play:{scope:'누리과정 놀이·생활 안전·관찰·규칙·순서',sources:['https://srcd.onlinelibrary.wiley.com/doi/full/10.1111/cdev.13730','https://www.moe.go.kr/boardCnts/viewRenew.do?boardID=294&boardSeq=78061&lev=0&m=020402&opType=N&s=moe&statusYN=W']}
  };
  const practice={
    'ko-syllable':{sub:'ko',learn:'sound',label:'첫 글자 소리 연습'},'ko-cv':{sub:'ko',learn:'dict',tier:'easy',label:'쉬운 글자 받아쓰기'},'ko-coda':{sub:'ko',learn:'dict',tier:'mid',label:'받침 받아쓰기'},
    'ko-reading':{sub:'ko',learn:'read',tier:'easy',label:'짧은 글 더 읽기'},'ko-meaning':{sub:'ko',learn:'vocab',tier:'easy',label:'낱말 뜻 더 연습하기'},'ko-context-spell':{sub:'ko',learn:'level',level:'medium',label:'문맥 맞춤법 연습'},'ko-evidence':{sub:'ko',learn:'read',tier:'hard',label:'읽기 이해 더 연습하기'},
    'ma-count':{sub:'ma',learn:'unit',unit:'m_count20',diff:1,label:'수 세기 더 연습하기'},'ma-bond':{sub:'ma',learn:'unit',unit:'m_bond10',diff:1,label:'가르기·모으기 더 연습하기'},'ma-clock':{sub:'ma',learn:'unit',unit:'m_clock_hour',diff:1,label:'정각 읽기 더 연습하기'},'ma-place':{sub:'ma',learn:'unit',unit:'m_place100',diff:1,label:'자릿값 더 연습하기'},
    'ma-addsub':{sub:'ma',learn:'unit',unit:'m_addsub10',diff:1,label:'더하기·빼기 더 연습하기'},'ma-ten':{sub:'ma',learn:'unit',unit:'m_bond_to10',diff:1,label:'10 만들기 더 연습하기'},'ma-multiply':{sub:'ma',learn:'unit',unit:'m_mul_meaning',diff:1,label:'묶어 세기 더 연습하기'},'ma-divide':{sub:'ma',learn:'unit',unit:'m_div_meaning',diff:1,label:'나눗셈 더 연습하기'},
    'en-listen':{sub:'en',learn:'piclisten',tier:'easy',label:'듣고 그림 찾기'},'en-sound':{sub:'en',learn:'first',label:'알파벳 첫소리 연습'},'en-cvc':{sub:'en',learn:'gpc',stage:'E1',label:'글자와 소리 더 연습하기'},'en-sentence':{sub:'en',learn:'sent',stage:'E1',label:'짧은 문장 더 듣기'},'en-letter-case':{sub:'en',learn:'gpc',stage:'E0',label:'알파벳 글자 연습'},'en-word-read':{sub:'en',learn:'pic',tier:'easy',label:'그림 낱말 더 읽기'},'en-text-read':{sub:'en',learn:'sent',stage:'E1',label:'짧은 문장 듣기 연습'},
    'play-sort':{sub:'play',learn:'color',tier:'easy',label:'색깔 분류 놀이'},'play-pattern':{sub:'play',learn:'pattern',tier:'easy',label:'규칙 더 찾아보기'},'play-safety':{sub:'play',learn:'safety',tier:'easy',label:'생활 안전 퀴즈'},'play-story':{sub:'play',learn:'story',tier:'easy',label:'그림 순서 놀이'},'play-shapes':{sub:'play',learn:'shape',tier:'mid',label:'도형 퍼즐'},'play-data':{sub:'ma',learn:'unit',unit:'m_data_bar',diff:1,label:'그림그래프 읽기'}
  };
  for(const l of skills){l.basis=basis[l.subject];l.practice=practice[l.id]||null;}
  const byId=Object.fromEntries(skills.map(s=>[s.id,s]));
  return {skills,byId,subjects,stages};
});
