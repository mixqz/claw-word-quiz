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
    stories.map((r,i)=>tiles('story-'+i,r[0]+' · 자연스러운 순서대로 놓아요.',r.slice(1),i%2?[r[2],r[3],r[1]]:[r[3],r[1],r[2]],r.slice(1).join(' → '),{tileLabels:['먼저','다음','마지막'],transfer:i>=4})),7);

  const basis={
    ko:{scope:'한글 자모·음절·받침 및 초등 기초 독해',sources:['https://eric.ed.gov/?id=EJ860915','https://ies.ed.gov/ncee/WWC/PracticeGuide/21']},
    ma:{scope:'누리과정 수량, 1~2학년군 수의 구성·자릿값·시각',sources:['https://ies.ed.gov/ncee/wwc/PracticeGuide/18','https://ies.ed.gov/ncee/wwc/PracticeGuide/26']},
    en:{scope:'영어 선택 노출·기초 파닉스 및 듣기 (모국어 과정과 구별)',sources:['https://ies.ed.gov/ncee/WWC/PracticeGuide/21','https://abc.duolingo.com/how-we-teach']},
    play:{scope:'누리과정 놀이·생활 안전·관찰·규칙·순서',sources:['https://srcd.onlinelibrary.wiley.com/doi/full/10.1111/cdev.13730','https://www.moe.go.kr/boardCnts/viewRenew.do?boardID=294&boardSeq=78061&lev=0&m=020402&opType=N&s=moe&statusYN=W']}
  };
  for(const l of skills)l.basis=basis[l.subject];
  const byId=Object.fromEntries(skills.map(s=>[s.id,s]));
  return {skills,byId,subjects,stages};
});
