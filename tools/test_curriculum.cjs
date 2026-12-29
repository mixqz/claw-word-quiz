const { test } = require('node:test');
const assert = require('node:assert/strict');
const D = require('../curriculum-data.js');
const E = require('../curriculum-engine.js');
const day = '2026-12-29', tomorrow = '2026-12-30';
function finish(state, id, when, opts={}) {
  let s=E.start(state,id,when,opts.mode);
  assert.ok(s.session);
  while(s.session) {
    let q=E.current(s);
    if(q.phase!=='model'){
      if (opts.help) s=E.hint(s);
      s=E.answer(s,opts.wrong?'__not_answer__':q.item.answer,{audioReady:!opts.noAudio});
      assert.ok(s.session.response,'response saved');
    }
    s=E.next(s,when);
  }
  return s;
}
test('16 complete lessons, distinct variants, independent subject graphs',()=>{
  assert.ok(D.skills.length>=16);
  for(const sub of ['ko','ma','en','play']) assert.ok(D.skills.filter(x=>x.subject===sub).length>=4);
  assert.deepEqual(E.validate(),[]);
  for (const l of D.skills){
    assert.ok(l.variants.length>=10);
    assert.ok(l.variants.slice(2,7).some(q=>q.transfer && q.kind!=='choice'||q.transfer && q.options.length>=3));
    assert.ok(l.variants.every(q=>E.correct(q,q.answer)));
  }
});
test('new child never inherits mastery from old stats and read does not mutate',()=>{
 const state=E.load(JSON.stringify({v:1,gg:{ko:100}}));
 assert.equal(E.status(state,'ma-bond',day),'unseen');
 assert.equal(E.recommend(state,'ma','age4',day).id,'ma-count');
 assert.deepEqual(E.load(null),E.empty());
});
test('worked and guided are not evidence; wrong and assisted cannot promote',()=>{
 let s=finish(E.empty(),'ma-bond',day,{help:true});
 assert.equal(E.status(s,'ma-bond',day),'learning');assert.equal(s.skills['ma-bond'].last.correct,0);
 s=finish(E.empty(),'ma-bond',day,{wrong:true}); assert.equal(E.status(s,'ma-bond',day),'learning');
});
test('first independent assessment requires later-day fresh assessment',()=>{
 let s=finish(E.empty(),'ma-bond',day);
 assert.equal(s.skills['ma-bond'].last.total,5);
 assert.equal(s.skills['ma-bond'].last.correct,5);
 assert.equal(E.status(s,'ma-bond',day),'verified');
 assert.equal(s.skills['ma-bond'].due,tomorrow);
 assert.equal(E.start(s,'ma-bond',day,'review').session,null);
 assert.equal(E.status(s,'ma-bond',tomorrow),'due');
 let prior=s.skills['ma-bond'].last.ids;
 s=E.start(s,'ma-bond',tomorrow,'review');
 assert.ok(s.session.indices.every(n=>!prior.includes(D.byId['ma-bond'].variants[n].id)));
 while(s.session){const q=E.current(s);s=E.next(E.answer(s,q.item.answer,{audioReady:true}),tomorrow);}
 assert.equal(E.status(s,'ma-bond',tomorrow),'retained');
 assert.equal(s.skills['ma-bond'].due,'2027-01-02');
});
test('replay same day does not postpone due or erase retained evidence',()=>{
 let s=finish(E.empty(),'ma-bond',day);
 s=finish(s,'ma-bond',day);
 assert.equal(s.skills['ma-bond'].due,tomorrow);
 s=finish(s,'ma-bond',tomorrow,{mode:'review'});
 const due=s.skills['ma-bond'].due;
 s=finish(s,'ma-bond',tomorrow);
 assert.equal(s.skills['ma-bond'].due,due);
 assert.equal(E.status(s,'ma-bond',tomorrow),'retained');
});
test('audio absence is excluded, not counted as a mistake or mastery',()=>{
 let s=finish(E.empty(),'en-listen',day,{noAudio:true});
 assert.equal(s.skills['en-listen'].last.total,0);
 assert.equal(s.skills['en-listen'].last.correct,0);
 assert.equal(E.status(s,'en-listen',day),'learning');
});
test('session can pause, reload, and not double submit',()=>{
 let s=E.start(E.empty(),'ma-count',day);
 s=E.next(s,day);
 let q=E.current(s);s=E.answer(s,q.item.answer,{audioReady:true});
 const snapshot=E.load(JSON.stringify(s)); assert.deepEqual(snapshot,s);
 assert.deepEqual(E.answer(snapshot,'bad',{audioReady:true}),s);
 const step=E.next(snapshot,day);assert.equal(step.session.at,s.session.at+1);
 assert.equal(E.next(step,day).session.at,step.session.at);
});
test('unknown, stale or hostile imported schema is discarded safely and state bounded',()=>{
 let s=finish(E.empty(),'ma-bond',day);
 s.skills['ma-bond'].rev=-1;
 assert.equal(E.status(E.load(JSON.stringify(s)),'ma-bond',day),'unseen');
 const bad=E.load('{"v":1,"skills":{"__proto__":{"polluted":true}},"session":{"id":"bogus"}}');
 assert.equal(bad.session,null); assert.equal({}.polluted,undefined);
 assert.equal(E.load('x'.repeat(205000)).session,null);
 let st=E.empty();
 for(let k=0;k<30;k++) for(const l of D.skills) st=finish(st,l.id,day);
 assert.ok(JSON.stringify(st).length<30000);
});
test('subject-specific starting point and due scheduling never force a lock',()=>{
 let s=E.empty();
 assert.equal(E.recommend(s,'ko','age4',day).id,'ko-syllable');
 s=E.setEntry(s,'ko','C');
 assert.equal(E.recommend(s,'ko','age4',day).id,'ko-coda');
 assert.equal(E.recommend(s,'ma','age4',day).id,'ma-count');
 s=finish(s,'ko-coda',day);
 assert.equal(E.recommend(s,'ko','age4',tomorrow).id,'ko-coda');
 assert.equal(E.start(s,'ma-clock',day).session.id,'ma-clock');
});

test('assisted reading preserves the prompt without giving answer or independent credit',()=>{
 let s=E.start(E.empty(),'ko-reading',day);s=E.next(s,day);s=E.next(E.answer(s,E.current(s).item.answer),day);
 s=E.support(s);assert.equal(s.session.help,false);assert.equal(s.session.assist,true);
 s=E.answer(s,E.current(s).item.answer);assert.equal(s.session.response.independent,false);
 assert.equal(E.load(JSON.stringify(s)).session.assist,true);
});
test('review with only partial audio unavailable does not invalidate learned evidence',()=>{
 let s=finish(E.empty(),'en-listen',day);s=E.start(s,'en-listen',tomorrow,'review');
 const q=E.current(s);s=E.next(E.answer(s,q.item.answer,{audioReady:true}),tomorrow);
 while(s.session)s=E.next(E.answer(s,E.current(s).item.answer,{audioReady:false}),tomorrow);
 assert.equal(s.skills['en-listen'].learned,day);assert.equal(s.skills['en-listen'].due,tomorrow);
});
test('every referenced offline audio clip is valid and within declared duration',()=>{
 global.window={};require('../en-audio-e0.js');require('../en-audio-e1.js');
 for(const l of D.skills)for(const q of l.variants){
 if(!q.audio)continue;
 const d=q.audio.stage==='E0'?window.CWEN_E0:window.CWEN_AUDIO;
 const clip=q.audio.kind==='sentence'?d.sentences.find(x=>x.id===q.audio.key):q.audio.stage==='E0'?d.letters.find(x=>x.letter===q.audio.key):d.words[q.audio.key];
 assert.ok(clip&&clip.start>=0&&clip.end>clip.start&&clip.end<=d.duration,q.id);
 }
});
test('unknown future schema or unreadable payload must not be overwritten',()=>{
 assert.equal(E.canWrite(null),true);
 assert.equal(E.canWrite(JSON.stringify(E.empty())),true);
 assert.equal(E.canWrite('{"v":2,"skills":{"future":{"x":1}}}'),false);
 assert.equal(E.canWrite('{broken'),false);
 assert.equal(E.canWrite('x'.repeat(61000)),false);
});
test('number composition includes actual concrete and symbolic transfer variants',()=>{
 const l=D.byId['ma-bond'];
 assert.ok(l.variants.some(x=>x.kind==='split'&&x.total===8&&x.left===5));
 assert.ok(l.variants.slice(2,7).some(x=>x.kind==='tiles'&&x.transfer&&x.display.includes('□')));
});
test('imported non-string start-level metadata cannot crash parsing',()=>{
 const st=E.load('{"v":1,"skills":{},"entry":{"ko":{"toString":0}},"daily":{"day":"2026-12-29","lastSubject":{"toString":0}}}');
 assert.deepEqual(st.entry,{});
 assert.equal(st.daily.lastSubject,'');
});
