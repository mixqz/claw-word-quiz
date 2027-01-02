/* Pure, child-scoped course engine. No localStorage, DOM, network, or clock side effects. */
(function(root,factory){
  if(typeof module==='object' && module.exports) module.exports=factory(require('./curriculum-data.js'));
  else root.CWQCurriculum=factory(root.CWQCurriculumData);
})(typeof window!=='undefined'?window:globalThis,function(D){
  'use strict';
  const KEY='cwq_curriculum_v1', VERSION=2, INTERVALS=[1,3,7,14,30], MAX_BYTES=60000;
  const has=(o,k)=>o!=null&&typeof k==='string'&&Object.prototype.hasOwnProperty.call(o,k);
  const clone=x=>JSON.parse(JSON.stringify(x));
  const byId=id=>typeof id==='string'&&has(D.byId,id)?D.byId[id]:null;
  const isDay=d=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&Number.isFinite(Date.parse(d+'T00:00:00Z'))&&new Date(d+'T00:00:00Z').toISOString().slice(0,10)===d;
  const dayAdd=(d,n)=>new Date(Date.parse(d+'T00:00:00Z')+86400000*n).toISOString().slice(0,10);
  const dayKey=(now=new Date())=>[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-');
  function empty(){return {v:VERSION,skills:{},entry:{},session:null,daily:{day:'',minutes:0,lessons:0,lastSubject:''},history:{skills:{},session:null}};}
  function correct(q,response){
    if(!q)return false;
    if(Array.isArray(q.answer)) return Array.isArray(response)&&q.answer.length===response.length&&q.answer.every((v,i)=>v===response[i]);
    return typeof response==='string'&&q.answer===response;
  }
  function validIndex(n,l){return Number.isInteger(n)&&n>=0&&n<l.variants.length;}
  function validate(){
    const errs=[], ids=new Set();
    for(const l of D.skills){
      if(ids.has(l.id)||!has(D.subjects,l.subject)||!has(D.stages,l.stage)||!l.title||!l.goal||!l.example||!l.activity||!Number.isInteger(l.rev)||l.variants.length<10) errs.push(l.id+': lesson');
      ids.add(l.id);
      const keys=new Set();
      for(const q of l.variants){
        if(keys.has(q.id)||!q.prompt||!q.feedback||!['choice','tiles','count','split','clock','tenframe'].includes(q.kind))errs.push(l.id+': variant '+q.id);
        keys.add(q.id);
        if(q.kind==='choice'&&(!q.options.includes(q.answer)||new Set(q.options).size!==q.options.length||q.options.length<3))errs.push(q.id+': choice');
        if(q.kind==='tiles'&&(!Array.isArray(q.answer)||!q.answer.every(a=>q.options.includes(a))))errs.push(q.id+': tiles');
        if(q.kind==='count'&&String(q.objects.length)!==q.answer)errs.push(q.id+': count');
        if(q.kind==='split'&&(q.left!==q.answer[0]||q.answer[0]+q.answer[1]!==q.total))errs.push(q.id+': split');
        if(q.kind==='clock'&&(!/^([1-9]|1[0-2])$/.test(q.answer)))errs.push(q.id+': clock');
        if(q.kind==='tenframe'&&(!Number.isInteger(q.startCount)||!Number.isInteger(q.poolCount)||q.startCount<1||q.startCount>9||q.poolCount<10-q.startCount||q.poolCount>9||
          !correct(q,[10-q.startCount,1,q.startCount+q.poolCount-10])))errs.push(q.id+': tenframe');
        if(q.audio&&(!['E0','E1'].includes(q.audio.stage)||!q.audio.key))errs.push(q.id+': audio');
      }
      if(!l.variants.slice(2,7).some(x=>x.transfer)||!l.variants.slice(7).some(x=>x.transfer))errs.push(l.id+': transfer');
      for(const p of l.prereq) if(!byId(p)||byId(p).subject!==l.subject) errs.push(l.id+': prerequisite '+p);
      function visit(id,trail){if(trail.includes(id)){errs.push(l.id+': cycle');return;} const s=byId(id);if(s) s.prereq.forEach(p=>visit(p,trail.concat(id)));}
      visit(l.id,[]);
    }
    return errs;
  }
  function validIds(arr,l,limit=l.variants.length){return Array.isArray(arr)?[...new Set(arr.filter(id=>l.variants.some(q=>q.id===id)))].slice(0,limit):[];}
  function count(n,max){return Number.isInteger(n)&&n>=0?Math.min(n,max):0;}
  function cleanLast(raw,l){
    if(!raw||!isDay(raw.day)||!['learn','review','practice'].includes(raw.mode))return null;
    const ids=validIds(raw.ids,l,5);
    const total=count(raw.total,ids.length), correctN=count(raw.correct,total);
    return {day:raw.day,mode:raw.mode,ids,total,correct:correctN,helped:count(raw.helped,ids.length),missing:count(raw.missing,ids.length),transfer:!!raw.transfer,passed:!!raw.passed};
  }
  function legacyLesson(l){return l&&l.previousIds?{...l,rev:1,variants:l.previousIds.map(id=>({id}))}:null;}
  function cleanSkill(raw,l){
    if(!raw||raw.rev!==l.rev||!isDay(raw.due)||!isDay(raw.seenDay))return null;
    const learned=isDay(raw.learned)?raw.learned:'';
    const delayed=learned&&isDay(raw.delayed)&&raw.delayed>learned?raw.delayed:'';
    const initial=validIds(raw.initial,l,5);
    const established=learned&&initial.length===5;
    return {rev:l.rev,learned:established?learned:'',delayed:established?delayed:'',due:raw.due,interval:count(raw.interval,INTERVALS.length-1),
      initial:established?initial:[],needsPractice:!!(established&&raw.needsPractice),seenDay:raw.seenDay,seen:validIds(raw.seen,l),last:cleanLast(raw.last,l),reviewSets:cleanReviewSets(raw,l),
      ...(l.previousIds&&raw.revisionPending&&!established?{revisionPending:true}:{})};
  }
  function cleanReviewSets(raw,l){
    const sets=Array.isArray(raw.reviewSets)?raw.reviewSets.slice(-3).map(ids=>validIds(ids,l,3)).filter(ids=>ids.length):[];
    if(!Array.isArray(raw.reviewSets)&&raw.last&&raw.last.mode==='review'){const last=validIds(raw.last.ids,l,3);if(last.length)sets.push(last);}
    return sets;
  }
  function cleanSession(raw,lesson=null){
    const l=raw&&(lesson||byId(raw.id));
    if(!l||raw.rev!==l.rev||!['learn','review','practice'].includes(raw.mode)||!isDay(raw.day)||!Array.isArray(raw.indices))return null;
    const len=raw.mode==='review'?3:7;
    if(raw.indices.length!==len||new Set(raw.indices).size!==len||!raw.indices.every(n=>validIndex(n,l))||!Number.isInteger(raw.at)||raw.at<0||raw.at>=len)return null;
    if(raw.mode==='review' ? raw.indices.some(n=>n<2) : (raw.indices[0]!==0||raw.indices[1]!==1||raw.indices.slice(2).some(n=>n<2)))return null;
    if(!Array.isArray(raw.results)||raw.results.length>5)return null;
    const expected=raw.mode==='review'?raw.indices.slice(0,raw.at):raw.indices.slice(2,raw.at);
    if(raw.results.length!==expected.length)return null;
    const cleanResult=(r,n)=>{
      if(!r||r.id!==l.variants[n].id||typeof r.ok!=='boolean'||typeof r.independent!=='boolean'||typeof r.missing!=='boolean')return null;
      return {id:r.id,ok:r.ok,independent:r.independent&&!r.missing,missing:r.missing,exposed:r.missing?r.exposed!==false:true};
    };
    const results=raw.results.map((r,i)=>cleanResult(r,expected[i]));
    if(results.some(x=>!x))return null;
    const response=raw.response?cleanResult(raw.response,raw.indices[raw.at]):null;
    if(raw.response&&!response)return null;
    const draft=Array.isArray(raw.draft)?raw.draft.slice(0,12).filter(x=>typeof x==='string'&&x.length<30):[];
    const session={id:l.id,rev:l.rev,mode:raw.mode,day:raw.day,indices:raw.indices.slice(),at:raw.at,results,help:!!raw.help,assist:!!raw.assist,response,draft};
    if(Number.isInteger(raw.seed)&&raw.seed>=0&&raw.seed<=0xffffffff)session.seed=raw.seed;
    return session;
  }
  function canWrite(raw){
    if(raw===null||raw===undefined)return true;
    if(typeof raw!=='string'||raw.length>MAX_BYTES)return false;
    try{
      const x=JSON.parse(raw);
      if(!x||![1,VERSION].includes(x.v)||!x.skills||typeof x.skills!=='object'||Array.isArray(x.skills))return false;
      for(const [id,r] of Object.entries(x.skills)){
        const l=byId(id);
        const compatible=l&&r&&(r.rev===l.rev?l:x.v===1&&r.rev===1?legacyLesson(l):null);
        if(!compatible||!cleanSkill(r,compatible))return false;
      }
      if(x.session){const l=byId(x.session.id),compatible=l&&(x.session.rev===l.rev?l:x.v===1&&x.session.rev===1?legacyLesson(l):null);if(!compatible||!cleanSession(x.session,compatible))return false;}
      if(x.v===VERSION&&x.history){
        if(!x.history.skills||typeof x.history.skills!=='object'||Array.isArray(x.history.skills))return false;
        for(const [id,r] of Object.entries(x.history.skills))if(!cleanSkill(r,legacyLesson(byId(id))||{}))return false;
        if(x.history.session){const legacy=legacyLesson(byId(x.history.session.id));if(!legacy||!cleanSession(x.history.session,legacy))return false;}
      }
      return true;
    }catch(e){return false;}
  }
  function freshRevision(l,raw){
    const when=raw&&isDay(raw.seenDay)?raw.seenDay:raw.day;
    return {rev:l.rev,learned:'',delayed:'',due:when,interval:0,initial:[],needsPractice:false,seenDay:when,
      seen:validIds(raw.seen,l),last:null,reviewSets:[],revisionPending:true};
  }
  function migrateSession(st,raw){
    const l=raw&&byId(raw.id),legacy=legacyLesson(l);
    if(!legacy||raw.rev!==1)return cleanSession(raw);
    const old=cleanSession(raw,legacy);if(!old)return null;
    // Unchanged Korean items retain their index, answer and session phase.
    // Previous arithmetic-only sessions cannot prove the new manipulation objective.
    const unchanged=!l.requiredTransfer&&old.indices.every(i=>legacy.variants[i].id===l.variants[i]?.id);
    if(unchanged)return cleanSession({...old,rev:l.rev},l);
    st.history.session=old;
    const r=st.skills[l.id]||freshRevision(l,old);
    const exposed=old.results.filter(x=>x.exposed!==false).map(x=>x.id);
    if((old.mode==='review'||old.at>=2)&&(!old.response||old.response.exposed!==false))exposed.push(legacy.variants[old.indices[old.at]].id);
    // Previously exposed unchanged items still cannot certify this day's fresh work.
    if(r.seenDay<=old.day){r.seen=validIds((r.seenDay===old.day?r.seen:[]).concat(exposed),l);r.seenDay=old.day;}
    st.skills[l.id]=r;
    return null;
  }
  function load(raw){
    const st=empty();
    if(typeof raw!=='string'||raw.length>MAX_BYTES)return st;
    let json;try{json=JSON.parse(raw);}catch(e){return st;}
    if(!json||![1,VERSION].includes(json.v))return st;
    if(json.v===VERSION&&json.history){
      for(const l of D.skills){const legacy=legacyLesson(l),r=legacy&&json.history.skills&&has(json.history.skills,l.id)?cleanSkill(json.history.skills[l.id],legacy):null;if(r)st.history.skills[l.id]=r;}
      const oldSession=json.history.session,legacy=oldSession&&legacyLesson(byId(oldSession.id));
      if(legacy)st.history.session=cleanSession(oldSession,legacy);
    }
    for(const l of D.skills){
      const rawSkill=json.skills&&has(json.skills,l.id)?json.skills[l.id]:null,s=cleanSkill(rawSkill,l);
      if(s){st.skills[l.id]=s;continue;}
      const legacy=json.v===1&&legacyLesson(l),old=legacy&&cleanSkill(rawSkill,legacy);
      if(old){st.history.skills[l.id]=old;st.skills[l.id]=freshRevision(l,old);}
    }
    for(const sub of Object.keys(D.subjects)) if(json.entry&&has(json.entry,sub)&&has(D.stages,json.entry[sub]))st.entry[sub]=json.entry[sub];
    st.session=json.v===1?migrateSession(st,json.session):cleanSession(json.session);
    if(json.daily&&isDay(json.daily.day))st.daily={day:json.daily.day,minutes:count(json.daily.minutes,600),lessons:count(json.daily.lessons,100),lastSubject:has(D.subjects,json.daily.lastSubject)?json.daily.lastSubject:''};
    return st;
  }
  function status(st,id,day){
    const l=byId(id), r=l&&st.skills[id];
    if(!r||r.rev!==l.rev)return 'unseen';
    if(r.due<=day)return 'due';
    if(r.needsPractice)return 'learning';
    if(r.delayed)return 'retained';
    if(r.learned)return 'verified';
    return 'learning';
  }
  function due(st,day){return D.skills.filter(l=>status(st,l.id,day)==='due').sort((a,b)=>st.skills[a.id].due.localeCompare(st.skills[b.id].due));}
  const ageStage={age4:'A',age5:'B',age6:'C',age7:'C',g1:'D',g2:'E',g3:'F'};
  function recommend(st,subject,band,day){
    const list=D.skills.filter(l=>l.subject===subject).sort((a,b)=>a.stage.localeCompare(b.stage));
    const pending=st.session&&byId(st.session.id);if(pending&&pending.subject===subject)return pending;
    const overdue=due(st,day).find(l=>l.subject===subject&&availability(st,l.id,day)!=='blocked');if(overdue)return overdue;
    const entry=st.entry[subject]||ageStage[band]||'D';
    const candidates=list.filter(l=>l.stage>=entry);const order=(candidates.length?candidates:list.slice(-1)).concat(list.filter(l=>!candidates.includes(l)));
    const available=order.filter(l=>availability(st,l.id,day)!=='blocked');
    // Start at the recommended entry; prerequisites are advisory, never a gate.
    return available.find(l=>st.skills[l.id]&&(st.skills[l.id].needsPractice||st.skills[l.id].revisionPending))||available.find(l=>status(st,l.id,day)==='unseen')||available.find(l=>status(st,l.id,day)==='learning')||available[0]||null;
  }
  function setEntry(st,sub,stage){if(!has(D.subjects,sub)||!has(D.stages,stage))return st;const n=clone(st);n.entry[sub]=stage;return n;}
  // Pure selection and session planning: no clock, storage, or global randomness.
  function hash(value){let h=2166136261;for(const ch of String(value)){h^=ch.charCodeAt(0);h=Math.imul(h,16777619);}return h>>>0;}
  function permute(values,seed){
    const out=values.slice();let n=seed>>>0;
    for(let i=out.length-1;i>0;i--){n=(Math.imul(n,1664525)+1013904223)>>>0;const j=n%(i+1);[out[i],out[j]]=[out[j],out[i]];}
    return out;
  }
  function current(st){
    const s=st.session,l=s&&byId(s.id);if(!l)return null;
    const phase=s.mode==='review'?'review':s.at===0?'model':s.at===1?'guided':s.at===s.indices.length-1?'transfer':'independent';
    const source=l.variants[s.indices[s.at]];
    // Existing paused sessions without a seed preserve their old visible order.
    const item=source.kind==='choice'&&!source.fixedChoiceOrder&&s.seed!==undefined?
      {...source,options:permute(source.options,hash(s.seed+'|'+source.id+'|'+s.at))}:source;
    return {lesson:l,item,phase,at:s.at,length:s.indices.length,help:s.help,assist:s.assist,response:s.response};
  }
  const isTransfer=(l,q)=>!!q&&!!q.transfer&&(!l.requiredTransfer||q.kind===l.requiredTransfer);
  function pickIndices(pool,l,n,offset=0){
    if(pool.length<n)return [];
    const rotated=pool.slice(offset%pool.length).concat(pool.slice(0,offset%pool.length));
    const selected=rotated.slice(0,n);
    if(!selected.some(i=>isTransfer(l,l.variants[i]))){const candidate=rotated.find(i=>isTransfer(l,l.variants[i]));if(candidate===undefined)return [];selected[n-1]=candidate;}
    const transfer=selected.findIndex(i=>isTransfer(l,l.variants[i]));
    if(transfer>=0){const last=selected[n-1];selected[n-1]=selected[transfer];selected[transfer]=last;}
    return selected;
  }
  function reviewPool(l,r,seen){return l.variants.map((q,i)=>i).slice(2).filter(i=>!r.initial.includes(l.variants[i].id)&&!seen.includes(l.variants[i].id));}
  function recentReviewPick(pool,l,r,seed){
    if(pool.length<3)return [];
    const history=r.reviewSets||cleanReviewSets(r,l), recent=history[history.length-1]||[];
    const order=permute(pool,seed);
    // Enumerate only triples (bounded by authored pool size), minimize reuse of
    // previous review; break ties using the prior two sets then stable shuffle.
    let best=[],score=Infinity;
    for(let a=0;a<order.length-2;a++)for(let b=a+1;b<order.length-1;b++)for(let c=b+1;c<order.length;c++){
      const set=[order[a],order[b],order[c]],ids=set.map(i=>l.variants[i].id);
      if(!set.some(i=>isTransfer(l,l.variants[i])))continue;
      const value=ids.filter(x=>recent.includes(x)).length*100+
        history.slice(0,-1).reduce((sum,h,i)=>sum+ids.filter(x=>h.includes(x)).length*(i+1),0);
      if(value<score){score=value;best=set;}
    }
    return best.length?pickIndices(best,l,3):[];
  }
  function plan(st,id,day,requested){
    const l=byId(id);if(!l||!isDay(day)||(requested&&!['learn','review','practice'].includes(requested)))return null;
    const r=st.skills[id],validR=r&&r.rev===l.rev?r:null;
    const all=l.variants.map((q,i)=>i).slice(2),seen=validR&&validR.seenDay===day?validR.seen:[];
    let mode=requested||((validR&&validR.due<=day&&validR.learned&&validR.learned<day)?'review':'learn');
    const seed=hash(id+'|'+day+'|'+summary(st,day).lessons+'|'+mode+'|'+seen.join(','));
    if(mode==='review'){
      if(!validR||!validR.learned||validR.learned>=day||validR.due>day)return null;
      const indices=recentReviewPick(reviewPool(l,validR,seen),l,validR,seed);
      return indices.length?{mode,indices,seed}:null;
    }
    if(validR&&validR.learned)mode='practice';
    const fresh=all.filter(i=>!seen.includes(l.variants[i].id));
    // First study keeps the authored progression; later practice rotates variants.
    let candidates=validR?permute(fresh,seed):fresh;
    // A historical Korean evidence record is not certification of revised prompts.
    // On the same day after exposure, practice is allowed but mastery waits.
    if(validR&&validR.revisionPending&&l.revisionEvidence){
      const required=l.revisionEvidence.map(id=>l.variants.findIndex(q=>q.id===id));
      if(required.every(i=>fresh.includes(i)))candidates=required.concat(candidates.filter(i=>!required.includes(i)));
      else mode='practice';
    }
    let indices=pickIndices(candidates,l,5);
    if(!indices.length){mode='practice';indices=pickIndices(permute(all,seed),l,5);}
    return indices.length?{mode,indices:[0,1].concat(indices),seed}:null;
  }
  function availability(st,id,day){const p=plan(st,id,day);return p?p.mode:'blocked';}
  function start(st,id,day,requested){
    if(st.session)return st;
    const l=byId(id),p=plan(st,id,day,requested);if(!l||!p)return st;
    const n=clone(st);n.session={id,rev:l.rev,mode:p.mode,day,indices:p.indices,seed:p.seed,at:0,results:[],help:false,assist:false,response:null,draft:[]};return n;
  }
  function abandon(st,day){
    if(!st.session)return st;
    // Already shown assessment variants cannot be counted as new on same-day restart.
    const n=clone(st), s=n.session,l=byId(s.id);
    const old=n.skills[s.id];
    const base=old&&old.rev===l.rev?old:{rev:l.rev,learned:'',delayed:'',due:dayAdd(day,1),interval:0,initial:[],needsPractice:false,seenDay:day,seen:[],last:null,reviewSets:[]};
    const exposed=s.results.filter(r=>r.exposed!==false).map(r=>r.id);
    if((s.mode==='review'||s.at>=2)&&(!s.response||s.response.exposed!==false))exposed.push(l.variants[s.indices[s.at]].id);
    base.seen=validIds((base.seenDay===day?base.seen:[]).concat(exposed),l);base.seenDay=day;
    n.skills[s.id]=base;n.session=null;return n;
  }
  function hint(st){
    if(!st.session||st.session.response)return st;const n=clone(st);n.session.help=true;return n;
  }
  function support(st){if(!st.session||st.session.response)return st;const n=clone(st);n.session.assist=true;return n;}
  function draft(st,value){
    if(!st.session||st.session.response||!Array.isArray(value))return st;
    const n=clone(st);n.session.draft=value.slice(0,12).filter(x=>typeof x==='string'&&x.length<30);return n;
  }
  function answer(st,response,opts={}){
    const q=current(st);if(!q||q.phase==='model'||q.response)return st;
    const n=clone(st), s=n.session;
    const missing=!!q.item.audio&&!opts.audioReady;
    s.response={id:q.item.id,ok:correct(q.item,response),independent:q.phase!=='guided'&&!s.help&&!s.assist&&!missing,missing,exposed:true};
    return n;
  }
  function deferAudio(st){
    const q=current(st);if(!q||q.phase==='model'||q.response||!q.item.audio)return st;
    const n=clone(st),s=n.session;
    s.response={id:q.item.id,ok:false,independent:false,missing:true,exposed:!!(s.help||s.assist)};
    return n;
  }
  function summary(st,day){return st.daily.day===day?st.daily:{day,minutes:0,lessons:0,lastSubject:''};}
  function next(st,day){
    const q=current(st);if(!q||!isDay(day)||day<st.session.day||(q.phase!=='model'&&!q.response))return st;
    const n=clone(st),s=n.session,l=q.lesson;
    if(q.phase==='review'||q.phase==='independent'||q.phase==='transfer')s.results.push(s.response);
    s.at++;s.help=false;s.assist=false;s.response=null;s.draft=[];
    if(s.at<s.indices.length)return n;
    const previous=n.skills[l.id];
    const r=previous&&previous.rev===l.rev?previous:{rev:l.rev,learned:'',delayed:'',due:dayAdd(day,1),interval:0,initial:[],needsPractice:false,seenDay:day,seen:[],last:null,reviewSets:[]};
    const results=s.results, independent=results.filter(x=>x.independent&&!x.missing);
    const got=independent.filter(x=>x.ok), transfer=got.some(x=>isTransfer(l,l.variants.find(v=>v.id===x.id)));
    const revisedOK=!r.revisionPending||!l.revisionEvidence||l.revisionEvidence.every(id=>got.some(x=>x.id===id));
    const passed=results.length===(s.mode==='review'?3:5)&&got.length>=(s.mode==='review'?2:4)&&transfer&&revisedOK;
    const record={day,mode:s.mode,ids:results.map(x=>x.id),total:independent.length,correct:got.length,helped:results.filter(x=>!x.independent&&!x.missing).length,missing:results.filter(x=>x.missing).length,transfer,passed};
    const exposed=results.filter(x=>x.exposed!==false).map(x=>x.id);
    r.seen=validIds((r.seenDay===day?r.seen:[]).concat(exposed),l);r.seenDay=day;
    if(s.mode==='review'&&exposed.length)r.reviewSets=(r.reviewSets||[]).concat([exposed]).slice(-3);
    if(s.mode==='review'){
      if(passed){r.needsPractice=false;r.delayed=day;r.interval=Math.min(r.interval+1,INTERVALS.length-1);r.due=dayAdd(day,INTERVALS[r.interval]);}
      else if(record.missing>0){/* inconclusive audio failure: preserve existing due & evidence */}
      else{r.needsPractice=true;r.interval=0;r.due=dayAdd(day,1);}
    }else if(s.mode==='learn'){
      if(passed){r.learned=day;r.delayed='';r.initial=record.ids.slice();r.interval=0;r.needsPractice=false;delete r.revisionPending;}
      r.due=dayAdd(day,1);
    }
    r.last=record;n.skills[l.id]=r;
    const sum=summary(n,day);n.daily={day,minutes:Math.min(600,sum.minutes+(s.mode==='review'?3:l.minutes)),lessons:Math.min(100,sum.lessons+1),lastSubject:l.subject};
    n.session=null;return n;
  }
  return {KEY,VERSION,INTERVALS,empty,load,canWrite,dayKey,dayAdd,validate,correct,status,due,recommend,setEntry,current,availability,start,abandon,hint,support,draft,answer,deferAudio,next,summary};
});
