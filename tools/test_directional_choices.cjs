const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const box = {window:{}};
vm.createContext(box);
for(const f of ['math-units.js','math-engine.js']) vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),box);
const MA=box.window.CWM;
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const first=html.indexOf('  function cwqPickSlot(');
const last=html.indexOf('  /* 한 판 리듬 아크:',first);
assert(first>=0 && last>first);
vm.runInContext('var cwqRndFn = opts => opts.rng;\n'+html.slice(first,last),box);
const choices=q=>Array.from(q.choices);
const fixed=['왼쪽','오른쪽'];
test('directional comparison generation: physical sides stay fixed and answer matches dots',()=>{
  const seen=new Set();
  for(let d=1;d<=3;d++) for(let s=0;s<1000;s++){
    const q=MA.gen('m_compare10',d,s);
    const {left,right}=q.manip;
    const less=q.prompt.includes('더 적을까');
    const expected=(less?left<right:left>right)?'왼쪽':'오른쪽';
    assert.deepEqual(choices(q),fixed);
    assert.equal(q.answer,expected);
    seen.add(String(less)+expected);
  }
  assert.equal(seen.size,4);
});
test('round balancing never reorders physical directions; ordinary questions still balance',()=>{
  for(let s=0;s<100;s++){
    const qs=Array.from({length:12},(_,i)=>i%2?MA.gen('m_compare10',2,s*12+i):{answer:'A',choices:['A','B','C','D']});
    box.cwqBalanceSlots(qs,{rng:()=>0.75});
    for(const [i,q] of qs.entries()){
      if(i%2) assert.deepEqual(choices(q),fixed);
      else assert.equal(q.choices.filter(x=>x===q.answer).length,1);
    }
    assert(new Set(qs.filter((q,i)=>i%2===0).map(q=>q.choices.indexOf('A'))).size>1);
  }
});
