const {test}=require('node:test'), assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const D=require('../curriculum-data.js'),A=require('../curriculum-art.js');
const root=path.join(__dirname,'..'),manifest=require('../docs/pickle-art-v23-manifest.json');
test('every newly illustrated English choice group is complete and maps exact semantic labels',()=>{
 for(const q of D.byId['en-listen'].variants.filter(v=>v.id.startsWith('listen-v21-'))){
  const images=A.choices('en-listen',q);
  assert.equal(images.length,q.options.length);
  assert.equal(new Set(images).size,images.length);
  assert.equal(images[q.options.indexOf(q.answer)],'en_'+q.audio.key);
 }
});
test('story cards preserve answer and choice order without showing result in the stimulus',()=>{
 for(const id of ['story-0','story-1']){
  const q=D.byId['play-story'].variants.find(x=>x.id===id);
  const mapped=A.tiles('play-story',q);
  assert.equal(mapped.length,3);assert.equal(new Set(mapped).size,3);
  assert.equal(A.tiles('ko-evidence',q),null);
  assert.deepEqual(A.tiles('play-story',{...q,options:[q.options[2],q.options[0],q.options[1]]}),[mapped[2],mapped[0],mapped[1]]);
 }
});
test('all sixteen actual assets are used and service-worker cached; reading is feedback-only',()=>{
 const ids=new Set();
 for(const l of D.skills)for(const q of l.variants){
   for(const a of [...(A.choices(l.id,q)||[]),...(A.tiles(l.id,q)||[]),...A.feedback(l.id,q)])if(A.path(a).includes('pickle-v23/'))ids.add(a);
   if(l.id==='ko-evidence'){assert.equal(A.display(l.id,q),null);assert.equal(A.choices(l.id,q),null);}
 }
 assert.equal(ids.size,manifest.items.length);
 for(const q of manifest.items){
  assert(ids.has(q.id),q.id);
  const file=fs.readFileSync(path.join(root,A.path(q.id)));
  assert.equal(require('crypto').createHash('sha256').update(file).digest('hex'),q.sha256);
  assert(fs.readFileSync(path.join(root,'sw.js'),'utf8').includes('./'+A.path(q.id)));
 }
});
