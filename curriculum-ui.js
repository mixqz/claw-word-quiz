/* Independent v19 learning-path UI. Uses the legacy app's child-scoped storage adapter.
   No analytics, external requests, global localStorage access, or remote models. */
(function(root){
  'use strict';
  const D=root.CWQCurriculumData,E=root.CWQCurriculum,A=root.CWQCurriculumArt;
  if(!D||!E)return;
  const $=id=>document.getElementById(id);
  const esc=v=>String(v==null?'':v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const labels={unseen:'아직 배우지 않음',learning:'배우는 중',verified:'새 변형 확인',retained:'간격 복습 확인',due:'복습할 때'};
  const phaseName={model:'먼저 배워요',guided:'함께 해요',independent:'혼자 해요',transfer:'다른 상황에 써 봐요',review:'며칠 뒤 다시'};
  const modeName={learn:'수업',review:'간격 복습',practice:'자유 연습'};
  const button=(action,label,val='',cls='',extra='',content=null)=>'<button type="button" class="edu-btn '+cls+'" data-edu-action="'+esc(action)+'" data-val="'+esc(val)+'" '+extra+'>'+(content===null?esc(label):content)+'</button>';
  // Art only changes the view. The original answer values and indices stay intact.
  const artImg=id=>'<img class="edu-art-img" src="'+esc(A&&A.path?A.path(id):'assets/pickle-v22/'+id+'.webp')+'" width="384" height="384" alt="" aria-hidden="true" decoding="async">';
  const artLabel=(id,label,object=false)=>artImg(id)+'<span class="edu-art-fallback">'+esc(label)+'</span>'+(object?'':'<span class="edu-art-label">'+esc(label.replace(/^[^\uac00-\ud7a3A-Za-z0-9]+\s+/u,''))+'</span>');
  const feedbackArt=(lesson,item)=>{const ids=A?A.feedback(lesson,item):[];return ids.length?'<div class="edu-feedback-art edu-art-group"><small class="edu-art-caption">관련 그림</small><div>'+ids.map(artImg).join('')+'</div></div>':'';};
  function prepareArt(el){
    // A failed image request leaves every choice as text/emoji; don't mix a
    // uniquely illustrated correct or incorrect answer even on bad networks.
    for(const group of el.querySelectorAll('.edu-art-group')){
      const imgs=[...group.querySelectorAll('.edu-art-img')];
      const ready=()=>{if(group.isConnected&&imgs.length&&imgs.every(x=>x.complete&&x.naturalWidth>0))group.classList.add('edu-art-ready');};
      imgs.forEach(img=>img.addEventListener('load',ready,{once:true}));ready();
    }
  }
  const alertHtml=msg=>msg?'<p class="edu-alert" role="alert">'+esc(msg)+'</p>':'';
  const canFocus=el=>el&&typeof el.focus==='function';
  function create(h){
    let view=null, freeMode=false, eduSubject='', message='', rendered=null, selectedCounter=-1, audio=null, audioTimer=null, audioToken=0, readyKey='', result=null;
    function context(){const child=h.child(),raw=h.read(child);return {child,raw,st:E.load(raw),day:E.dayKey()};}
    function save(c,n){
      if(!E.canWrite(c.raw)){message='기존 배움길 기록의 버전이나 형식을 확인할 수 없어요. 기록을 보존했어요. 최신 앱 또는 기존 백업을 확인해 주세요.';return false;}
      // The same profile and the exact version read by the action must still be current.
      if(h.child()!==c.child||h.read(c.child)!==c.raw){message='다른 화면에서 기록이 바뀌었어요. 최신 기록을 다시 열었어요.';return false;}
      const raw=JSON.stringify(n);
      if(!E.canWrite(raw)){message='기록을 안전하게 저장할 수 없어요. 기존 기록을 보존했어요.';return false;}
      if(!h.write(c.child,raw)){message='기록을 저장하지 못했어요. 저장 공간을 확인한 뒤 다시 시도해 주세요.';return false;}
      message='';return true;
    }
    function remember(c){rendered={child:c.child,raw:c.raw};}
    function fresh(c){
      if(rendered&&(rendered.child!==c.child||rendered.raw!==c.raw)){
        message='다른 화면에서 기록이 바뀌었어요. 최신 기록을 보여 드릴게요.';return false;
      }
      return true;
    }
    function stopAudio(){
      audioToken++;if(audioTimer!==null){clearInterval(audioTimer);audioTimer=null;}
      if(audio){audio.pause();audio=null;}
    }
    function stopAll(){stopAudio();readyKey='';selectedCounter=-1;h.stopAudio();}
    function clear(){stopAll();view=null;message='';result=null;rendered=null;}
    function show(mode){view=mode;h.sync();render(true);}
    function home(){clear();freeMode=false;h.home();}
    function enterFree(){clear();freeMode=true;if(eduSubject)h.freeSubject(eduSubject);h.home();}
    function reset(){clear();eduSubject='';}
    function free(){return freeMode;}
    function active(){return view!==null;}
    function isLesson(){return view==='lesson';}
    function audioKey(c,q){return c.child+'|'+q.lesson.id+'|'+c.st.session.day+'|'+c.st.session.mode+'|'+q.at+'|'+q.item.id;}
    function audioMeta(spec){
      const data=spec.stage==='E0'?root.CWEN_E0:root.CWEN_AUDIO;
      const x=data&&(spec.kind==='cue'?data.phonemes.find(v=>v.letter===spec.key):spec.kind==='sentence'?data.sentences.find(v=>v.id===spec.key):spec.stage==='E0'?data.letters.find(v=>v.letter===spec.key):data.words[spec.key]);
      return x&&typeof x.start==='number'&&typeof x.end==='number'&&x.end>x.start?{file:data.file,start:x.start,end:x.end}:null;
    }
    function audioState(text){const el=$('edu-audio-state');if(el)el.textContent=text;}
    function playAudio(spec,c,q,credit){
      stopAudio();h.stopAudio();
      const meta=audioMeta(spec),token=audioToken;
      if(!meta){audioState('음원을 찾지 못했어요. 소리 없이 보기로 진행할 수 있어요.');return;}
      const key=audioKey(c,q);
      let a;try{a=new Audio(meta.file);}catch(e){audioState('기기에서 음원을 재생할 수 없어요.');return;}audio=a;a.preload='auto';
      let started=false,failed=false;
      function fail(){if(failed||token!==audioToken)return;failed=true;stopAudio();audioState('소리를 재생하지 못했어요. 다시 듣거나 소리 없이 보세요.');}
      a.addEventListener('error',fail,{once:true});
      // The ready signal is based on playback reaching the end of the expected
      // span, not on the play button or speculative speech-synthesis success.
      a.addEventListener('loadedmetadata',()=>{
        if(token!==audioToken)return;
        try{a.currentTime=meta.start;}
        catch(e){fail();return;}
        const p=a.play();if(p&&typeof p.catch==='function')p.catch(fail);
      },{once:true});
      a.addEventListener('playing',()=>{if(token!==audioToken)return;started=true;audioState('듣고 있어요…');});
      audioState('소리를 준비하고 있어요…');
      const initial=Date.now();
      audioTimer=setInterval(()=>{
        if(token!==audioToken)return;
        if(Date.now()-initial>20000){fail();return;}
        if(started&&a.currentTime>=meta.end-0.025){
          stopAudio();
          const live=context(),activeQ=E.current(live.st);
          if(credit&&view==='lesson'&&live.child===c.child&&activeQ&&audioKey(live,activeQ)===key){
            readyKey=key;render(false);audioState('들었어요. 이제 답을 골라요.');
          }else audioState('다 들었어요.');
        }
      },30);
    }
    function recommendation(c){
      const pending=c.st.session&&D.byId[c.st.session.id];if(pending)return pending;
      const scope=!!eduSubject, sub=eduSubject||h.subject();
      if(scope)return E.recommend(c.st,sub,h.band(),c.day);
      const due=E.due(c.st,c.day).find(l=>E.availability(c.st,l.id,c.day)!=='blocked');if(due)return due;
      const last=E.summary(c.st,c.day).lastSubject;
      const order=['ko','ma','en','play'];
      const next=last?order[(order.indexOf(last)+1)%order.length]:sub;
      return E.recommend(c.st,next,h.band(),c.day)||order.map(x=>E.recommend(c.st,x,h.band(),c.day)).find(Boolean)||null;
    }
    function renderHome(){
      const el=$('edu-home');if(!el)return;
      const ret=$('edu-home-return');if(ret){ret.hidden=!freeMode;ret.onclick=()=>home();}
      el.hidden=freeMode;
      if(freeMode)return;
      const c=context(),rec=recommendation(c),pending=c.st.session,review=E.due(c.st,c.day).length;
      const minutes=E.summary(c.st,c.day).minutes+h.oldMinutes(), cap=h.cap();
      if(!rec){el.innerHTML='<section class="edu-home-card"><h2>오늘은 충분히 배웠어요</h2><p>새 복습 문제는 내일 다시 확인해요. 다른 과목이나 자유 퀴즈도 좋아요.</p>'+button('map','내 배움길','','','id="edu-map-open"')+button('free','마음대로 놀기','','','id="edu-free-open"')+'</section>';el.onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.eduAction==='map')show('map');else if(b&&b.dataset.eduAction==='free')enterFree();};return;}
      const mode=pending?pending.mode:E.availability(c.st,rec.id,c.day);
      const dueNow=E.status(c.st,rec.id,c.day)==='due';
      el.innerHTML='<section class="edu-home-card"><div class="edu-kicker"><span>말랑 · 배움길</span><span>오늘 '+E.summary(c.st,c.day).lessons+'수업 · 복습 '+review+'개</span></div>'+
        '<h2>오늘의 수업</h2><div class="edu-subject-picks" role="group" aria-label="오늘의 수업 과목">'+Object.keys(D.subjects).map(sub=>'<button type="button" class="edu-btn" data-edu-subject="'+esc(sub)+'" aria-pressed="'+(rec.subject===sub)+'">'+esc(sub==='play'?'놀이':D.subjects[sub])+'</button>').join('')+'</div><p class="edu-home-goal">'+esc(rec.goal)+'</p>'+
        '<button type="button" class="edu-primary edu-btn" id="edu-start" data-edu-start="'+esc(rec.id)+'"><span><small>'+esc(D.subjects[rec.subject]+' · '+rec.stage+' '+D.stages[rec.stage])+'</small><strong>'+esc(pending?'이어서 배우기':mode==='review'?'복습: '+rec.title:mode==='practice'?'연습: '+rec.title:dueNow?'다시 배워요: '+rec.title:rec.title)+'</strong></span><span aria-hidden="true">▶</span></button>'+
        (c.st.history&&c.st.history.session&&c.st.skills[c.st.history.session.id]?.revisionPending?'<p class="edu-note">새 활동으로 바뀐 수업은 다시 시작해요. 이전 학습 기록은 보관했어요.</p>':'')+
        '<div class="edu-home-meta"><span>약 '+(dueNow&&c.st.skills[rec.id]&&c.st.skills[rec.id].learned?3:rec.minutes)+'분 · 중간에 쉬어도 돼요</span><span>오늘 약 '+minutes+'/'+cap+'분</span></div>'+
        (minutes>=cap?'<p class="edu-cap">오늘 권장 상한에 도달했어요. 쉬고 내일 다시 만나도 좋아요.</p>':'')+
        '<div class="edu-home-links">'+button('map','내 배움길','', '', 'id="edu-map-open"')+button('free','마음대로 놀기','','','id="edu-free-open"')+'</div>'+alertHtml(message)+'</section>';
      el.onclick=e=>{
        const b=e.target.closest('button');if(!b||!el.contains(b))return;
        if(b.id==='edu-start'){start(rec.id);return;}
        if(b.dataset.eduSubject){eduSubject=b.dataset.eduSubject;renderHome();const next=el.querySelector('[data-edu-subject="'+eduSubject+'"]');if(canFocus(next))next.focus({preventScroll:true});return;}
        if(b.dataset.eduAction==='map')show('map');
        if(b.dataset.eduAction==='free'){enterFree();return;}
      };
    }
    function mapHtml(c){
      const selected=eduSubject||h.subject();
      let out='<div class="edu-page-head">'+button('home','← 홈')+'<span>내 배움길</span></div><h2 tabindex="-1" id="edu-heading">내 배움길</h2><p class="edu-note">과목마다 다른 길을 걸어도 좋아요. 순서는 추천이고 모든 수업이 열려 있어요.</p>';
      if(c.st.session)out+='<section class="edu-small-card"><b>이어 할 수업 · '+esc(D.byId[c.st.session.id].title)+'</b><div class="edu-row">'+button('resume','이어서 배우기')+button('abandon-ask','다른 수업 선택')+'</div></section>';
      out+='<div class="edu-subject-picks edu-map-tabs" role="group" aria-label="배움길 과목 선택">'+Object.keys(D.subjects).map(sub=>'<button type="button" class="edu-btn" data-edu-action="map-subject" data-val="'+sub+'" aria-pressed="'+(selected===sub)+'">'+esc(sub==='play'?'놀이':D.subjects[sub])+'</button>').join('')+'</div>';
      const list=D.skills.filter(l=>l.subject===selected),started=list.filter(l=>c.st.skills[l.id]&&c.st.skills[l.id].learned).length,retained=list.filter(l=>c.st.skills[l.id]&&c.st.skills[l.id].delayed&&!c.st.skills[l.id].needsPractice).length;
      const migrated=list.filter(l=>c.st.skills[l.id]?.revisionPending&&c.st.history?.skills[l.id]?.learned).length;
      out+='<section class="edu-subject"><h3>'+esc(D.subjects[selected])+(selected==='en'?' <small>선택 학습</small>':'')+'</h3><p class="edu-map-summary">스스로 확인 '+started+'/'+list.length+' · 간격 복습 확인 '+retained+'/'+list.length+(migrated?' · 이전 기록 보관 '+migrated+'수업':'')+'</p><progress max="'+list.length+'" value="'+started+'" aria-label="스스로 확인한 수업"></progress>';
      for(const k of Object.keys(D.stages)){
        const lessons=list.filter(l=>l.stage===k);
        if(!lessons.length)continue;
        out+='<h4 class="edu-stage-title">'+k+' · '+esc(D.stages[k])+'</h4>';
        for(const l of lessons){
          const stat=E.status(c.st,l.id,c.day),r=c.st.skills[l.id],blocked=E.availability(c.st,l.id,c.day)==='blocked';
          out+='<button type="button" class="edu-map-lesson" data-edu-start="'+esc(l.id)+'" '+(blocked||(c.st.session&&c.st.session.id!==l.id)?'disabled':'')+'><span class="edu-stage">'+k+'</span><span><small>'+esc(blocked?'오늘 새 복습 문제 소진':r&&r.revisionPending?'이전 기록 보관 · 새 내용 확인':labels[stat])+'</small><strong>'+esc(l.title)+'</strong><small>'+esc(l.goal)+'</small>'+(r&&r.due?'<small>다음 확인 '+esc(r.due)+'</small>':'')+'</span><span aria-hidden="true">›</span></button>';
        }
      }
      out+='</section>';
      return out;
    }
    function clock(hour){
      const n=Number(hour)||12,angle=(n%12)*Math.PI/6;
      let ticks='';for(let i=1;i<=12;i++){const t=i*Math.PI/6;ticks+='<text x="'+(100+76*Math.sin(t)).toFixed(1)+'" y="'+(100-76*Math.cos(t)+6).toFixed(1)+'" text-anchor="middle">'+i+'</text>';}
      return '<svg class="edu-clock" role="img" aria-label="긴바늘이 12를 가리키고 짧은바늘이 '+n+'를 가리키는 시계" viewBox="0 0 200 200"><circle cx="100" cy="100" r="96"/>'+ticks+'<line class="long" x1="100" y1="100" x2="100" y2="32"/><line class="short" x1="100" y1="100" x2="'+(100+47*Math.sin(angle)).toFixed(1)+'" y2="'+(100-47*Math.cos(angle)).toFixed(1)+'"/><circle class="center" cx="100" cy="100" r="5"/></svg>';
    }
    function tenFrameHtml(item,d,model,answered){
      const moved=model?item.answer[0]:Math.max(0,Math.min(10-item.startCount,item.poolCount,Number(d[0])||0));
      const tens=model?String(item.answer[1]):d[1]||'',ones=model?String(item.answer[2]):d[2]||'';
      const locked=model||answered;
      const filled=item.startCount+moved;
      const cells=Array.from({length:10},(_,i)=>{
        const initial=i<item.startCount,extra=!initial&&i<filled;
        return '<span class="edu-ten-cell '+(initial?'initial':extra?'moved':'')+'" aria-label="'+(initial?'처음 구슬':extra?'옮긴 구슬':'빈 자리')+'">'+(initial||extra?'<i aria-hidden="true"></i>':'')+'</span>';
      }).join('');
      const pool=Array.from({length:item.poolCount-moved},(_,i)=>button('ten-move','구슬 옮기기',String(i),'edu-ten-counter',(locked||filled===10?'disabled ':'')+'aria-label="바깥 구슬 '+(i+1)+'을 십칸으로 옮기기"','<i aria-hidden="true"></i>')).join('');
      function digits(kind,values,sel,label){
        return '<div class="edu-ten-digits"><b>'+label+'</b><div role="group" aria-label="'+label+'">'+values.map(x=>button(kind,String(x),String(x),'edu-num'+(sel===String(x)?' selected':''),(locked?'disabled ':'')+'aria-pressed="'+(sel===String(x))+'"')).join('')+'</div></div>';
      }
      return '<div class="edu-ten-activity"><p class="edu-note">'+(model?'빈칸을 채우고 10개 한 묶음과 남은 낱개를 봐요.':'바깥 구슬을 눌러 빈칸을 채워요. 필요하면 되돌릴 수 있어요.')+'</p><div class="edu-ten-grid" role="group" aria-label="십칸">'+cells+'</div><div class="edu-ten-pool" role="group" aria-label="바깥 구슬">'+(pool||'<span class="edu-note">바깥 구슬이 없어요</span>')+'</div>'+
        (!locked?button('ten-return','구슬 하나 되돌리기','','edu-quiet',moved?'':'disabled'):'')+
        digits('ten-digit-t',[0,1,2],tens,'십의 자리')+digits('ten-digit-o',Array.from({length:10},(_,i)=>i),ones,'일의 자리')+
        (!locked?button('check','확인하기','','edu-primary',tens!==''&&ones!==''?'':'disabled'):'')+'</div>';
    }
    function tileSlots(q,d,model,lesson){
      const vals=model?q.answer:d;
      const arts=model&&A&&A.tiles?A.tiles(lesson,q):null;
      if(arts)return '<div class="edu-story-model edu-art-group" role="group" aria-label="이야기 순서">'+q.answer.map((a,i)=>'<div class="edu-story-step"><small>'+esc(q.tileLabels?q.tileLabels[i]:String(i+1))+'</small>'+artLabel(arts[q.options.indexOf(a)],a)+'</div>').join('')+'</div>';
      return '<div class="edu-slots'+(q.answer.some(x=>x.length>3)?' edu-slots-text':'')+(q.hangul?' edu-hangul'+(q.vowelBelow?' vowel-below':''):'')+'" aria-label="채울 자리">'+q.answer.map((a,i)=>'<span class="edu-slot"><small>'+esc(q.tileLabels?q.tileLabels[i]:String(i+1))+'</small><b>'+esc(vals[i]||'□')+'</b></span>').join('')+'</div>';
    }
    function objectsHtml(q,d,model){
      const art=A&&A.counter(q);
      if(q.kind==='count'){
        return '<div class="edu-objects'+(art?' edu-art-group':'')+'" role="group" aria-label="'+esc(q.objectLabel)+' 하나씩 세기">'+q.objects.map((x,i)=>button('mark',x,String(i),'edu-object'+(model||d.includes(String(i))?' marked':''),'aria-label="'+esc(q.objectLabel+' '+(i+1))+'" aria-pressed="'+(model||d.includes(String(i)))+'"'+(model?' disabled':''),art?artLabel(art,x,true):null)).join('')+'</div>';
      }
      if(q.kind==='split'){
        const pos=model?Array.from({length:q.total},(_,i)=>i<q.left?'left':'right'):Array.from({length:q.total},(_,i)=>['left','right'].includes(d[i])?d[i]:'pool');
        function tray(name,label){
          const indices=pos.map((p,i)=>p===name?i:-1).filter(i=>i>=0);
          return '<div class="edu-tray"><div class="edu-tray-name"><b>'+label+'</b><small>'+indices.length+'개</small></div><div class="edu-tray-items">'+indices.map(i=>button('counter',q.emoji,String(i),'edu-object'+(selectedCounter===i?' selected':''),'data-tray="'+name+'" aria-label="'+esc(q.objectLabel+' '+(i+1)+', '+label)+'" aria-pressed="'+(selectedCounter===i)+'"'+(model?' disabled':''),art?artLabel(art,q.emoji,true):null)).join('')+'</div></div>';
        }
        return '<div class="edu-split'+(art?' edu-art-group':'')+'">'+(!model?'<p class="edu-note edu-split-instruction">블록을 고르고 놓을 통을 눌러요. 이미 놓은 블록도 다시 옮길 수 있어요.</p><div class="edu-tray-controls">'+button('tray','왼쪽에 놓기','left','edu-move',selectedCounter<0?'disabled':'')+button('tray','바구니로','pool','edu-move',selectedCounter<0?'disabled':'')+button('tray','오른쪽에 놓기','right','edu-move',selectedCounter<0?'disabled':'')+'</div>':'')+tray('pool','바구니')+'<div class="edu-trays">'+tray('left','왼쪽')+tray('right','오른쪽')+'</div></div>';
      }
      return '';
    }
    function itemHtml(c,q,model){
      const item=q.item,d=c.st.session.draft;
      let out='';
      if(item.passage&&!item.dataRows)out+='<div class="edu-passage">'+esc(item.passage)+'</div>'+(!model&&item.reading?button('read-assisted','🔊 글 읽어 주기 (도움)','','edu-quiet'):'');
      if(item.tens!==undefined){
        out+='<div class="edu-place" role="img" aria-label="10개 묶음 '+item.tens+'개와 낱개 '+item.ones+'개"><b>10개씩 모은 묶음</b><div class="edu-tens">'+Array.from({length:item.tens},()=>'<span class="edu-ten">'+Array.from({length:10},()=>'<i></i>').join('')+'</span>').join('')+'</div><b>낱개</b><div class="edu-ones">'+(item.ones?Array.from({length:item.ones},()=>'<i></i>').join(''):'<span>없어요</span>')+'</div></div>';
      }
      if(item.visualGroups)out+='<div class="edu-group-visual" role="img" aria-label="'+esc(item.visualGroups.length+'묶음, 각 '+item.visualGroups[0]+'개')+'">'+item.visualGroups.map(n=>'<div class="edu-dot-group">'+Array.from({length:n},()=>'<span aria-hidden="true">●</span>').join('')+'</div>').join('')+'</div>';
      if(item.dataRows)out+='<table class="edu-observation"><caption>관찰한 자료</caption><thead><tr><th scope="col">항목</th><th scope="col">수량</th></tr></thead><tbody>'+item.dataRows.map(r=>'<tr><th scope="row">'+esc(r.label)+'</th><td>'+esc(r.value+r.unit)+'</td></tr>').join('')+'</tbody></table>';
      if(item.display&&!item.visualGroups){const art=A&&A.display(q.lesson.id,item);out+='<div class="edu-display'+(art?' edu-art-group edu-display-art':'')+'">'+(art?artLabel(art,item.display):esc(item.display))+'</div>';}
      if(item.sequence)out+='<div class="edu-sequence">'+item.sequence.map(x=>'<span>'+esc(x)+'</span>').join('')+'<span>?</span><span>?</span></div>';
      if(item.hour)out+=clock(item.hour);
      if(item.kind==='clock')out+=clock(model?item.answer:(d[0]||'12'));
      if(item.kind==='split'&&model)out+='<div class="edu-ten-frame" role="img" aria-label="십틀: '+item.total+'개 중 왼쪽 '+item.left+'개와 오른쪽 '+(item.total-item.left)+'개">'+Array.from({length:10},(_,i)=>'<span class="'+(i<item.left?'part-a':i<item.total?'part-b':'')+'">'+(i<item.total?'●':'')+'</span>').join('')+'</div>';
      if(item.kind==='count'||item.kind==='split')out+=objectsHtml(item,d,model);
      if(item.spoken)out+=button('speak-word','🔊 글자 소리 듣기','','edu-quiet');
      if(item.kind==='tiles')out+=tileSlots(item,d,model,q.lesson.id);
      if(item.kind==='tenframe')out+=tenFrameHtml(item,d,model,!!q.response);
      if(item.audio)out+='<div class="edu-audio">'+button('listen','🔊 영어 소리 듣기')+'<div id="edu-audio-state" aria-live="polite">'+(readyKey===audioKey(c,q)?'들었어요. 이제 답을 골라요.':'')+'</div></div>';
      if(model){
        if(item.kind==='choice'){const arts=A&&A.choices(q.lesson.id,item),art=arts&&arts[item.options.indexOf(item.answer)];out+='<div class="edu-display edu-model-answer'+(art?' edu-art-group edu-display-art':'')+'">'+(art?artLabel(art,item.answer):esc(item.answer))+'</div>';}
        if(item.kind==='count')out+='<div class="edu-display edu-model-answer">'+esc(item.answer)+'개</div>';
        out+='<p class="edu-explain">'+esc(item.feedback)+'</p>'+feedbackArt(q.lesson.id,item);
        return out;
      }
      const answered=!!q.response;
      const allowAnswer=!item.audio||readyKey===audioKey(c,q)||q.help;
      if(answered)return out;
      const disabled=allowAnswer?'':'disabled';
      if(item.audio&&!allowAnswer)out+='<div class="edu-audio-actions">'+button('audio-defer','음원 문제로 건너뛰기','','edu-quiet')+button('audio-help','소리 없이 보기 (연습만)','','edu-quiet')+'</div>';
      if(item.kind==='choice'){
        const arts=A&&A.choices(q.lesson.id,item);
        out+='<div class="edu-options '+(item.options.some(s=>s.length>12)?'edu-options-long':'')+(arts?' edu-art-group edu-options-art':'')+'">'+item.options.map((x,i)=>button('choose',x,String(i),'edu-choice',disabled,arts?artLabel(arts[i],x):null)).join('')+'</div>';
      }else if(item.kind==='tiles'){
        const arts=A&&A.tiles?A.tiles(q.lesson.id,item):null;
        out+='<div class="edu-options edu-tile-options'+(item.options.some(x=>x.length>3)?' edu-text-tiles':'')+(arts?' edu-art-group edu-story-art':'')+'">'+item.options.map((x,i)=>button('tile',x,String(i),'edu-tile',disabled+(d.length>=item.answer.length?' disabled':''),arts?artLabel(arts[i],x):null)).join('')+'</div>'+
          '<div class="edu-row">'+button('undo','하나 지우기','','edu-quiet',d.length?'':'disabled')+button('check','확인하기','','edu-primary',d.length===item.answer.length&&allowAnswer?'':'disabled')+'</div>';
      }else if(item.kind==='count'){
        out+='<p class="edu-note">하나씩 눌러 표시하고 마지막에 개수를 골라요.</p><div class="edu-number-grid">'+Array.from({length:10},(_,i)=>button('count-num',String(i+1),String(i+1),'edu-num'+(d.includes('n'+(i+1))?' selected':''),'aria-pressed="'+d.includes('n'+(i+1))+'"')).join('')+'</div>'+
          button('check','확인하기','','edu-primary',d.filter(x=>!x.startsWith('n')).length===item.objects.length&&d.some(x=>x.startsWith('n'))?'':'disabled');
      }else if(item.kind==='split'){
        out+=button('check','두 묶음 확인하기','','edu-primary',d.length===item.total&&d.every(x=>x==='left'||x==='right')?'':'disabled');
      }else if(item.kind==='clock'){
        out+='<div class="edu-number-grid">'+Array.from({length:12},(_,i)=>button('hour',String(i+1),String(i+1),'edu-num'+(d[0]===String(i+1)?' selected':''),'aria-pressed="'+(d[0]===String(i+1))+'"')).join('')+'</div>'+button('check','확인하기','','edu-primary',d.length?'':'disabled');
      }
      return out;
    }
    function lessonHtml(c){
      const q=E.current(c.st);if(!q)return '<h2>수업이 끝났어요.</h2>'+button('home','홈으로');
      const s=c.st.session,l=q.lesson,model=q.phase==='model',item=q.item;
      let out='<div class="edu-page-head">'+button('pause','← 쉬었다 하기')+'<span>'+esc(D.subjects[l.subject])+' · '+esc(modeName[s.mode])+'</span></div>'+
        '<div class="edu-progress"><span>'+esc(phaseName[q.phase])+'</span><b>'+(q.at+1)+' / '+q.length+'</b></div><progress max="'+q.length+'" value="'+(q.at+1)+'" aria-label="수업 진행"></progress>'+
        '<h2 id="edu-heading" tabindex="-1">'+esc(l.title)+'</h2><p class="edu-goal">'+esc(l.goal)+'</p>'+
        '<section class="edu-task"><h3>'+esc(model?'먼저 어떻게 하는지 보세요':item.prompt)+'</h3>';
      if(model)out+='<p class="edu-explain">'+esc(l.example)+'</p>';
      out+=button('read-prompt','🔊 안내 읽어 주기','','edu-quiet');
      out+=itemHtml(c,q,model);
      // Teach the words/sound mappings before assessing them. The assessment
      // itself still presents only audio and alternatives, not this reference.
      if(model&&l.subject==='en'){
        if(l.id==='en-cvc')out+='<section class="edu-small-card"><b>cat의 첫소리·가운데 소리·끝소리</b><p>참고 낱말에서 소리를 찾아요. 고립된 음소 녹음이 아니라 낱말 녹음이에요.</p><div class="edu-cue-row">'+button('cue','c /k/ · cat','c')+button('cue','a /æ/ · apple','a')+button('cue','t /t/ · top','t')+'</div></section>';
        const refs=l.variants.filter(x=>x.audio);
        out+='<details class="edu-primer" open><summary>먼저 소리와 낱말 익히기</summary><p>누르면 소리를 들을 수 있어요. 글자와 뜻을 함께 살펴봐요.</p><div class="edu-primer-grid">'+refs.map((v,i)=>button('primer',v.answerText+' · '+(v.kind==='tiles'?v.display:v.answer),String(i),'edu-quiet')).join('')+'</div></details>';
      }
      if(model)out+=button('next','함께 해 보기','','edu-primary');
      else if(q.response){
        const r=q.response;
        const deferred=r.missing&&r.exposed===false;
        const answer=Array.isArray(item.answer)?(item.kind==='split'?'왼쪽 '+item.answer[0]+'개 · 오른쪽 '+item.answer[1]+'개':item.kind==='tenframe'?item.answer[0]+'개 옮기기 · 십의 자리 '+item.answer[1]+' · 일의 자리 '+item.answer[2]:item.answer.join(' → ')):item.answer;
        out+='<div class="edu-feedback" role="status"><strong>'+esc(deferred?'음원 문제로 건너뛰었어요. 다시 들을 때 확인해요.':r.missing?'소리 없이 연습했어요. 독립 확인에는 포함하지 않아요.':r.ok?(r.independent?'스스로 해결했어요!':'잘 해냈어요. 도움을 받은 연습이에요.'):'괜찮아요. 방법을 살펴봐요.')+'</strong>'+(!deferred?(!r.ok&&!r.missing?'<p class="edu-correct-answer">정답: '+esc(answer)+'</p>':'')+'<p>'+esc(item.feedback)+'</p>'+feedbackArt(l.id,item):'')+'</div>'+button('next',q.at===q.length-1?'수업 마치기':'다음 활동','','edu-primary');
      }else{
        if(q.assist&&!q.help)out+='<div class="edu-note edu-strategy" role="status"><b>함께 생각해 봐요</b><p>'+esc(l.example)+'</p><p>도움을 받은 활동은 연습으로 기록해요.</p></div>';
        if(q.help)out+='<div class="edu-feedback" role="status"><b>함께 살펴봐요</b><p>'+esc(item.feedback)+'</p><p>이 활동은 연습으로 기록해요.</p></div>';
        else out+=(!q.assist?button('strategy','방법 힌트','','edu-quiet'):'')+button('hint','풀이 보기 (연습만)','','edu-quiet');
      }
      out+='</section>'+alertHtml(message);
      return out;
    }
    function resultHtml(c){
      const l=result&&D.byId[result.id],r=l&&c.st.skills[l.id];
      if(!l||!r)return '<h2>오늘 수업을 마쳤어요.</h2>'+button('home','홈으로');
      const last=r.last,stat=E.status(c.st,l.id,c.day),rec=E.recommend(c.st,l.subject,h.band(),c.day),retry=last&&last.missing&&E.availability(c.st,l.id,c.day)!=='blocked';
      return '<div class="edu-page-head">'+button('home','← 홈')+'<span>수업 마침</span></div><section class="edu-result"><span class="edu-result-icon" aria-hidden="true">🌱</span><h2 tabindex="-1" id="edu-heading">'+esc(l.title)+' 수업을 마쳤어요</h2><p>배움의 한 걸음을 걸었어요. 쉬어도 좋아요.</p>'+
        '<div class="edu-evidence"><b>'+esc(labels[stat])+'</b><p>혼자 맞힌 활동 '+(last?last.correct:0)+'개 · 혼자 응답한 활동 '+(last?last.total:0)+'개</p>'+
        (last&&last.helped?'<p>도움을 받은 활동 '+last.helped+'개</p>':'')+(last&&last.missing?'<p>소리 없이 연습 '+last.missing+'개 (확인 제외)</p>':'')+
        '<p>다음 확인: '+esc(r.due)+' · 시간차를 두고 다른 문제로 확인해요.</p></div><p class="edu-activity"><b>화면 밖에서 해 보기</b><br>'+esc(l.activity)+'</p>'+
        (retry?button('start-again','음원이 돌아오면 다시 확인하기',l.id,'edu-primary'):'')+
        (rec&&rec.id!==l.id?'<div class="edu-next-goal"><small>다음 추천 목표</small>'+button('start-again',rec.title,rec.id)+'</div>':'')+
        (l.practice&&h.practice?'<div class="edu-related"><small>추가 자유 연습 · 교육과정 숙달과 별도</small>'+button('related',l.practice.label,l.id)+'</div>':'')+
        '<div class="edu-row">'+button('home','오늘은 여기까지','','edu-primary')+button('map','배움길 보기')+'</div></section>';
    }
    function render(focus){
      const el=$('edu-screen');if(!el)return;
      if(!view){el.hidden=true;return;}
      const c=context();
      if(view==='lesson'&&!c.st.session){view='map';h.sync();}
      remember(c);
      el.hidden=false;el.innerHTML=(view==='map'?mapHtml(c):view==='lesson'?lessonHtml(c):resultHtml(c))+ (view==='map'?alertHtml(message):'');prepareArt(el);
      el.onclick=event=>{const b=event.target.closest('button');if(!b||!el.contains(b)||b.disabled)return;action(b);};
      if(focus){h.scroll();const hd=$('edu-heading');if(canFocus(hd))hd.focus({preventScroll:true});}
    }
    function start(id){
      freeMode=false;
      const c=context(), pending=c.st.session;
      if(pending){if(pending.id!==id){show('map');return;}stopAll();show('lesson');return;}
      const n=E.start(c.st,id,c.day);
      if(!n.session){message='오늘 새 복습 문제를 다 만났어요. 다른 수업을 먼저 하고 내일 다시 확인해요.';renderHome();render(false);return;}
      if(save(c,n)){stopAll();show('lesson');}else{renderHome();render(false);}
    }
    function action(b){
      const a=b.dataset.eduAction,val=b.dataset.val;
      if(a==='home'||a==='pause'){home();return;}
      if(a==='map'){stopAll();show('map');return;}
      const c=context();
      if(!fresh(c)){stopAll();render(false);return;}
      if(a==='map-subject'){eduSubject=val;render(false);const tab=$('edu-screen').querySelector('[data-edu-action="map-subject"][data-val="'+val+'"]');if(canFocus(tab))tab.focus({preventScroll:true});return;}
      if(a==='start-again'){start(val);return;}
      if(a==='related'){const l=D.byId[val];if(l&&l.practice&&h.practice){clear();freeMode=true;h.freeSubject(l.practice.sub);h.home();h.practice(l.practice);}return;}
      if(b.dataset.eduStart){start(b.dataset.eduStart);return;}
      if(a==='resume'&&c.st.session){start(c.st.session.id);return;}
      if(a==='abandon-ask'){
        message='이 수업의 아직 확인하지 않은 활동은 저장하지 않아요. 완료 기록은 유지돼요.';
        render(false);const el=$('edu-screen');el.insertAdjacentHTML('beforeend','<div class="edu-row">'+button('abandon','진행 중인 수업 종료')+button('resume','계속 배우기')+'</div>');return;
      }
      if(a==='abandon'){if(save(c,E.abandon(c.st,c.day))){stopAll();show('map');}else render(false);return;}
      const q=E.current(c.st);if(!q)return;
      const item=q.item,s=c.st.session,d=s.draft.slice();
      if(a==='listen'){playAudio(item.audio,c,q,true);return;}
      if(a==='cue'){playAudio({stage:'E1',kind:'cue',key:val},c,q,false);return;}
      if(a==='speak-word'){stopAudio();h.readAloud(item.spoken);return;}
      if(a==='primer'){const v=q.lesson.variants.filter(x=>x.audio)[Number(val)];if(v)playAudio(v.audio,c,q,false);return;}
      if(a==='read-assisted'&&item.reading){
        if(save(c,E.support(c.st))){render(false);h.readAloud(item.passage);}else render(false);
        return;
      }
      if(a==='read-prompt'){
        stopAudio();
        let text=q.phase==='model'?q.lesson.example:item.prompt;
        if(!q.response&&item.kind==='choice'&&(!item.audio||q.lesson.id==='en-listen'||q.lesson.id==='en-sentence'))text+=' '+item.options.map((v,i)=>(i+1)+'번, '+v).join('. ');
        if(item.reading&&!q.response&&q.phase!=='model'){
          if(save(c,E.support(c.st)))render(false);else {render(false);return;}
        }
        h.readAloud(text);
        return;
      }
      if(a==='counter'){selectedCounter=Number(val);render(false);const tray=$('edu-screen').querySelector('[data-edu-action="tray"]:not([disabled])');if(canFocus(tray))tray.focus({preventScroll:true});return;}
      let n=c.st,response=null,submitted=false,advance=false;
      if(a==='hint'||a==='audio-help'){n=E.hint(c.st);}
      else if(a==='strategy'){n=E.support(c.st);}
      else if(a==='audio-defer'){n=E.deferAudio(c.st);stopAll();}
      else if(item.kind==='tenframe'&&['ten-move','ten-return','ten-digit-t','ten-digit-o'].includes(a)&&!q.response){
        const moved=Math.max(0,Math.min(10-item.startCount,item.poolCount,Number(d[0])||0)), next=[String(moved),d[1]||'',d[2]||''];
        if(a==='ten-move'&&moved<Math.min(10-item.startCount,item.poolCount))next[0]=String(moved+1);
        else if(a==='ten-return'&&moved>0)next[0]=String(moved-1);
        else if(a==='ten-digit-t'&&/^[012]$/.test(val))next[1]=val;
        else if(a==='ten-digit-o'&&/^[0-9]$/.test(val))next[2]=val;
        n=E.draft(c.st,next);
      }
      else if(a==='tile'&&d.length<item.answer.length){d.push(item.options[Number(val)]);n=E.draft(c.st,d);}
      else if(a==='undo'){d.pop();n=E.draft(c.st,d);}
      else if(a==='mark'){const at=d.indexOf(val);if(at<0)d.push(val);else d.splice(at,1);n=E.draft(c.st,d);}
      else if(a==='count-num'){n=E.draft(c.st,d.filter(x=>!x.startsWith('n')).concat('n'+val));}
      else if(a==='tray'&&selectedCounter>=0&&selectedCounter<item.total){
        const pos=Array.from({length:item.total},(_,i)=>d[i]||'pool');pos[selectedCounter]=val;selectedCounter=-1;n=E.draft(c.st,pos);
      }else if(a==='hour'){n=E.draft(c.st,[val]);}
      else if(a==='choose'){response=item.options[Number(val)];submitted=true;}
      else if(a==='check'){
        if(item.kind==='tiles')response=d;
        if(item.kind==='count')response=(d.find(x=>x.startsWith('n'))||'n').slice(1);
        if(item.kind==='split')response=[d.filter(x=>x==='left').length,d.filter(x=>x==='right').length];
        if(item.kind==='clock')response=d[0];
        if(item.kind==='tenframe')response=[Number(d[0]||0),d[1]!==''&&d[1]!==undefined?Number(d[1]):-1,d[2]!==''&&d[2]!==undefined?Number(d[2]):-1];
        submitted=true;
      }else if(a==='next'){n=E.next(c.st,c.day);advance=true;}
      if(submitted)n=E.answer(c.st,response,{audioReady:readyKey===audioKey(c,q)});
      if(n===c.st)return;
      if(!save(c,n)){render(false);return;}
      if(advance||submitted)stopAll();
      if(advance&&!n.session){result={id:q.lesson.id};show('result');return;}
      render(advance);
      if(!advance){
        const btn=$('edu-screen').querySelector(submitted?'[data-edu-action="next"]':'[data-edu-action="'+a+'"][data-val="'+val+'"]:not([disabled])');
        if(canFocus(btn))btn.focus({preventScroll:true});
        else if(canFocus($('edu-heading')))$('edu-heading').focus({preventScroll:true});
      }
    }
    function parentHtml(){
      const c=context(),st=c.st,day=c.day;
      let out='<section class="edu-parent edu-small-card" id="edu-parent"><h3>배움길 · 교육과정 기록</h3><p>퀴즈 점수와 별도로, 도움 없이 새 변형 5개 중 4개 이상(새 상황 포함)을 확인하고 다음 날 이후 다른 변형 3개 중 2개 이상(새 상황 포함)을 확인해요. 학년·지능을 진단하거나 학교 과정을 대체하지 않아요.</p>';
      const daily=E.summary(st,day),overdue=E.due(st,day);out+='<p>오늘 수업 '+daily.lessons+'개 · 예상 '+daily.minutes+'분 (퀴즈 시간 별도) · 복습 대기 '+overdue.length+'개</p>';
      for(const sub of Object.keys(D.subjects)){
        const rec=E.recommend(st,sub,h.band(),day);
        out+='<div class="edu-parent-sub"><h4>'+esc(D.subjects[sub])+'</h4><label>추천 시작점 <select data-edu-entry="'+sub+'" aria-label="'+esc(D.subjects[sub])+' 추천 시작점"><option value="">나이 기준</option>'+Object.keys(D.stages).map(k=>'<option value="'+k+'" '+(st.entry[sub]===k?'selected':'')+'>'+k+' '+esc(D.stages[k])+'</option>').join('')+'</select></label>'+
          '<p>다음 추천: '+esc(rec?rec.title:'없음')+'</p>';
        for(const l of D.skills.filter(x=>x.subject===sub)){
          const r=st.skills[l.id],stat=E.status(st,l.id,day);
          out+='<details><summary><b>'+esc(l.title)+'</b> <span>'+esc(labels[stat])+'</span></summary><p>'+esc(l.goal)+'</p>';
          const past=st.history&&st.history.skills[l.id];
          if(past)out+='<p>이전 교육 버전 기록 보관: '+esc(past.learned||past.seenDay)+(past.delayed?' · 간격 복습 '+esc(past.delayed):'')+'</p>'+(past.last?'<p>이전 최근 결과: 독립 '+past.last.correct+'/'+past.last.total+' · 도움 '+past.last.helped+' · 날짜 '+esc(past.last.day)+'</p>':'');
          if(r&&r.revisionPending)out+='<p>내용이 개선된 목표만 다시 확인해요. 이전 기록을 지우지 않았어요.</p>';
          if(r&&r.last)out+='<p>최근 '+esc(modeName[r.last.mode])+'('+esc(r.last.day)+'): 독립 '+r.last.correct+'/'+r.last.total+' · 도움 '+r.last.helped+' · 음원 확인 제외 '+r.last.missing+'</p>';
          if(r&&r.learned)out+='<p>새 변형 확인 '+esc(r.learned)+(r.delayed?' · 간격 복습 확인 '+esc(r.delayed):'')+'</p>';
          if(r&&r.needsPractice)out+='<p>예전 독립 확인은 보존했어요. 최근 복습을 다시 연습하고 확인할 목표예요.</p>';
          if(r&&r.due)out+='<p>다음 확인 '+esc(r.due)+'</p>';
          out+='<p>함께 해 보기: '+esc(l.activity)+'</p></details>';
        }
        out+='</div>';
      }
      return out+alertHtml(message)+'</section>';
    }
    function bindParent(){
      const el=$('edu-parent');if(!el)return;
      el.onchange=e=>{
        const sub=e.target.dataset.eduEntry;if(!sub)return;
        const c=context();let n;
        if(e.target.value)n=E.setEntry(c.st,sub,e.target.value);
        else{n=JSON.parse(JSON.stringify(c.st));delete n.entry[sub];}
        save(c,n);h.parent();
      };
    }
    function reviewHtml(){
      const c=context(),due=E.due(c.st,c.day);
      if(!due.length)return '';
      return '<section class="edu-small-card" id="edu-review"><h3>배움길 · 다시 확인할 목표</h3><p>다른 문제로 기억을 확인해요. 예전 퀴즈 복습과 별도예요.</p>'+due.map(l=>'<button type="button" class="edu-map-lesson" data-edu-review="'+esc(l.id)+'" '+(E.availability(c.st,l.id,c.day)==='blocked'?'disabled':'')+'><span class="edu-stage">'+l.stage+'</span><span><strong>'+esc(l.title)+'</strong><small>'+esc(D.subjects[l.subject])+(E.availability(c.st,l.id,c.day)==='blocked'?' · 내일 새 문제':'')+'</small></span><span>›</span></button>').join('')+'</section>';
    }
    function bindReview(){
      const el=$('edu-review');if(!el)return;el.onclick=e=>{
        const b=e.target.closest('[data-edu-review]');if(!b)return;
        const id=b.dataset.eduReview;h.today();start(id);
      };
    }
    return {active,isLesson,free,reset,clear,enterFree,renderHome,render,parentHtml,bindParent,reviewHtml,bindReview,close:home,estimate:()=>E.summary(context().st,E.dayKey()).minutes,dueCount:()=>E.due(context().st,E.dayKey()).length};
  }
  root.CWQCurriculumUI={create};
})(window);
