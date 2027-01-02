const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const D=require('../curriculum-data.js'),A=require('../curriculum-art.js');
const root=path.join(__dirname,'..');
const item=(l,id)=>D.byId[l].variants.find(v=>v.id===id);
const story=[
 ['seed_hole','seed_in','seed_water'],['draw_paper','draw_outline','draw_color'],['shoes_find','shoes_wear_fixed','shoes_exit'],
 ['library_borrow','library_read','library_return'],['juice_cup','juice_pour','juice_drink'],['gift_box','gift_wrap','gift_give'],
 ['rain_check','rain_umbrella','rain_walk'],['milk_buy','milk_home','milk_fridge'],['blocks_fetch','blocks_stack','blocks_done'],
 ['drawing_make','drawing_envelope','drawing_give']
];
const safety=['safety_crosswait','safety_ballhelp','safety_pool','safety_hot','safety_friend','safety_stranger','safety_wetstairs','safety_outlet','safety_helmet','safety_lostshop','safety_glass_fixed','safety_medicine'];
test('all ten new story groups match exact action text, in any display order',()=>{
  story.forEach((ids,i)=>{
    const q=item('play-story','story-'+(i+2)),mapped=A.tiles('play-story',q);
    assert.deepEqual(mapped,q.options.map(x=>ids[q.answer.indexOf(x)]),q.id);
    assert.deepEqual(A.tiles('play-story',{...q,options:[...q.options].reverse()}),[...mapped].reverse());
    assert.equal(A.tiles('play-story',{...q,options:[...q.options.slice(0,2),'unmapped']}),null);
    assert.equal(A.tiles('ko-reading',q),null);
  });
});
test('safety and reading new images are feedback-only, no visual clue before answer',()=>{
  for(let i=0;i<safety.length;i++){
    const q=item('play-safety',i<7?'safe-'+i:'safe-why-'+i);
    assert.ok(A.feedback('play-safety',q).includes(safety[i]),q.id);
    assert.equal(A.choices('play-safety',q),null); assert.equal(A.display('play-safety',q),null);
  }
  for(const [id,art] of [['read-5','read_gift'],['read-7','read_ginkgo'],['read-8','read_pencil']]){
    let q=item('ko-reading',id);
    assert.ok(A.feedback('ko-reading',q).includes(art),id);
    assert.equal(A.display('ko-reading',q),null);assert.equal(A.choices('ko-reading',q),null);
  }
});
test('four English groups use full pictures, exact labels and never single out an answer',()=>{
  for(const [l,id,asset] of [['en-sentence','sentence-s6','en_rat'],['en-sentence','sentence-s7','en_pig'],['en-sentence','sentence-s9','en_tin_cup'],['en-text-read','en-text-11','en_water']]){
    const q=item(l,id),m=A.choices(l,q);assert.equal(m?.length,q.options.length,id);
    assert.equal(new Set(m).size,m.length);assert.equal(m[q.options.indexOf(q.answer)],asset);
    assert.equal(A.choices(l,{...q,options:[...q.options.slice(0,2),'unmapped']}),null);
  }
  assert.equal(A.choices('en-sentence',item('en-sentence','sentence-s1')),null);
});
test('every approved asset is reachable, matches original hash and is cached; no held assets',()=>{
  const manifest=require('../docs/pickle-art-v24-manifest.json');
  assert.equal(manifest.items.length,47);
  const used=new Set();
  for(const l of D.skills)for(const q of l.variants)for(const a of [...(A.tiles(l.id,q)||[]),...(A.choices(l.id,q)||[]),...A.feedback(l.id,q)]){
    if(A.path(a).includes('pickle-v24/'))used.add(a);
  }
  assert.equal(used.size,47);
  const sw=fs.readFileSync(path.join(root,'sw.js'),'utf8');
  for(const q of manifest.items){
    assert.ok(used.has(q.id),q.id);assert.equal(q.accepted,true);
    assert.ok(!['shoes_wear','safety_glass'].includes(q.id));const b=fs.readFileSync(path.join(root,A.path(q.id)));
    assert.equal(crypto.createHash('sha256').update(b).digest('hex'),q.sha256);assert.equal(b.length,q.bytes);
    assert.ok(sw.includes('./'+A.path(q.id)),q.id);
  }
  assert.equal(fs.readdirSync(path.join(root,'assets/pickle-v24')).length,47);
});
