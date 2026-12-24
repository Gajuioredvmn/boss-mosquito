# 逐句標表情：一小段（照標點切）一個。順序跟 script.py 的 say、mm 一樣
F={
('boss','say'):'''lect gloat|ask lect eye smug|huff lect lect smug|lect doze gloat|ask smug eye|sigh sigh lect gloat|ask mad gloat|huff smug gloat|mad lect smug|lect smug gloat|wow lect eye smug|sigh lect smug|gloat mad smug|smug lect mad|sigh lect eye|hype smug gloat|lect eye smug|ask lect gloat|ask smug gloat|lect eye gloat|smug lect gloat|huff lect smug|smug lect lect gloat|gloat sigh smug|lect tsk ask|lect diva gloat|gloat gos smug''',
('zz','say'):'''eye smug doze doze|doze smug ask|smug doze sigh|doze doze doze|smug ask doze|sigh doze gloat|tsk doze doze sigh|sigh doze gloat|doze ask eye|eye smug doze|gos gos smug|doze smug gloat|wow smug doze|sigh doze sigh|smug doze smug|ask smug doze|tsk eye doze|sigh doze ask|doze smug gloat|ask smug gloat|lect smug gloat|wow eye doze|sigh smug doze|doze smug doze|eye gos gloat|mad sigh doze''',
('loud','say'):'''hype hype mock hype|ask bark bark hype|ask bark smug hype gloat|ask wow smug hype|lau lau hype hype|wow go hype hype|hype go sing eek sigh|wow eye mad mad|ask smug bark|wow gos hype|hype wow smug|hype gloat go|gos gos hype|wow smug bark|wow gos hype go|hype ask gloat|diva hype diva|sigh ask bark diva|eye smug gloat|hype gloat hype|eek mock hype|wow lect sing|hype smug lau|ask snr mad|hype wow smug sigh|ask eek eek''',
('uncle','say'):'''bark bark smug|huff bark gloat|mad lect smug|smug eye gloat|huff smug diva|go lect gloat|gos smug gloat|eye gos gloat smug|mad sigh grum|bark ask gloat|go smug gloat|hype smug ask gloat|go sigh smug|eye nosy gloat|lect lect gloat|lect smug gloat|bark lect gloat|mad eye gos|huff grum gloat|lect smug gloat|wow smug gloat|diva ask gloat|nosy lect bark|wow gos gloat|ask bark smug|hype lect hype''',
('bus','say'):'''bark mad|bark lect gloat|sigh smug ow|huff lect gloat|eye nosy smug|huff lect gloat|bark eye mad mad|lect smug gloat|eye mad smug|gos huff smug|bark lect eek|go smug gloat|huff eye mad bark|eek bark sigh bark|huff bark gloat|huff mad wow|wow smug gos|lect eye gloat|huff bark mad|wow gloat mad|ask lect smug|eek smug gloat|nosy huff gloat|go hype gloat|lect lect mad|mad sigh huff''',
('sing','say'):'''hype smug sing sing|diva sing hype ask|diva gloat hype|wow gloat diva|smug diva gloat|ask smug sing|eek eye mad|diva gos smug|lect gloat lect gloat|sing sing sing eek|diva sigh snr|hype wow smug hype|eek sigh sing|diva sigh huff|gloat diva smug|wow smug gloat|ask diva hype|smug diva gloat|lect smug gloat|lect sing sing eek|hype wow wow sigh|lect diva hype|smug lect hype|huff lect diva|hype smug gloat|wow smug diva''',
('aunt','say'):'''ask gos smug|ask gos eye|huff lect gloat|ask nosy gloat|lect smug gloat|nosy sigh eye ask|gos nosy gloat|ask eye ask|ask smug lect eek|huff gos nosy|ask smug gos|eye huff ask|wow smug gloat|gos lau smug|ask eye ask|ask sigh huff ask|nosy nosy gloat|eye huff ask|nosy lect smug|nosy gloat smug|lect nosy gloat|gos smug gloat|lect eye huff|nosy gos gloat|smug eye gloat|nosy gos gloat|wow ask gloat''',
('boss','mm'):'''tsk sigh|huff smug|huff aside|lect gloat|aside|eye smug|aside ask|huff gloat|sigh eye|lau diva smug|lect gloat|sigh smug|lect huff|mad eye|eye tsk|gos mad|sigh sigh tsk|mad ask''',
('zz','mm'):'''sigh mad|doze gloat|doze smug doze|doze doze doze|doze gloat doze|tsk sigh|wow sigh|tsk doze|doze eye smug|sigh smug|ask sigh|smug doze|doze wow doze|mad eye|sigh doze|wow ask|gos doze|sigh doze''',
('loud','mm'):'''eye mock|eye lau|mock smug|lau ask mock|smug gloat|huff sigh|mock ask|tsk mock|mock ask|sigh gloat|gos ask|huff mock|lau gloat|hype mock|snr mock|smug gloat|hype hype lau|mock gloat''',
('uncle','mm'):'''lect smug|tsk gloat|grum|huff grum|diva smug|eye gloat|sigh grum|go smug|bark eek|eye gloat|mad ask|tsk grum|smug gloat|huff gloat|sigh sigh|mad eye|wow mad|gos huff smug''',
('bus','mm'):'''eye huff|huff gloat|smug diva|mad tsk|mad diva|huff ask|eye ask|wow sigh|eye gloat|mad huff|smug gloat|eye mad|tsk grum|sigh huff|huff sigh|lect gloat|gos gloat|eye mad''',
('sing','mm'):'''eye mad lect|huff smug|diva eek|eye mad|diva smug gloat|eye smug|wow smug|sigh huff|sing gloat|diva gloat|diva sigh|mad huff|lect ask|eye mad|sigh diva smug|gos gloat|lect lect diva sigh|sing diva''',
('aunt','mm'):'''wow huff|sigh gos|wow gos|wow tsk|eye ask|lect sigh|huff lect|sigh smug|gloat nosy|mad sigh|nosy gloat|huff gos|gos wow|gos wow gos|eye huff|wow tsk|tsk gloat|smug gloat'''}
NM=['lau','snr','sigh','yawn','sing','cough','tsk','ask','wow','mad','go','gloat','smug','eye','ow','eek','sad','aside','gos','grum','mock','lect','hype','bark','huff','diva','nosy','doze','oops','soft']
import re
parts=lambda t:[p for p in re.findall('（.）|[^，。！？（]+[，。！？—～]*',t.replace('|','')) if re.search('[\u4e00-\u9fff]',p)]
def table():
    from script import S
    T={}
    for (k,c),v in F.items():
        X=[x for x in S[k] if x['c']==c]; V=v.split('|'); assert len(X)==len(V),(k,c,len(X),len(V))
        for x,q in zip(X,V):
            q=q.split(); n=len(parts(x['t'])); assert all(z in NM for z in q),q
            if len(q)>n: print('多了',k,x['tag'],x['t'],q,n)
            T[k,x['tag']]=''.join(chr(97+NM.index(z)) if NM.index(z)<26 else 'ABCDEFGH'[NM.index(z)-26] for z in q)
    from script import SL      # 說溜嘴：三段各一種，段裡每一小段都一樣
    for k,(Q,_) in SL.items():
        for n,(a,b,c,z) in enumerate(Q,1): T[k,f'sl{n}']=''.join((chr(97+NM.index(e)) if NM.index(e)<26 else 'ABCDEFGH'[NM.index(e)-26])*len(parts(t)) for t,e in zip((a,b,c),z.split()))
    return T
if __name__=='__main__': t=table(); print(len(t),list(t.items())[:3])
