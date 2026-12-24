# 每個字在第幾秒：照拼音排好「聲母→韻母」的順序，用聲音的頻率分布對時間（聽寫的時間當參考）。→ vm.json {id:[[起,長,聲母類,韻母]…]}
import json,re,sys,os,numpy as np,soundfile as sf,librosa
from pypinyin import pinyin,Style
from opencc import OpenCC
SR=16000; N=512; HOP=160; W=np.hanning(N); fr=np.fft.rfftfreq(N,1/SR); BI=[(fr>=a)&(fr<b) for a,b in [(120,420),(420,720),(720,1150),(1150,1800),(1800,3000),(3000,4500),(4500,7600)]]
cc=OpenCC('t2s').convert
IN={**{x:'m' for x in('b','p','m')},'f':'f',**{x:'r' for x in('zh','ch','sh','r')},**{x:'s' for x in('z','c','s','j','q','x')},**{x:'d' for x in('d','t','n','l')},**{x:'g' for x in('g','k','h','')}}
ON={**{x:'S' for x in('z','c','s','zh','ch','sh','j','q','x','f')},**{x:'H' for x in('p','t','k','h')},**{x:'B' for x in('b','d','g')},**{x:'M' for x in('m','n','l','r')}}
FN={'a':'a','ai':'ai','ao':'ao','an':'an','ang':'an','o':'o','ou':'ou','ong':'un','e':'e','ei':'Ei','en':'en','eng':'en','er':'e','i':'i','ia':'ia','ie':'iE','iao':'iao','iou':'iou','ian':'iEn','in':'in','iang':'ian','ing':'in','iong':'vun','u':'u','ua':'ua','uo':'uo','uai':'uai','uei':'uEi','uan':'uan','uen':'uen','uang':'uan','ueng':'uen','v':'v','ve':'vE','van':'vEn','vn':'vn','z':'z'}
FX=sorted(FN)
def syl(t):   # 一句話 → [(字, 聲母, 韻母)]
    t=re.sub(r'\[[^\]]*\]','',t); t=re.sub(r'[^\u4e00-\u9fff]','',cc(t)); I=[p[0] for p in pinyin(t,style=Style.INITIALS,strict=True)]; F=[p[0] for p in pinyin(t,style=Style.FINALS,strict=True)]; o=[]
    for c,i,f in zip(t,I,F):
        if i in('y','w'): i=''
        f={'iu':'iou','ui':'uei','un':'uen','üe':'ve','ü':'v','üan':'van','ün':'vn','io':'o','n':'en','ng':'en','m':'en','ê':'e'}.get(f,f)
        if f=='i' and i in('zh','ch','sh','r','z','c','s'): f='z'
        if f not in FN: print('不認得的韻母',c,i,f); f='e'
        o.append((c,i,f))
    return o
def feats(f):
    y,sr=sf.read(f,dtype='float64'); y=librosa.resample(y,orig_sr=sr,target_sr=SR); y=np.pad(y,(N//2,N//2)); n=1+(len(y)-N)//HOP; P=np.abs(np.fft.rfft(np.stack([y[i*HOP:i*HOP+N]*W for i in range(n)]),axis=1))**2
    E=np.stack([P[:,m].sum(1) for m in BI],1)+1e-9; t=E.sum(1); L=10*np.log10(t); return np.c_[np.maximum(np.log10(E/t[:,None]),-4),np.maximum(L-np.percentile(L,97),-45)/12]
def chain(S_):   # 一句 → 狀態串 [(類, 第幾個字, 是不是韻母)]
    C=[('_',-1,0)]
    for j,(c,i,f) in enumerate(S_):
        if i in ON: C.append((ON[i],j,0))
        for v in FN[f]: C.append((v,j,1))
        C.append(('_',j,2))
    return C
def viterbi(X,S_,G,pri):
    C=chain(S_); T=len(X); M=[]                       # 每個狀態拆成幾小格＝最短長度
    for s,(v,j,k) in enumerate(C):
        for q in range({0:3 if v!='_' else 1,1:4 if v!='n' else 2,2:1}[k]): M.append((s,v,j,k,q))
    n=len(M); em={v:-.5*(((X-G[v][0])/G[v][1])**2).sum(1)-np.log(G[v][1]).sum() for v in {m[1] for m in M}}; B=np.stack([em[m[1]] for m in M],1)
    for i,m in enumerate(M):                          # 聽寫的時間當參考
        if m[3]==1 and pri and pri[m[2]] is not None: B[:,i]-=.5*np.maximum(0,np.abs(np.arange(T)*.01-pri[m[2]])-.12)**2/.0064*.25
    D=np.full(n,-1e18); D[0]=B[0,0]; fst=[i for i,m in enumerate(M) if m[4]==0]; back=np.zeros((T,n),np.int32); lst=[i for i in range(n) if i==n-1 or M[i+1][0]!=M[i][0]]
    skip={}                                           # 靜音可以跳過
    for i in range(n):
        if M[i][4]==0 and i>0:
            a=[i-1]
            if M[i-1][1]=='_' and i-2>=0: a.append(i-2)
            skip[i]=a
        elif i>0: skip[i]=[i-1]
    if M[0][1]=='_': st0=[0,1]
    D[:]=-1e18; D[0]=B[0,0]; D[1]=B[0,1] if n>1 else -1e18
    for t in range(1,T):
        E=D.copy(); K=np.arange(n)
        for i,a in skip.items():
            for p in a:
                if D[p]>E[i]+0: E[i]=D[p]; K[i]=p
        D=E+B[t]; back[t]=K
    e=n-1 if D[n-1]>=D[n-2] else n-2; P=[e]
    for t in range(T-1,0,-1): e=back[t][e]; P.append(e)
    P=P[::-1]; return [(M[p][1],M[p][2],M[p][3]) for p in P],float(max(D[n-1],D[n-2])/T)
def prior(x,h,S_,d):   # 聽寫到的字對回來，得到每個字大概的中間時間
    if not h or not h.get('詞'): return None
    W_=[]
    for s,e,t in h['詞']:
        t=re.sub('[^\u4e00-\u9fff]','',cc(t))
        for i,c in enumerate(t): W_.append((c,h['起']+s+(e-s)*(i+.5)/len(t)))
    A=[s[0] for s in S_]; B=[w[0] for w in W_]; from pypinyin import lazy_pinyin as lp; a,b=lp(''.join(A)),lp(''.join(B)); n,m=len(a),len(b)
    if not m or n!=len(A) or m!=len(B): return None
    Q=np.zeros((n+1,m+1)); Q[:,0]=range(n+1); Q[0]=range(m+1)
    for i in range(1,n+1):
        for j in range(1,m+1): Q[i,j]=min(Q[i-1,j]+1,Q[i,j-1]+1,Q[i-1,j-1]+(a[i-1]!=b[j-1])*1.2)
    r=[None]*n; i,j=n,m
    while i and j:
        if Q[i,j]==Q[i-1,j-1]+(a[i-1]!=b[j-1])*1.2:
            if a[i-1]==b[j-1]: r[i-1]=W_[j-1][1]
            i-=1; j-=1
        elif Q[i,j]==Q[i-1,j]+1: i-=1
        else: j-=1
    return r if sum(q is not None for q in r)>=n*.6 else None
def run(Q,H,it=4,log=print):   # Q=[(id,人,詞)]；每個人自己練一組聲音模型
    out={}; by={}
    for q in Q: by.setdefault(q[1],[]).append(q)
    for k,L in by.items():
        F={id:feats(f'pp/{id}.wav') for id,_,_ in L}; S_={id:syl(t) for id,_,t in L}; Pr={id:prior(None,H.get(id),S_[id],0) for id,_,_ in L}; tr=[q for q in L if Pr[q[0]] and all(p is not None for p in Pr[q[0]])]
        D={}                                          # 第一輪：聽寫時間附近的聲音拿來當每個音的樣子
        for id,_,_ in tr:
            X=F[id]
            for (c,i,f),p in zip(S_[id],Pr[id]):
                v=FN[f]; a=int(p*100)
                for o,w in zip(np.linspace(-5,6,len(v)) if len(v)>1 else [1],v):
                    for z in(-1,0,1):
                        if 0<=a+int(o)+z<len(X) and X[a+int(o)+z][-1]>-1.7: D.setdefault(w,[]).append(X[a+int(o)+z])
                if i in ON and 0<=a-9<len(X): D.setdefault(ON[i],[]).append(X[a-9])
            D.setdefault('_',[]).extend(X[X[:,-1]<-2.2][:20])
        al=np.concatenate([np.array(v) for v in D.values()]); g0=(al.mean(0),al.std(0)+.15)
        def G_(D):
            G={}
            for v in 'aoeEiuvznSHBM_':
                q=np.array(D.get(v,[])); n=len(q)
                if n<3: G[v]=g0 if v!='_' else (np.r_[g0[0][:-1],-3.2],np.r_[g0[1][:-1]*1.6,.7]); continue
                w=n/(n+12); m=q.mean(0)*w+g0[0]*(1-w); G[v]=(m,np.sqrt(q.var(0)*w+g0[1]**2*(1-w))+.12)
            return G
        G=G_(D)
        for r in range(it):
            D={}; sc=[]
            for id,_,_ in (tr if r<it-1 else L):
                if not S_[id]: continue
                P,s=viterbi(F[id],S_[id],G,Pr[id] if r<it-1 or Pr[id] else None); sc.append(s)
                if r<it-1:
                    for (v,j,q),x in zip(P,F[id]): D.setdefault(v,[]).append(x)
                else:
                    o=[]
                    for j,(c,i,f) in enumerate(S_[id]):
                        V=[t for t,p in enumerate(P) if p[1]==j and p[2]==1]; o.append([round(V[0]*.01,2),round((V[-1]-V[0]+1)*.01,2),IN[i],f])
                    out[id]=[round(s,2),o]
            if r<it-1: G=G_(D)
            log(f'{k} 第{r+1}輪 平均吻合 {np.mean(sc):.2f}',flush=True)
    return out
if __name__=='__main__':
    H=json.load(open('heard.json')); from pack import best,cand; from script import S
    ks=sys.argv[1].split(',') if len(sys.argv)>1 else list(S); Q=[]
    for k in ks:
        for x in S[k]:
            for id in ([c[0] for c in cand(x)] if x['c'] in('cry','hey','lg','hm') else [best(x)[0]]):   # 叫聲、笑聲兩次都可能用到
                if id and os.path.exists(f'pp/{id}.wav'): Q.append((id,k,x['sp']))
    R=run(Q,H); o=json.load(open('vm.json')) if os.path.exists('vm.json') else {}; o.update(R); json.dump(o,open('vm.json','w'),ensure_ascii=False); print(len(R),'段',len(o))
