import json,os,sys,urllib.request
S=[(r*9+2*c+r%2)//2 for r in range(8) for c in range(4)]
N={1<<i:chr(97+2*c+r%2)+str(r+1) for r in range(8) for c,i in enumerate(S[r*4:r*4+4])}
MASK=sum(1<<i for i in S)
CROWN={1:sum(1<<i for i in S[-4:]),-1:15}
DIR={1:(4,5),-1:(-4,-5)}
ALL=(4,5,-4,-5)
def sh(b,d):
 return b<<d if d>0 else b>>-d
def moves(b,w,k,s,leaf=False):
 empty=MASK^(b|w); out=[]
 def jump(p,b,w,k,path):
  nonlocal empty
  found=False
  for d in ALL if p&k else DIR[s]:
   mid=sh(p,d)&w; dest=sh(mid,d)&empty
   if dest:
    found=True
    bb=b^p^dest; ww=w^mid; kk=k&~(p|mid)
    king=bool(p&k); crown=bool(dest&CROWN[s])
    if king or crown: kk|=dest
    pp=path+(dest,)
    if crown and not king: out.append((bb,ww,kk,pp,1))
    else:
     prev=empty; empty=MASK^(bb|ww)
     jump(dest,bb,ww,kk,pp)
     empty=prev
  if not found and len(path)>1: out.append((b,w,k,path,1))
 starts=0
 for d in ALL:
  eligible=b if d in DIR[s] else b&k
  starts|=sh(sh(sh(eligible,d)&w,d)&empty,-2*d)
 while starts:
  p=starts&-starts; starts-=p
  jump(p,b,w,k,(p,))
 if out: return out
 for d in ALL:
  eligible=b if d in DIR[s] else b&k
  dest=sh(eligible,d)&empty
  if dest and leaf: return [None]
  while dest:
   q=dest&-dest; dest-=q; p=sh(q,-d)
   kk=k&~p
   if p&k or q&CROWN[s]: kk|=q
   out.append((b^p^q,w,kk,(p,q),0))
 return out
TABLE=[]
for side in (1,-1,0):
 weights={}
 for j,i in enumerate(S):
  r=j//4; x=2*(j%4)+r%2
  center=7-abs(2*x-7)-abs(2*r-7)
  advance=r if side==1 else 7-r
  weights[i]=(182+center*2) if not side else 100+advance*2+max(center,0)+(8 if advance==0 else 0)
 TABLE.append([[sum(weights.get(byte*8+bit,0) for bit in range(8) if n>>bit&1) for n in range(256)] for byte in range(5)])
def ps(b,t):
 return t[0][b&255]+t[1][b>>8&255]+t[2][b>>16&255]+t[3][b>>24&255]+t[4][b>>32]
def evaluate(b,w,k,s):
 a=ps(b&~k,TABLE[s==-1])+ps(b&k,TABLE[2])
 z=ps(w&~k,TABLE[s==1])+ps(w&k,TABLE[2])
 lead=a-z
 return lead+lead*(24-(b|w).bit_count())//80
class Limit(Exception): pass
TT={}; H={}; nodes=0; budget=16000
def search(b,w,k,s,q,left,depth,alpha,beta,ply):
 global nodes
 nodes+=1
 if nodes>budget: raise Limit
 if q>=40: return 0
 key=(b,w,k,s,q,min(left,64))
 old=TT.get(key); original=alpha
 if old and old[0]>=depth:
  value,flag=old[1:3]
  if flag==0 or flag==1 and value>=beta or flag==-1 and value<=alpha: return value
 mm=moves(b,w,k,s,depth<=0)
 if not mm: return -20000+ply
 if left<=0: return 0
 if mm[0] is None: return evaluate(b,w,k,s)
 best=-30000; bm=None
 hint=old[3] if old else None
 mm.sort(key=lambda m:(m[3]==hint,(w.bit_count()-m[1].bit_count())*100+bool((m[2]&m[3][-1]) and not(k&m[3][0]))*80+H.get((s,m[3]),0)),reverse=True)
 for bb,ww,kk,path,cap in mm:
  value=-search(ww,bb,kk,-s,0 if cap else q+1,left-1,depth-1,-beta,-alpha,ply+1)
  if value>best: best=value; bm=path
  if value>alpha: alpha=value
  if alpha>=beta:
   if not cap: H[s,path]=H.get((s,path),0)+max(depth,1)**2
   break
 TT[key]=(depth,best,1 if best>=beta else -1 if best<=original else 0,bm)
 return best
def choose(g):
 global nodes,TT,H
 legal=g['legal_moves']
 if len(legal)==1: return legal[0]
 text,turn,quiet=g['position'].split(); b=w=k=0
 for i,c in zip(S,text):
  p=1<<i
  if c in 'bB': b|=p
  if c in 'wW': w|=p
  if c in 'BW': k|=p
 s=1 if turn=='b' else -1
 if s==-1: b,w=w,b
 q=int(quiet); left=400-g['plies']
 TT={}; H={}; nodes=0
 answer=legal[0]
 for depth in range(1,40):
  try:
   search(b,w,k,s,q,left,depth,-30000,30000,0)
   path=TT[b,w,k,s,q,min(left,64)][3]
   candidate=''.join(N[p] for p in path)
   if candidate in legal: answer=candidate
  except Limit: break
 return answer
def post(route,data):
 req=urllib.request.Request(os.environ['MAKEFUN_ENV_URL']+route,json.dumps(data).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=120) as res: return json.load(res)
def main():
 while True:
  g=post('/game',{})
  if g['status']=='done':
   print(json.dumps(g),file=sys.stderr); return
  while g['status']=='your_move':
   g=post('/move',{'game':g['game'],'move':choose(g)})
if __name__=='__main__': main()
