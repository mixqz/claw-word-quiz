const {test}=require('node:test'), assert=require('node:assert/strict');
const D=require('../curriculum-data.js'),E=require('../curriculum-engine.js');
const d='2027-01-02',l=D.byId['ma-ten'];
test('ten-frame model, guided and diverse independent variants use exact manipulation and tens/ones',()=>{
  assert.equal(l.variants[0].kind,'tenframe');
  assert.equal(l.variants[1].kind,'tenframe');
  const qs=l.variants.slice(2).filter(q=>q.kind==='tenframe');
  assert(qs.length>=12);
  assert(qs.some(q=>q.startCount+q.poolCount===10));
  for(const q of qs){
    assert(q.startCount>=1&&q.startCount<=9);
    assert(q.poolCount>=10-q.startCount&&q.poolCount<=9);
    assert.deepEqual(q.answer,[10-q.startCount,1,q.startCount+q.poolCount-10]);
    assert(!E.correct(q,String(q.startCount+q.poolCount)));
    assert(!E.correct(q,[0,q.answer[1],q.answer[2]]));
  }
});
function finish(s,mode='correct',day=d){
 while(s.session){
  const q=E.current(s);
  if(q.phase!=='model'){
   if(q.item.kind==='tenframe'&&q.phase!=='guided'&&mode==='help')s=E.hint(s);
   const result=q.item.kind==='tenframe'&&q.phase!=='guided'&&mode==='wrong'?String(q.item.startCount+q.item.poolCount):q.item.answer;
   s=E.answer(s,result,{audioReady:true});
  }
  s=E.next(s,day)
 }
 return s;
}
test('selection requires actual manipulation at independent transfer, not an old choice',()=>{
  for(let i=0;i<40;i++){
    const day=E.dayAdd(d,i),s=E.start(E.empty(),'ma-ten',day);
    assert.equal(l.variants[s.session.indices.at(-1)].kind,'tenframe');
    assert(finish(s,'correct',day).skills['ma-ten'].last.passed);
    assert(!finish(s,'wrong',day).skills['ma-ten'].last.passed);
    assert(!finish(s,'help',day).skills['ma-ten'].last.passed);
  }
});
test('delayed review uses different independently manipulable question',()=>{
 let s=finish(E.start(E.empty(),'ma-ten',d));
 const used=s.skills['ma-ten'].initial;
 const day=s.skills['ma-ten'].due;
 s=E.start(s,'ma-ten',day);
 assert.equal(s.session.mode,'review');
 assert.equal(l.variants[s.session.indices.at(-1)].kind,'tenframe');
 assert(s.session.indices.every(i=>!used.includes(l.variants[i].id)));
 s=finish(s,'correct',day);
 assert.equal(E.status(s,'ma-ten',day),'retained');
});
test('two evidence questions state the specific inference and cite an exact passage sentence',()=>{
 const a=D.byId['ko-evidence'].variants[2],b=D.byId['ko-evidence'].variants[4];
 assert.match(a.prompt,/씨앗이 자랐다는/);
 assert(a.options.every(s=>a.passage.includes(s)));
 assert.equal(a.answer,'며칠 뒤 작은 싹이 나왔어요.');
 assert.match(b.prompt,/행사에 가려면 어디/);
 assert.equal(b.answer,'강당');
 assert.notEqual(a.id,'evidence-2');assert.notEqual(b.id,'evidence-4');
});
