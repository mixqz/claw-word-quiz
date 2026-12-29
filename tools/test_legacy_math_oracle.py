"""Re-run independent Phase A oracle for all original 26 units (78,000 cases)."""
import ast,json,math
from pathlib import Path
import quickjs
root=Path(__file__).resolve().parent.parent
tree=ast.parse((root/'tools/test_phase_a.py').read_text())
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('rnd_unit','expected_from_verify')]
ns={'math':math};exec(compile(ast.Module(body=nodes,type_ignores=[]),'legacy_oracle','exec'),ns)
expected=ns['expected_from_verify']
c=quickjs.Context();c.eval('var window={};')
for f in ('math-units.js','math-engine.js'):c.eval((root/f).read_text())
units=json.loads(c.eval('JSON.stringify(window.CWM_UNITS.units.slice(0,26))'))
count=0
for u in units:
 for difficulty in (1,2,3):
  qs=json.loads(c.eval('JSON.stringify(Array.from({length:1000},(_,i)=>window.CWM.gen('+json.dumps(u['id'])+','+str(difficulty)+',i+1)))'))
  for q in qs:
   answer=q['answer'];exp=expected(q)
   assert exp==answer,(u['id'],difficulty,q['seed'],q['prompt'],answer,exp)
   assert len(q['choices'])==len(set(map(str,q['choices']))) and q['choices'].count(answer)==1,q
   count+=1
assert count==78000,count
print(f'PASS {count:,} legacy math questions, 0 incorrect answers, no duplicate choices')
