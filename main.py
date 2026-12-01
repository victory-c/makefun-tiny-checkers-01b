import json,os,sys,urllib.request
S=[(r*9+2*c+r%2)//2 for r in range(8) for c in range(4)]
N={1<<i:chr(97+2*c+r%2)+str(r+1) for r in range(8) for c,i in enumerate(S[r*4:r*4+4])}
M=sum(1<<i for i in S)
C={1:sum(1<<i for i in S[-4:]),-1:15}
D={1:(4,5),-1:(-4,-5)}
A=(4,5,-4,-5)
def sh(b,d):
 return b<<d if d>0 else b>>-d
def moves(b,w,k,s,leaf=0):
 E=M^(b|w); out=[]
 def jump(p,b,w,k,path):
  nonlocal E
  found=0
  for d in A if p&k else D[s]:
   mid=sh(p,d)&w; dest=sh(mid,d)&E
   if dest:
    found=True
    bb=b^p^dest; ww=w^mid; kk=k&~(p|mid)
    king=bool(p&k); crown=bool(dest&C[s])
    if king or crown: kk|=dest
    pp=path+(dest,)
    if crown and not king: out.append((bb,ww,kk,pp,1))
    else:
     prev=E; E=M^(bb|ww)
     jump(dest,bb,ww,kk,pp)
     E=prev
  if not found and len(path)>1: out.append((b,w,k,path,1))
 starts=0
 for d in A:
  e=b if d in D[s] else b&k
  starts|=sh(sh(sh(e,d)&w,d)&E,-2*d)
 while starts:
  p=starts&-starts; starts-=p
  jump(p,b,w,k,(p,))
 if out: return out
 for d in A:
  e=b if d in D[s] else b&k
  dest=sh(e,d)&E
  if dest and leaf: return [None]
  while dest:
   q=dest&-dest; dest-=q; p=sh(q,-d)
   kk=k&~p
   if p&k or q&C[s]: kk|=q
   out.append((b^p^q,w,kk,(p,q),0))
 return out
T=[]
for side in (1,-1,0):
 V={}
 for j,i in enumerate(S):
  r=j//4; x=2*(j%4)+r%2
  c=7-abs(2*x-7)-abs(2*r-7)
  v=r if side==1 else 7-r
  V[i]=(182+c*2) if not side else 100+v*2+max(c,0)+(8 if v==0 else 0)
 T.append([[sum(V.get(byte*8+bit,0) for bit in range(8) if n>>bit&1) for n in range(256)] for byte in range(5)])
def ps(b,t):
 return t[0][b&255]+t[1][b>>8&255]+t[2][b>>16&255]+t[3][b>>24&255]+t[4][b>>32]
def evaluate(b,w,k,s):
 v=ps(b&~k,T[s==-1])+ps(b&k,T[2])-ps(w&~k,T[s==1])-ps(w&k,T[2])
 return v+v*(24-(b|w).bit_count())//80
class Limit(Exception): pass
TT={}; H={}; nodes=0; budget=16000; game=0; spent=0

def search(b,w,k,s,q,left,d,a,z,ply):
 global nodes
 nodes+=1
 if nodes>budget: raise Limit
 if q>=40: return 0
 key=(b,w,k,s,q,min(left,64))
 old=TT.get(key); a0=a
 if old and old[0]>=d:
  v,f=old[1:3]
  if f==0 or f==1 and v>=z or f==-1 and v<=a: return v
 mm=moves(b,w,k,s,d<=0)
 if not mm: return -20000+ply
 if left<=0: return 0
 if mm[0] is None: return evaluate(b,w,k,s)
 best=-30000; bm=None
 hint=old[3] if old else None
 mm.sort(key=lambda m:(m[3]==hint,(w.bit_count()-m[1].bit_count())*100+bool((m[2]&m[3][-1]) and not(k&m[3][0]))*80+H.get((s,m[3]),0)),reverse=True)
 for i,(bb,ww,kk,path,cap) in enumerate(mm):
  rd=d-1-(i>2 and d>3 and not cap)
  args=(ww,bb,kk,-s,0 if cap else q+1,left-1,rd)
  v=-search(*args,-a-1,-a,ply+1) if bm else -search(*args,-z,-a,ply+1)
  if rd<d-1 and v>a: args=(*args[:-1],d-1); v=-search(*args,-a-1,-a,ply+1)
  if bm and a<v<z: v=-search(*args,-z,-a,ply+1)
  if v>best: best=v; bm=path
  if v>a: a=v
  if a>=z:
   if not cap: H[s,path]=H.get((s,path),0)+max(d,1)**2
   break
 TT[key]=(d,best,1 if best>=z else -1 if best<=a0 else 0,bm)
 return best
def choose(g):
 global nodes,TT,H,budget,game,spent
 legal=g['legal_moves']
 if len(legal)==1: return legal[0]
 if g['game']!=game: game=g['game']; spent=0
 budget=min(24000,max(1500,(700000-spent)//18))
 text,turn,quiet=g['position'].split(); b=w=k=0
 for i,c in zip(S,text):
  p=1<<i
  if c in 'bB': b|=p
  if c in 'wW': w|=p
  if c in 'BW': k|=p
 s=1 if turn=='b' else -1
 if s==-1: b,w=w,b
 q=int(quiet); left=400-g['plies']
 TT={}; H={}; nodes=0; ans=legal[0]
 for d in range(1,40):
  try:
   search(b,w,k,s,q,left,d,-30000,30000,0)
   path=TT[b,w,k,s,q,min(left,64)][3]
   c=''.join(N[p] for p in path)
   if c in legal: ans=c
  except Limit: break
 spent+=nodes
 return ans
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
