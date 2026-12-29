const {test} = require('node:test'), assert=require('node:assert/strict');
global.window=global; require('../math-units.js'); require('../math-engine.js');
test('two digit division always has correct nonnegative quotient and remainder',()=>{
 for(let d=1;d<=3;d++)for(let i=0;i<10000;i++){
  const q=CWM.genSkill('div_2d.quotient',d,i*7919+171),[a,b]=q.verify.args;
  const expected=q.verify.kind==='divrem'?Math.floor(a/b)+' … '+(a%b):a/b;
  assert.equal(q.answer,expected,q.prompt);
  assert.ok(q.choices.filter(x=>String(x)===String(expected)).length===1,q.prompt);
  if(q.verify.kind==='divrem')assert.ok(q.choices.every(x=>!String(x).includes(' … -')),q.prompt);
 }
});
test('question skill describes actual hundred carry at all difficulties',()=>{
 for(let d=1;d<=3;d++)for(let i=0;i<200;i++){
  const q=CWM.genSkill('add2_carry.to_hundred',d,i*103+11);
  assert.ok(q.verify.args[0]+q.verify.args[1]>=100,q.prompt);
 }
});
test('question skill describes actual partial product or carry at all difficulties',()=>{
 for(let d=1;d<=3;d++)for(let i=0;i<200;i++)for(const tag of ['carry','partial']){
  const q=CWM.genSkill('mul_2d1d.'+tag,d,i*103+11),[x,y]=q.verify.args;
  assert.equal((x%10)*y>=10,tag==='carry',q.prompt);
 }
});
test('multiplication by one does not explain using zero rule',()=>{
 for(let i=0;i<200;i++){
  const q=CWM.genSkill('mul.01',1,i*103+11);
  if(q.verify.args[0]===1)assert.match(q.explain.steps[0],/1/);
 }
});
test('new non-arithmetic units have unique answers and independent verification',()=>{
 const ids=['m_clock_hour','m_clock_half','m_clock_elapsed','m_length_ruler','m_length_add','m_money','m_pattern_number','m_data_bar'];
 for(const id of ids)for(let d=1;d<=3;d++)for(let i=0;i<1000;i++){
  const q=CWM.gen(id,d,i*7919+73);
  const a=q.verify.args;let expected;
  switch(q.verify.kind){
   case 'clockread':expected=a[0]+'시'+(a[1]?' '+a[1]+'분':'');break;
   case 'elapsed':expected=(a[1]-a[0]+720)%720;break;
   case 'length':expected=a[1]-a[0];break;
   case 'add':expected=a[0]+a[1];break;
   case 'money':expected=a.reduce((s,x)=>s+x[0]*x[1],0);break;
   case 'patternnext':expected=a[a.length-1]+(a[1]-a[0]);break;
   case 'chart':expected=a[0][a[1]];break;
   default:throw new Error(q.verify.kind);
  }
  assert.equal(q.answer,expected,q.prompt);
  assert.equal(q.choices.filter(v=>v===expected).length,1,q.prompt);
  if(q.manip)assert.match(CWM.svgOf(q.manip),/<svg/);
 }
});
