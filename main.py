import json,os,random,urllib.request as u
U=os.environ.get("MAKEFUN_ENV_URL") or os._exit(2)
LM=[3e4]
MATE=10**5
XY=[(x,y)for y in range(8)for x in range(8)if(x+y)%2==0]
IX={v:i for i,v in enumerate(XY)}
NB=[];M2=[-1]*1024
for i,(x,y)in enumerate(XY):
 q=[]
 for dx,dy in((-1,1),(1,1),(-1,-1),(1,-1)):
  q+=[(IX.get((x+dx,y+dy),-1),IX.get((x+2*dx,y+2*dy),-1))]
  t=q[-1][1]
  if t>=0:M2[i*32+t]=IX[x+dx,y+dy]
 NB+=[q]
R=random.Random(99);Z=[[R.getrandbits(64)for _ in range(5)]for _ in range(32)];ZS=R.getrandbits(64)
T=[[],[],[0]*32,[],[]]
for x,y in XY:
 c=6-abs(3-x)-abs(3-y);T[3]+=[100+5*y+c+(8 if y==0 else 0)];T[4]+=[140+c*2];T[1]+=[-(100+5*(7-y)+c+(8 if y==7 else 0))];T[0]+=[-(140+c*2)]
MT=[-140,-100,0,100,140]
DS={1:(0,1),-1:(2,3),2:range(4),-2:range(4)}
TT={};ND=[0];K=[[0,0]for _ in range(128)]
def gen(b,s):
 o=[];w=[]
 def rec(i,p,path,ds):
  g=0
  for d in ds:
   v,t=NB[i][d]
   if v>=0 and t>=0 and b[v]*p<0 and b[t]==0:
    g=1;q=b[v];cr=p*p==1 and XY[t][1]==(7 if p>0 else 0)
    b[i]=b[v]=0;b[t]=2*s if cr else p
    if cr:o.append(tuple(path+[t]))
    else:rec(t,b[t],path+[t],ds)
    b[t]=0;b[i]=p;b[v]=q
  if not g and len(path)>1:o.append(tuple(path))
 for i,p in enumerate(b):
  if p*s<=0:continue
  ds=DS[p]
  jp=0
  for d in ds:
   v,t=NB[i][d]
   if v>=0 and t>=0 and b[v]*p<0 and b[t]==0:jp=1
   elif v>=0 and b[v]==0:w.append((i,v))
  if jp:rec(i,p,[i],ds)
 return o or w
def do(b,m,h):
 p0=b[m[0]];p=p0;h^=Z[m[0]][p0+2];cp=[]
 for a,t in zip(m,m[1:]):
  v=M2[a*32+t]
  if v>=0:cp.append((v,b[v]));h^=Z[v][b[v]+2];b[v]=0
  b[a]=0
  if p*p==1 and XY[t][1]==(7 if p>0 else 0):p=2 if p>0 else-2
  b[t]=p
 return p0,cp,h^Z[m[-1]][p+2]^ZS
def undo(b,m,p0,cp):
 b[m[-1]]=0
 for v,q in cp:b[v]=q
 b[m[0]]=p0
def ev(b,s):
 z=0;mt=0;n=0
 for i,p in enumerate(b):
  if p:z+=T[p+2][i];mt+=MT[p+2];n+=1
 z+=mt*(24-n)//64
 return z*s+3
class Bud(Exception):pass
def order(ms,b,tt,pl):
 def rk(m):
  v=0
  if M2[m[0]*32+m[1]]>=0:
   for a,t in zip(m,m[1:]):v+=140 if abs(b[M2[a*32+t]])==2 else 100
  p=b[m[0]];cr=p*p==1 and XY[m[-1]][1]==(7 if p>0 else 0)
  return(m==tt,v,cr,m==K[pl][0]or m==K[pl][1])
 ms.sort(key=rk,reverse=True)
 return ms
def srch(b,s,d,a,be,ply,h,nc):
 ND[0]+=1
 if ND[0]>LM[0]:raise Bud()
 if nc>=40:return 0
 ms=gen(b,s)
 if not ms:return-MATE+ply
 if d<=0:
  cs=[m for m in ms if M2[m[0]*32+m[1]]>=0]
  if not cs:return ev(b,s)
  ms=cs
 e=TT.get(h)if d>0 else None
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1:a=max(a,e[1])
  else:be=min(be,e[1])
  if a>=be:return e[1]
 tt=e[3]if e else None;a0=a;best=-MATE;bm=None
 for m in order(ms,b,tt,ply)if len(ms)>1 else ms:
  p0,cp,h2=do(b,m,h);c=M2[m[0]*32+m[1]]>=0
  try:v=-srch(b,-s,d-1,-be,-a,ply+1,h2,0 if c else nc+1)
  finally:undo(b,m,p0,cp)
  if v>best:best,bm=v,m
  if v>a:a=v
  if a>=be:
   if not c:K[ply]=[m,K[ply][0]]
   break
 if d>0:TT[h]=(d,best,2 if best<=a0 else 1 if best>=be else 0,bm)
 return best
def post(p,da):
 with u.urlopen(u.Request(U+p,data=json.dumps(da).encode()))as x:return json.loads(x.read())
def main():
 while True:
  d=post("/game",{})
  if d.get("status")=="done":return
  g=d.get("game");pos=d.get("position","");lg=d.get("legal_moves")or[]
  if not lg:post("/resign",{"game":g});continue
  pp=pos.split();b=[{"b":1,"B":2,"w":-1,"W":-2}.get(c,0)for c in pp[0]]
  s=1 if pp[1]=="b" else-1;hm=int(pp[2])
  ms=[tuple(IX[ord(m[i])-97,int(m[i+1])-1]for i in range(0,len(m),2))for m in lg]
  best=ms[0];h=0
  for i,p in enumerate(b):
   if p:h^=Z[i][p+2]
  if s>0:h^=ZS
  if len(TT)>4e5:TT.clear()
  LM[0]=2.5e4 if g<9 else 1.7e4 if g<17 else 1e4
  ND[0]=0;dep=1
  while dep<64:
   try:
    a=-MATE;bv=-MATE;bm=None
    e=TT.get(h);tt=e[3]if e else None
    for m in order(ms,b,tt,1)if len(ms)>1 else ms:
     p0,cp,h2=do(b,m,h);c=M2[m[0]*32+m[1]]>=0
     try:v=-srch(b,-s,dep-1,-MATE,-a,1,h2,0 if c else hm+1)
     finally:undo(b,m,p0,cp)
     if v>bv:bv,bm=v,m
     if v>a:a=v
    if bm:best=bm
    dep+=1
   except Exception:break
  post("/move",{"game":g,"move":"".join(chr(97+XY[i][0])+str(XY[i][1]+1)for i in best)})
try:main()
except:os._exit(0)
