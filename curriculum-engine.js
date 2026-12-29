/* Pure, child-scoped course engine. No localStorage, DOM, network, or clock side effects. */
(function(root,factory){
  if(typeof module==='object' && module.exports) module.exports=factory(require('./curriculum-data.js'));
  else root.CWQCurriculum=factory(root.CWQCurriculumData);
})(typeof window!=='undefined'?window:globalThis,function(D){
  'use strict';
  const KEY='cwq_curriculum_v1', VERSION=1, INTERVALS=[1,3,7,14,30], MAX_BYTES=60000;
  const has=(o,k)=>o!=null&&typeof k==='string'&&Object.prototype.hasOwnProperty.call(o,k);
  const clone=x=>JSON.parse(JSON.stringify(x));
  const byId=id=>typeof id==='string'&&has(D.byId,id)?D.byId[id]:null;
  const isDay=d=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&Number.isFinite(Date.parse(d+'T00:00:00Z'))&&new Date(d+'T00:00:00Z').toISOString().slice(0,10)===d;
  const dayAdd=(d,n)=>new Date(Date.parse(d+'T00:00:00Z')+86400000*n).toISOString().slice(0,10);
  const dayKey=(now=new Date())=>[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-');
  function empty(){return {v:VERSION,skills:{},entry:{},session:null,daily:{day:'',minutes:0,lessons:0,lastSubject:''}};}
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
        if(keys.has(q.id)||!q.prompt||!q.feedback||!['choice','tiles','count','split','clock'].includes(q.kind))errs.push(l.id+': variant '+q.id);
        keys.add(q.id);
        if(q.kind==='choice'&&(!q.options.includes(q.answer)||new Set(q.options).size!==q.options.length||q.options.length<3))errs.push(q.id+': choice');
        if(q.kind==='tiles'&&(!Array.isArray(q.answer)||!q.answer.every(a=>q.options.includes(a))))errs.push(q.id+': tiles');
        if(q.kind==='count'&&String(q.objects.length)!==q.answer)errs.push(q.id+': count');
        if(q.kind==='split'&&(q.left!==q.answer[0]||q.answer[0]+q.answer[1]!==q.total))errs.push(q.id+': split');
        if(q.kind==='clock'&&(!/^([1-9]|1[0-2])$/.test(q.answer)))errs.push(q.id+': clock');
        if(q.audio&&(!['E0','E1'].includes(q.audio.stage)||!q.audio.key))errs.push(q.id+': audio');
      }
      if(!l.variants.slice(2,7).some(x=>x.transfer)||!l.variants.slice(7).some(x=>x.transfer))errs.push(l.id+': transfer');
      for(const p of l.prereq) if(!byId(p)||byId(p).subject!==l.subject) errs.push(l.id+': prerequisite '+p);
      function visit(id,trail){if(trail.includes(id)){errs.push(l.id+': cycle');return;} const s=byId(id);if(s) s.prereq.forEach(p=>visit(p,trail.concat(id)));}
      visit(l.id,[]);
    }
    return errs;
  }
  function validIds(arr,l,limit=12){return Array.isArray(arr)?[...new Set(arr.filter(id=>l.variants.some(q=>q.id===id)))].slice(0,limit):[];}
  function count(n,max){return Number.isInteger(n)&&n>=0?Math.min(n,max):0;}
  function cleanLast(raw,l){
    if(!raw||!isDay(raw.day)||!['learn','review','practice'].includes(raw.mode))return null;
    const ids=validIds(raw.ids,l,5);
    const total=count(raw.total,ids.length), correctN=count(raw.correct,total);
    return {day:raw.day,mode:raw.mode,ids,total,correct:correctN,helped:count(raw.helped,ids.length),missing:count(raw.missing,ids.length),transfer:!!raw.transfer,passed:!!raw.passed};
  }
  function cleanSkill(raw,l){
    if(!raw||raw.rev!==l.rev||!isDay(raw.due)||!isDay(raw.seenDay))return null;
    const learned=isDay(raw.learned)?raw.learned:'';
    const delayed=learned&&isDay(raw.delayed)&&raw.delayed>learned?raw.delayed:'';
    const initial=validIds(raw.initial,l,5);
    const established=learned&&initial.length===5;
    return {rev:l.rev,learned:established?learned:'',delayed:established?delayed:'',due:raw.due,interval:count(raw.interval,INTERVALS.length-1),
      initial:established?initial:[],seenDay:raw.seenDay,seen:validIds(raw.seen,l),last:cleanLast(raw.last,l)};
  }
  function cleanSession(raw){
    const l=raw&&byId(raw.id);
    if(!l||raw.rev!==l.rev||!['learn','review','practice'].includes(raw.mode)||!isDay(raw.day)||!Array.isArray(raw.indices))return null;
    const len=raw.mode==='review'?3:7;
    if(raw.indices.length!==len||new Set(raw.indices).size!==len||!raw.indices.every(n=>validIndex(n,l))||!Number.isInteger(raw.at)||raw.at<0||raw.at>=len)return null;
    if(raw.mode==='review' ? raw.indices.some(n=>n<2) : (raw.indices[0]!==0||raw.indices[1]!==1||raw.indices.slice(2).some(n=>n<2)))return null;
    if(!Array.isArray(raw.results)||raw.results.length>5)return null;
    const expected=raw.mode==='review'?raw.indices.slice(0,raw.at):raw.indices.slice(2,raw.at);
    if(raw.results.length!==expected.length)return null;
    const cleanResult=(r,n)=>{
      if(!r||r.id!==l.variants[n].id||typeof r.ok!=='boolean'||typeof r.independent!=='boolean'||typeof r.missing!=='boolean')return null;
      return {id:r.id,ok:r.ok,independent:r.independent&&!r.missing,missing:r.missing};
    };
    const results=raw.results.map((r,i)=>cleanResult(r,expected[i]));
    if(results.some(x=>!x))return null;
    const response=raw.response?cleanResult(raw.response,raw.indices[raw.at]):null;
    if(raw.response&&!response)return null;
    const draft=Array.isArray(raw.draft)?raw.draft.slice(0,12).filter(x=>typeof x==='string'&&x.length<30):[];
    return {id:l.id,rev:l.rev,mode:raw.mode,day:raw.day,indices:raw.indices.slice(),at:raw.at,results,help:!!raw.help,assist:!!raw.assist,response,draft};
  }
  function canWrite(raw){
    if(raw===null||raw===undefined)return true;
    if(typeof raw!=='string'||raw.length>MAX_BYTES)return false;
    try {const x=JSON.parse(raw);return !!(x&&x.v===VERSION&&typeof x.skills==='object'&&x.skills!==null&&!Array.isArray(x.skills));}
    catch(e){return false;}
  }
  function load(raw){
    const st=empty();
    if(typeof raw!=='string'||raw.length>MAX_BYTES)return st;
    let json;try{json=JSON.parse(raw);}catch(e){return st;}
    if(!json||json.v!==VERSION)return st;
    for(const l of D.skills){const rawSkill=json.skills&&has(json.skills,l.id)?json.skills[l.id]:null;const s=cleanSkill(rawSkill,l);if(s)st.skills[l.id]=s;}
    for(const sub of Object.keys(D.subjects)) if(json.entry&&has(json.entry,sub)&&has(D.stages,json.entry[sub]))st.entry[sub]=json.entry[sub];
    st.session=cleanSession(json.session);
    if(json.daily&&isDay(json.daily.day))st.daily={day:json.daily.day,minutes:count(json.daily.minutes,600),lessons:count(json.daily.lessons,100),lastSubject:has(D.subjects,json.daily.lastSubject)?json.daily.lastSubject:''};
    return st;
  }
  function status(st,id,day){
    const l=byId(id), r=l&&st.skills[id];
    if(!r||r.rev!==l.rev)return 'unseen';
    if(r.due<=day)return 'due';
    if(r.delayed)return 'retained';
    if(r.learned)return 'verified';
    return 'learning';
  }
  function due(st,day){return D.skills.filter(l=>status(st,l.id,day)==='due').sort((a,b)=>st.skills[a.id].due.localeCompare(st.skills[b.id].due));}
  const ageStage={age4:'A',age5:'B',age6:'C',age7:'C',g1:'D',g2:'E',g3:'F'};
  function recommend(st,subject,band,day){
    const list=D.skills.filter(l=>l.subject===subject);
    const pending=st.session&&byId(st.session.id);if(pending&&pending.subject===subject)return pending;
    const overdue=due(st,day).find(l=>l.subject===subject);if(overdue)return overdue;
    const entry=st.entry[subject]||ageStage[band]||'D';
    const candidates=list.filter(l=>l.stage>=entry);const order=(candidates.length?candidates:list.slice(-1)).concat(list.filter(l=>!candidates.includes(l)));
    // Start at the recommended entry; prerequisites are advisory, never a gate.
    return order.find(l=>status(st,l.id,day)==='unseen')||list.find(l=>status(st,l.id,day)==='learning')||order[0]||null;
  }
  function setEntry(st,sub,stage){if(!has(D.subjects,sub)||!has(D.stages,stage))return st;const n=clone(st);n.entry[sub]=stage;return n;}
  function current(st){
    const s=st.session,l=s&&byId(s.id);if(!l)return null;
    const phase=s.mode==='review'?'review':s.at===0?'model':s.at===1?'guided':s.at===s.indices.length-1?'transfer':'independent';
    return {lesson:l,item:l.variants[s.indices[s.at]],phase,at:s.at,length:s.indices.length,help:s.help,assist:s.assist,response:s.response};
  }
  function pickIndices(pool,l,n,offset=0){
    if(pool.length<n)return [];
    const rotated=pool.slice(offset%pool.length).concat(pool.slice(0,offset%pool.length));
    const selected=rotated.slice(0,n);
    if(!selected.some(i=>l.variants[i].transfer)){const candidate=rotated.find(i=>l.variants[i].transfer);if(candidate===undefined)return [];selected[n-1]=candidate;}
    // The final item is the context/representation check.
    const transfer=selected.findIndex(i=>l.variants[i].transfer);
    if(transfer>=0){const last=selected[n-1];selected[n-1]=selected[transfer];selected[transfer]=last;}
    return selected;
  }
  function start(st,id,day,requested){
    const l=byId(id);if(!l||!isDay(day)||st.session)return st;
    const r=st.skills[id], validR=r&&r.rev===l.rev?r:null;
    const all=l.variants.map((q,i)=>i).slice(2), seen=validR&&validR.seenDay===day?validR.seen:[];
    let mode=requested||((validR&&validR.due<=day&&validR.learned&&validR.learned<day)?'review':'learn');
    if(mode==='review'&&(!validR||!validR.learned||validR.learned>=day||validR.due>day))return st;
    let indices;
    if(mode==='review'){
      const fresh=all.filter(i=>!validR.initial.includes(l.variants[i].id)&&!seen.includes(l.variants[i].id));
      indices=pickIndices(fresh,l,3,validR.interval);
      if(!indices.length)return st;
    }else{
      if(validR&&validR.learned)mode='practice'; // Never demote or defer a scheduled review because of voluntary practice.
      const fresh=all.filter(i=>!seen.includes(l.variants[i].id));
      indices=pickIndices(fresh,l,5);
      if(!indices.length){mode='practice';indices=pickIndices(all,l,5);}
      indices=[0,1].concat(indices);
    }
    const n=clone(st);n.session={id,rev:l.rev,mode,day,indices,at:0,results:[],help:false,assist:false,response:null,draft:[]};return n;
  }
  function abandon(st,day){
    if(!st.session)return st;
    // Already shown assessment variants cannot be counted as new on same-day restart.
    const n=clone(st), s=n.session,l=byId(s.id);
    const old=n.skills[s.id];
    const base=old&&old.rev===l.rev?old:{rev:l.rev,learned:'',delayed:'',due:dayAdd(day,1),interval:0,initial:[],seenDay:day,seen:[],last:null};
    const exposed=s.indices.slice(s.mode==='review'?0:2,s.at+1).map(i=>l.variants[i].id);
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
    s.response={id:q.item.id,ok:correct(q.item,response),independent:q.phase!=='guided'&&!s.help&&!s.assist&&!missing,missing};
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
    const r=previous&&previous.rev===l.rev?previous:{rev:l.rev,learned:'',delayed:'',due:dayAdd(day,1),interval:0,initial:[],seenDay:day,seen:[],last:null};
    const results=s.results, independent=results.filter(x=>x.independent&&!x.missing);
    const got=independent.filter(x=>x.ok), transfer=got.some(x=>l.variants.find(v=>v.id===x.id).transfer);
    const passed=results.length===(s.mode==='review'?3:5)&&got.length>=(s.mode==='review'?2:4)&&transfer;
    const record={day,mode:s.mode,ids:results.map(x=>x.id),total:independent.length,correct:got.length,helped:results.filter(x=>!x.independent&&!x.missing).length,missing:results.filter(x=>x.missing).length,transfer,passed};
    r.seen=validIds((r.seenDay===day?r.seen:[]).concat(record.ids),l);r.seenDay=day;
    if(s.mode==='review'){
      if(passed){r.delayed=day;r.interval=Math.min(r.interval+1,INTERVALS.length-1);r.due=dayAdd(day,INTERVALS[r.interval]);}
      else if(record.missing>0){/* inconclusive audio failure: preserve existing due & evidence */}
      else{r.learned='';r.delayed='';r.initial=[];r.interval=0;r.due=dayAdd(day,1);}
    }else if(s.mode==='learn'){
      if(passed){r.learned=day;r.delayed='';r.initial=record.ids.slice();r.interval=0;}
      r.due=dayAdd(day,1);
    }
    r.last=record;n.skills[l.id]=r;
    const sum=summary(n,day);n.daily={day,minutes:Math.min(600,sum.minutes+(s.mode==='review'?3:l.minutes)),lessons:Math.min(100,sum.lessons+1),lastSubject:l.subject};
    n.session=null;return n;
  }
  return {KEY,VERSION,INTERVALS,empty,load,canWrite,dayKey,dayAdd,validate,correct,status,due,recommend,setEntry,current,start,abandon,hint,support,draft,answer,next,summary};
});
