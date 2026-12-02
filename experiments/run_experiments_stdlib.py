"""Standard-library replication of LoRA algebra and cost calculations.
This is a toy linear-matrix experiment, NOT a pretrained LLM evaluation.
No external packages, models, network, credentials or API calls.
"""
from pathlib import Path
import random,math,json,sys
ROOT=Path(__file__).resolve().parent

def zeros(m,n):return [[0.0 for _ in range(n)] for _ in range(m)]
def transpose(a):return [list(row) for row in zip(*a)]
def mm(a,b):
 bt=transpose(b)
 return [[math.fsum(x*y for x,y in zip(row,col)) for col in bt] for row in a]
def add(a,b):return [[x+y for x,y in zip(ra,rb)] for ra,rb in zip(a,b)]
def sub(a,b):return [[x-y for x,y in zip(ra,rb)] for ra,rb in zip(a,b)]
def norm(a):return math.sqrt(math.fsum(x*x for row in a for x in row))
def step(a,g,lr):return [[x-lr*y for x,y in zip(ra,rg)] for ra,rg in zip(a,g)]

def low_rank():
 rng=random.Random(20261202);singular=[4.,2.,1.,.5,0.,0.,0.,0.]
 target=[[singular[i] if i==j else 0. for j in range(8)] for i in range(8)]
 base=[[rng.gauss(0,1) for _ in range(8)] for _ in range(8)]
 x=[[rng.gauss(0,1) for _ in range(8)] for _ in range(37)]
 records=[]
 for rank,init in [(1,'random_A_zero_B'),(2,'random_A_zero_B'),(4,'random_A_zero_B'),(4,'both_zero')]:
  a=[[rng.gauss(0,.1) for _ in range(8)] for _ in range(rank)] if init!='both_zero' else zeros(rank,8)
  b=zeros(8,rank)
  for _ in range(3000):
   err=sub(mm(b,a),target);ga=mm(transpose(b),err);gb=mm(err,transpose(a))
   a=step(a,ga,.05);b=step(b,gb,.05)
  update=mm(b,a);relative=norm(sub(update,target))/norm(target)
  expected=math.sqrt(sum(s*s for s in singular[rank:]))/norm(target)
  separate=add(mm(x,transpose(base)),mm(mm(x,transpose(a)),transpose(b)))
  merged=mm(x,transpose(add(base,update)))
  diff=max(abs(v) for row in sub(separate,merged) for v in row)
  assert all(math.isfinite(v) for row in update for v in row)
  assert abs(relative-(1. if init=='both_zero' else expected))<1e-8
  assert diff<1e-12
  records.append({'rank':rank,'init':init,'steps':3000,'relative_frobenius_error':relative,'best_possible_rank_error':expected,'merged_output_max_absolute_difference':diff})
 return {'seed':20261202,'matrix_shape':[8,8],'target':'diagonal matrix with singular values [4,2,1,0.5,0,0,0,0]','learning_rate':.05,'results':records,'limitations':'Exact matrix fitting, not language data; no generalization or full LLM speed/memory claims.'}

def cost():
 cache=[]
 for w in (1.25,2.):
  for n in (1,2,3,10):
   cached=w+(n-1)*.1
   cache.append({'write_factor':w,'read_factor':.1,'calls':n,'total':cached,'uncached':n,'savings_fraction':1-cached/n})
 return {'cache':cache,'minimum_steady_state_hit_rate':{'write1_25_read0_1':.25/(1.25-.1),'write2_read0_1':1/(2-.1)},'routing':{'hypothetical':True,'tasks':1000,'small_cost':.1,'large_cost':1.,'escalated':250,'accepted_correct':720,'escalated_correct':245,'routed_cost':1000*.1+250,'baseline_cost':1000.,'saving_fraction':1-(1000*.1+250)/1000,'routed_accuracy':(720+245)/1000,'baseline_accuracy':980/1000,'meets_98_percent_floor':(720+245)/1000>=.98}}

def memory():
 def kv(t,h):return 2*32*h*128*t*1*2
 return {'full_attention_hypothetical':True,'layers':32,'kv_heads':8,'head_dim':128,'bytes_per_element':2,'batch':1,'kv16384_GiB':kv(16384,8)/1024**3,'kv65536_GiB':kv(65536,8)/1024**3,'kv16384_heads32_GiB':kv(16384,32)/1024**3}

if __name__=='__main__':
 result={'python':sys.version.split()[0],'dependencies':'stdlib only','authoritative_for_report':True,'lora':low_rank(),'cost':cost(),'memory':memory()}
 with (ROOT/'numerical-results-stdlib.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
 print(json.dumps(result,ensure_ascii=False,indent=2))
