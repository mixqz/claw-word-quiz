const {test}=require('node:test'), assert=require('node:assert/strict');
const E=require('../curriculum-engine.js'),D=require('../curriculum-data.js');
const {a,b,bQuestion}=require('./fixtures/curriculum-v22-synthetic-v23.json');
const round=s=>E.load(JSON.stringify(s));
test('v22 modified goals preserve complete previous evidence, isolate current session, and survive the first ordinary write',()=>{
  const migrated=round(a);
  assert.equal(migrated.v,2);
  for(const id of ['ko-reading','en-listen'])assert.deepEqual(migrated.skills[id],a.skills[id],id);
  for(const id of ['ko-evidence','ma-ten']){
    assert.deepEqual(migrated.history.skills[id],a.skills[id],id);
    assert.equal(migrated.skills[id].learned,'',id);
    assert.equal(migrated.skills[id].rev,D.byId[id].rev);
    assert.ok(migrated.skills[id].revisionPending,id);
  }
  assert.deepEqual(migrated.history.session,a.session);
  assert.equal(migrated.session,null);
  const saved=round(E.setEntry(migrated,'ko','D'));
  assert.deepEqual(saved.history,migrated.history);
  assert.deepEqual(saved.skills['en-listen'],a.skills['en-listen']);
  assert(E.canWrite(JSON.stringify(a)));assert(E.canWrite(JSON.stringify(saved)));
});
test('unchanged profile resumes the same question and exact independent record',()=>{
  const raw=JSON.stringify(b), st=E.load(raw);
  assert.equal(E.current(st).item.id,bQuestion);
  assert.deepEqual(st.session,b.session);
  assert.deepEqual(st.skills['ma-bond'],b.skills['ma-bond']);
  assert.deepEqual(round(st),st); assert.equal(JSON.stringify(b),raw);
});
test('unknown data revisions and unrecognized top-level format cannot be overwritten',()=>{
  let invalid=JSON.stringify({...a,v:99});assert(!E.canWrite(invalid));
  let unknown=JSON.stringify({...a,skills:{...a.skills,'ma-ten':{...a.skills['ma-ten'],rev:99}}});
  assert(!E.canWrite(unknown));
});
test('revised Korean evidence must actually be encountered and answered independently before new mastery',()=>{
 const day='2027-01-02',st=round(a);let s=E.start(st,'ko-evidence',day);
 assert(s.session);
 const l=D.byId['ko-evidence'],wanted=['evidence-v23-growth','evidence-v23-hall','evidence-v23-return'];
 assert(wanted.every(id=>s.session.indices.slice(2).some(i=>l.variants[i].id===id)));
 while(s.session){const q=E.current(s);if(q.phase!=='model'){
   if(q.item.id==='evidence-v23-growth')s=E.hint(s);
   s=E.answer(s,q.item.answer,{audioReady:true});
 }s=E.next(s,day);}
 assert(s.skills['ko-evidence'].revisionPending);
 assert.equal(s.skills['ko-evidence'].learned,'');
 const old=s.history.skills['ko-evidence'];assert.deepEqual(old,a.skills['ko-evidence']);
 s=E.start(s,'ko-evidence','2027-01-03');
 while(s.session){const q=E.current(s);if(q.phase!=='model')s=E.answer(s,q.item.answer,{audioReady:true});s=E.next(s,'2027-01-03');}
 assert.equal(s.skills['ko-evidence'].learned,'2027-01-03');
 assert(!s.skills['ko-evidence'].revisionPending);
 assert.deepEqual(round(s).history.skills['ko-evidence'],old);
});
