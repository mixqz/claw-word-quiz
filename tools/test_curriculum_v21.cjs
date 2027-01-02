const {test}=require('node:test');
const assert=require('node:assert/strict');
const D=require('../curriculum-data.js'),E=require('../curriculum-engine.js');
const d='2026-12-30';
function complete(s,when,opts={}){
 while(s.session){
  const q=E.current(s);
  if(q.phase!=='model'){
   if(opts.defer&&q.item.audio)s=E.deferAudio(s);
   else s=E.answer(s,q.item.answer,{audioReady:!opts.missing});
  }
  s=E.next(s,when);
 }
 return s;
}
function learned(id){return complete(E.start(E.empty(),id,d),d);}
test('maximum spaced review never repeats the same consecutive set when alternatives exist',()=>{
 let s=learned('ma-bond'),prev=[];
 for(let k=0;k<12;k++){
  let day=s.skills['ma-bond'].due;
  s=E.start(s,'ma-bond',day);
  assert(s.session);
  let set=s.session.indices.slice().sort((a,b)=>a-b);
  assert.notDeepEqual(set,prev);prev=set;
  s=complete(s,day);
  assert.equal(E.status(s,'ma-bond',day),'retained');
 }
});
test('unrevealed unavailable audio can be retried the same day without false mastery',()=>{
 let s=learned('en-listen'),day=s.skills['en-listen'].due;
 s=E.start(s,'en-listen',day);
 assert.equal(E.status(s,'en-listen',day),'due');
 s=complete(s,day,{defer:true});
 const r=s.skills['en-listen'];
 assert.equal(r.learned,d);assert.equal(r.due,day);assert.equal(r.last.total,0);
 assert.equal(r.seen.length,0);
 assert.equal(E.availability(s,'en-listen',day),'review');
 let again=E.start(s,'en-listen',day);
 assert(again.session);s=complete(again,day);
 assert.equal(E.status(s,'en-listen',day),'retained');
});
test('revealed audio answers are excluded from independent retests; blocked review does not dead-end recommendation',()=>{
 let s=learned('en-sentence'),day=s.skills['en-sentence'].due;
 s=complete(E.start(s,'en-sentence',day),day,{missing:true});
 const prior=s.skills['en-sentence'];
 assert.equal(prior.learned,d); assert(prior.seen.length===3);
 assert.equal(E.availability(s,'en-sentence',day),'blocked');
 assert.notEqual(E.recommend(s,'en','g1',day).id,'en-sentence');
 assert(!E.start(s,'en-sentence',day).session);
});
test('ordinary choice order is session-bound and survives reload, not an item-id cue',()=>{
 const opts=new Set();
 for(let n=0;n<30;n++){
  let s=E.start(E.empty(),'en-listen',E.dayAdd(d,n));s=E.next(s,E.dayAdd(d,n));
  let q=E.current(s);
  opts.add(q.item.options.join('|'));
  assert.deepEqual(E.current(E.load(JSON.stringify(s))).item.options,q.item.options);
  assert.equal(q.item.options.length,new Set(q.item.options).size);
 }
 assert(opts.size>=5);
});
test('all subjects cover all six stages with 28 or more real lessons',()=>{
 assert(D.skills.length>=28);
 for(const subject of Object.keys(D.subjects))for(const stage of Object.keys(D.stages))assert(D.skills.some(x=>x.subject===subject&&x.stage===stage),subject+' '+stage);
 assert.deepEqual(E.validate(),[]);
 for(const l of D.skills)assert(l.variants.length>=11,l.id);
});
test('successful assisted, revealed or deferred items never count as independent',()=>{
 let s=E.start(learned('en-listen'),'en-listen',E.dayAdd(d,1));
 s=E.deferAudio(s);
 assert(s.session.response.missing&&!s.session.response.independent&&!s.session.response.exposed);
 s=E.next(s,E.dayAdd(d,1));
 s=E.hint(s);s=E.deferAudio(s);
 assert(s.session.response.exposed,'hint revealed the answer');
});

test('new arithmetic answers agree with visible stimulus and one unique option',()=>{
 let checked=0;
 for(const id of ['ma-addsub','ma-ten','ma-multiply','ma-divide']){
  for(const q of D.byId[id].variants){
   if(q.kind==='tenframe'){assert.deepEqual(q.answer,[10-q.startCount,1,q.startCount+q.poolCount-10],q.id);continue;}
   let expected;
   if(q.display&&q.display.includes('□')){
    const m=q.display.match(/^(\d+) ([+−÷]) (\d+|□) = (\d+|□)$/);
    assert(m,q.display);
    const a=Number(m[1]),b=Number(m[3]),c=Number(m[4]);
    expected=m[3]==='□'?c-a:m[2]==='+'?a+b:m[2]==='−'?a-b:a/b;
   }else if(q.display){
    const groups=q.display.split(' / ');expected=groups.reduce((s,x)=>s+[...x].length,0);
   }else{
    const ns=q.prompt.match(/\d+/g).map(Number);
    assert.equal(ns.length,2,q.prompt);
    expected=id==='ma-addsub'?(q.prompt.includes('나눠 주었어요')?ns[0]-ns[1]:ns[0]+ns[1]):id==='ma-ten'?ns[0]+ns[1]:id==='ma-multiply'?ns[0]*ns[1]:ns[0]/ns[1];
   }
   assert.equal(q.answer,String(expected),q.id);
   assert.equal(q.options.filter(x=>x===q.answer).length,1,q.id);checked++;
  }
 }
 assert.equal(checked,48);
});

test('all legacy lesson IDs and saved variant index positions are retained',()=>{
 const ids=['ko-syllable','ko-cv','ko-coda','ma-count','ma-bond','ma-clock','en-listen','en-sound','en-cvc','play-sort','play-pattern','play-safety','ko-reading','ma-place','en-sentence','play-story'];
 assert.deepEqual(D.skills.slice(0,ids.length).map(x=>x.id),ids);
 for(const l of D.skills){assert(l.practice&&l.practice.label&&l.practice.sub&&l.practice.learn,l.id);}
 // A synthetic v20 session contained no seed. Its old option order and indices
 // must survive loading; new sessions get their own deterministic order.
 let s=E.start(E.empty(),'en-listen',d);delete s.session.seed;s=E.next(s,d);
 assert.deepEqual(E.current(E.load(JSON.stringify(s))).item.options,D.byId['en-listen'].variants[1].options);
});

test('actual audio scripts validate extra word translations, not only duration',()=>{
 global.window={};delete require.cache[require.resolve('../en-audio-e1.js')];require('../en-audio-e1.js');
 for(const q of D.byId['en-listen'].variants.filter(v=>v.id.includes('v21'))){
  const entry=window.CWEN_AUDIO.words[q.audio.key];
  assert(entry,q.id);
  // '승합차' is the familiar Korean term for a van.
  assert(q.feedback.includes(entry.ko)||q.audio.key==='van',q.id+': '+entry.ko+' / '+q.feedback);
 }
});

test('new multiplication model and guiding examples have concrete grouped objects',()=>{
 for(const q of D.byId['ma-multiply'].variants.slice(0,2)){
  assert(q.visualGroups&&q.visualGroups.length>=2);
  assert.equal(q.visualGroups.reduce((s,x)=>s+x,0),Number(q.answer));
  assert.equal(new Set(q.visualGroups).size,1);
 }
});
test('data-reading lesson presents labeled structured observations',()=>{
 for(const q of D.byId['play-data'].variants){
  assert(Array.isArray(q.dataRows)&&q.dataRows.length===3,q.id);
  for(const row of q.dataRows)assert(row.label&&Number.isFinite(row.value)&&row.unit,q.id);
 }
});
test('actual v20 engine synthetic fixture preserves prior evidence and visible paused question',()=>{
 const old=require('./fixtures/curriculum-v20-synthetic.json');
 const migrated=E.load(JSON.stringify(old.state));
 assert.equal(Object.keys(migrated.skills).length,16);
 for(const [id,record] of Object.entries(old.state.skills)){
  for(const k of ['learned','delayed','due','interval','initial','seen','seenDay','last'])assert.deepEqual(migrated.skills[id][k],record[k],[id,k]);
 }
 assert.deepEqual(migrated.entry,old.state.entry);
 const q=E.current(migrated);
 assert.equal(q.item.id,old.current.id);
 assert.deepEqual(q.item.options,old.current.options);
 assert.equal(q.response.ok,old.state.session.response.ok);
});
test('failed spaced retrieval schedules relearning without erasing prior evidence or claiming retention',()=>{
 let s=learned('ma-bond');
 let day=s.skills['ma-bond'].due;
 s=complete(E.start(s,'ma-bond',day),day);
 const initial=s.skills['ma-bond'].learned,delayed=s.skills['ma-bond'].delayed;
 day=s.skills['ma-bond'].due;s=E.start(s,'ma-bond',day);
 while(s.session)s=E.next(E.answer(s,'wrong'),day);
 const r=s.skills['ma-bond'];
 assert.equal(r.learned,initial);assert.equal(r.delayed,delayed);
 assert.equal(E.status(s,'ma-bond',day),'learning');
 assert.equal(r.due,E.dayAdd(day,1));
 assert.equal(E.status(E.load(JSON.stringify(s)),'ma-bond',day),'learning');
 s=complete(E.start(s,'ma-bond',r.due),r.due);
 assert.equal(E.status(s,'ma-bond',r.due),'retained');
});
