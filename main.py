import os,json,urllib.request as u
U=os.environ['MAKEFUN_ENV_URL']
def P(p,d):
 q=u.Request(U+p,data=json.dumps(d).encode(),headers={'Content-Type':'application/json'})
 with u.urlopen(q) as r:return json.load(r)
D=[(1,-1),(1,1),(-1,-1),(-1,1)]
NB=[];JM=[]
for i in range(32):
 r,f=i//4,2*(i%4)+(i//4&1);t=[]
 for dr,df in D:
  a,b=r+dr,f+df
  t.append(a*4+b//2 if 0<=a<8 and 0<=b<8 else -1)
 NB.append(t)
for i in range(32):
 JM.append([(NB[i][d],NB[NB[i][d]][d] if NB[i][d]>=0 else -1) for d in range(4)])
AD=[0,0,2,4,7,11,16,0]
PS=[];KS=[]
for i in range(32):
 r,f=i//4,2*(i%4)+(i//4&1)
 PS.append(AD[r]+(3 if 2<=r<=5 and 2<=f<=5 else 0)-(1 if f in(0,7) else 0)+(8 if r==0 and f in(2,6) else 4 if r==0 and f==4 else 0))
 KS.append(3*(min(f,7-f)+min(r,7-r))-6)
def caps(b,s,i,p,path,taken,out):
 for d in range(4) if abs(p)==2 else (0,1) if s>0 else (2,3):
  m,l=JM[i][d]
  if m>=0 and b[m]*s<0 and l>=0 and b[l]==0:
   q=b[m];b[m]=0;b[i]=0;b[l]=p
   if abs(p)==1 and l//4==(7 if s>0 else 0):out.append((path+[l],taken+[m]))
   else:
    n=len(out);caps(b,s,l,p,path+[l],taken+[m],out)
    if len(out)==n:out.append((path+[l],taken+[m]))
   b[l]=0;b[m]=q;b[i]=p
def gen(b,s):
 out=[]
 for i,p in enumerate(b):
  if p*s>0:caps(b,s,i,p,[i],[],out)
 if out:return out
 for i,p in enumerate(b):
  if p*s>0:
   for d in range(4) if abs(p)==2 else (0,1) if s>0 else (2,3):
    l=NB[i][d]
    if l>=0 and b[l]==0:out.append(([i,l],[]))
 return out
def appl(b,m):
 c=b[:];p=c[m[0][0]];c[m[0][0]]=0
 for x in m[1]:c[x]=0
 l=m[0][-1]
 c[l]=2*(1 if p>0 else -1) if abs(p)==1 and l//4==(7 if p>0 else 0) else p
 return c
def ev(b):
 t=0;m=0;n=0
 for i,p in enumerate(b):
  if p==1:t+=100+PS[i];m+=100;n+=1
  elif p==2:t+=300+KS[i];m+=300;n+=1
  elif p==-1:t-=100+PS[31-i];m-=100;n+=1
  elif p==-2:t-=300+KS[31-i];m-=300;n+=1
 return t+int(m*(24-n)/96)
N=0;BUD=24000;T={}
class X(Exception):pass
def key(m,b,s):
 v=sum(300 if abs(b[x])==2 else 100 for x in m[1])
 if abs(b[m[0][0]])==1 and m[0][-1]//4==(7 if s>0 else 0):v+=50
 return -v
def neg(b,s,d,a,be):
 global N;N+=1
 if N>BUD:raise X
 k=(tuple(b),s);e=T.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==-1 and e[1]<=a:return e[1]
 ms=gen(b,s)
 if not ms:return-9999
 if d<=0:
  ms=[m for m in ms if m[1]]
  if not ms:return ev(b)*s
 if d>0 and len(ms)>2:ms.sort(key=lambda m:key(m,b,s))
 if e and e[3] in ms:ms.remove(e[3]);ms.insert(0,e[3])
 v=-99999;bm=None;a0=a
 for m in ms:
  z=-neg(appl(b,m),-s,d-1,-be,-a)
  if z>v:v=z;bm=m
  if v>a:a=v
  if a>=be:break
 T[k]=(d,v,1 if v>=be else -1 if v<=a0 else 0,bm)
 return v
def nm(x):return chr(97+2*(x%4)+(x//4&1))+str(x//4+1)
def choose(b,s,legal):
 global N;N=0;T.clear()
 ms=gen(b,s);ms.sort(key=lambda m:key(m,b,s))
 best=ms[0]
 try:
  for d in range(1,13):
   a=-99999;bm=None
   for m in ms:
    z=-neg(appl(b,m),-s,d-1,-99999,-a)
    if z>a:a=z;bm=m
   if bm is None:break
   best=bm;ms.remove(bm);ms.insert(0,bm)
 except X:pass
 w=''.join(nm(x) for x in best[0])
 return w if w in legal else legal[0]
def main():
 V={'b':1,'B':2,'w':-1,'W':-2,'.':0}
 while 1:
  g=P('/game',{})
  if g.get('status')=='done':return
  if g.get('status')!='your_move':continue
  p=g['position'].split()
  b=[V[c] for c in p[0]];s=1 if p[1]=='b' else -1
  legal=g['legal_moves']
  m=legal[0] if len(legal)==1 else choose(b,s,legal)
  P('/move',{'game':g['game'],'move':m})
main()
