"""測試配音配對、跨場記憶、戰況、挑釁手勢、結算和架擋。執行 python tools/check_taunts.py。"""
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://localhost/"


def serve(route):
    # 在測試頁停住主迴圈，逐步推進演出，正式版不用公開內部狀態。
    path = route.request.url.removeprefix(ORIGIN)
    if not path:
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        html = html.replace("requestAnimationFrame(loop)", "void 0")
        html = html.replace("window.__t={sel", "window.__t={check:()=>{"+CHECK+"},sel")
        route.fulfill(body=html, content_type="text/html")
    elif path.startswith("v/"):
        route.fulfill(path=ROOT / path)
    elif path.endswith("/three.min.js"):
        route.continue_()
    else:
        route.abort()


CHECK = """
const verify=(yes,msg)=>{if(!yes)throw Error(CH.k+' '+msg)};
const again=()=>{
 const form=CH.k==='top2';
 __t.reset();
 if(form)__t.form2();
 Object.assign(S,{ht:0,at:12,bT:12,qT:12,wait:12,pn:12,sn:12});
 beatNo=42;
};
const hit=(zone,f=.4)=>{
 const p={zone};comeback.total++;stageHit(p,f);return p;
};
const lines=taunts[cur],pack=VB[cur][11],heard=new Set();
verify(vAll().includes(tauntURL)&&vAll().includes('v/'+VV+'/'+cur+'11.mp3'),'offline');
for(const e of Object.values(lines).flat().flatMap(e=>e.short?[e,e.short]:[e])){
 speak(e);
 verify(vo.s.buffer===pack&&vo.e===e&&vo===talk.v&&vo.o+e[2]<pack.duration,'audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length,'face');
}
for(let i=0;i<3;i++){
 again();
 const e=boastLine();
 verify(e&&!heard.has(e.take),'boast rotation');
 heard.add(e.take);
 speak(e,.3,0,{c:'s'});
 const voice=vo;
 for(let n=0;n<2;n++){
  const c=HC(),m=__t.spawn('n',{sp:2,x:{st:'suck',fat:.15}});
  doSlap([m.id],1,0,c.x,c.y,1);
 }
 const p=comeback.queue;
 verify(vo===voice&&p.flip===e.take&&S.n.ok===2,'flurry');
 verify(!stageReply(p,.1),'short gap');
 const short=lines.flip[e.take].short;
 if(short)verify(stageReply(p,short[2]+.01)===short,'punchline');
 vStop();talk=null;p.due=0;replyTick();
 verify(vo?.e===lines.flip[e.take]&&vo.s.buffer===pack&&!comeback.queue,'answer');
 verify(hit('low').flip==null,'one reply only');
}
again();
const plus=banter[cur],plusBuffer=VB[cur][12];
verify(vAll().includes(banterURL)&&vAll().includes('v/'+VV+'/'+cur+'12.mp3'),'offline banter');
for(const e of Object.values(plus).flat().flatMap(e=>e.short?[e,e.short]:[e])){
 speak(e);
 verify(e.banter&&vo===talk.v&&vo.s.buffer===VB[cur][12]&&vo.o+e[2]<vo.s.buffer.duration,'banter audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length,'banter face');
}
again();
hit('left',1);hit('left',1);hit('right',0);hit('right',0);hit('right',0);
endQuips(false);again();
verify(comeback.bits.zone==='right'&&JSON.parse(localStorage.bmReplies)[cur].zone==='right','memory');
const initial=JSON.stringify(S);
banterTick(comeback.bits);
verify(comeback.bits.pose.kind==='guard'&&comeback.bits.pose.side===1,'opening');
verify(JSON.stringify(S)===initial,'guard changes play');
delete VB[cur][12];
verify(!banterCue(9),'unloaded');
VB[cur][12]=plusBuffer;
const hc=HC(),m=__t.spawn('n',{sp:2,x:{st:'suck',fat:.35}});
doSlap([m.id],1,0,hc.x,hc.y,1);
verify(S.n.ok===1&&S.hp>0&&!comeback.bits.pose,'guard blocks hit');
again();hit('left');verify(banterCue(8)?.kind!=='same','other side');
hit('right');verify(banterCue(8)===plus.same[0],'same side');
for(const i of [0,1]){
 again();
 speak(plus.bait[i],.3,0,{c:'s'});
 hit('left');hit('low');
 verify(banterCue(9)?.kind!=='echo','unfinished');
 vStop();
 verify(!comeback.bits.pair,'cancelled');
 again();
 speak(plus.bait[i],.3,0,{c:'s'});
 vo.s.onended();talk=null;
 hit('left');
 verify(banterCue(9)?.kind!=='echo','too early');
 hit('low');
 verify(!banterCue(.01)&&banterCue(9)===plus.echo[i],'paired');
 const short=plus.echo[i].short;
 if(short)verify(banterCue(short[2]+.01)===short,'short answer');
 speak(banterCue(9),.3,0,{c:'retort'});
 verify(!comeback.bits.pair&&!banterCue(9),'one answer');
}
again();
kEv('none');verify(!comeback.bits.due.miss,'one miss');
kEv('miss');verify(banterCue(6)===plus.miss[0],'two misses');
kEv('hit');verify(!banterCue(6),'reset misses');
kEv('miss');kEv('none');
S.st='whiff';S.tm=.5;S.prov=1;
whiffVoice();
verify(vo?.e===plus.miss[0],'miss playback');
again();
kEv('dodge',0);verify(!perfectLine(6),'ordinary');
kEv('dodge',1);verify(perfectLine(6)===plus.perfect[0],'perfect');
kEv('hurt');castReset(true);S.hp=100;S.n.ok=1;S.bowl=3;
verify(!performanceWin(),'damage across forms');
for(const bowl of [1,3]){
 again();S.bowl=bowl;S.hp=100;S.n.ok=1;S.over='win';mode='fin';
 const kind=bowl===1?'comeback':'clean';
 fin();
 verify($('e').querySelector('.quip')?.textContent===plus[kind][0][0],kind);
}
again();S.combo=3;hit('high');
verify(banterCue(6)===plus.run[0],'combo');
for(const kind of ['guard','roll','clap','tap','rub','habit']){
 startGesture(comeback.bits,kind);
 T+=.52;const raw=JSON.stringify(S);
 verify(currentGesture()?.kind===kind&&banterBody(),'motion '+kind);
 restoreCast();
 verify(JSON.stringify(S)===raw&&!FB.habitProp?.visible,'restore');
 S.st='wind';verify(!currentGesture(),'yield');S.st='talk';
}
again();
const show=heckle[cur],bundle=VB[cur][13];
verify(vAll().includes(heckleURL)&&vAll().includes('v/'+VV+'/'+cur+'13.mp3'),'offline acting');
for(const e of Object.values(show).flat()){
 speak(e,.2,0,{c:'retort'});
 verify(vo===talk.v&&vo.s.buffer===bundle&&vo.o+e[2]<bundle.duration,'acting audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length,'acting face');
}
for(const i of [0,1]){
 for(const interrupt of [false,true]){
  again();
  speak(show.lead[i],.3,0,{c:'s'});
  const voice=vo;
  if(interrupt){
   const c=HC(),m=__t.spawn('n',{sp:2,x:{st:'suck',fat:.15}});
   doSlap([m.id],1,0,c.x,c.y,1);
   verify(vo===voice&&comeback.show.cue?.hit,'wait for pivot');
  }
  voice.s.onended();talk=null;
  comeback.show.cue.end=replyTime()-.65;
  showTick();
  verify(!comeback.show.cue&&vo?.e===show[interrupt?'pivot':'finish'][i],'paired ending');
 }
}
again();speak(show.lead[0],.2,0,{c:'s'});vStop();verify(!comeback.show.cue,'cancelled lead');
again();speak(show.lead[1],.2,0,{c:'s'});S.st='wind';showTick();verify(!comeback.show.cue,'attack priority');
again();
comeback.show.recent=[jokeMask(['加班'])];
const topics=spacePhrases([['明天要打卡'],['換成獎金']]);
verify(topics.length===1&&topics[0][0]==='換成獎金','joke spacing');
const fed=__t.spawn('n',{sp:2,x:{st:'suck',fat:.6,free:true}});
showTick();verify(!comeback.show.watched,'reward');
fed.free=false;fed.k='b';showTick();verify(!comeback.show.watched,'bee');
fed.k='n';showTick();T+=.15;showTick();
verify(comeback.show.watched?.id===fed.id&&show.feed.includes(vo?.e),'watch');
const once=vo;once.s.onended();talk=null;showTick();verify(!vo,'one comment');
again();
const act=comeback.bits,raw=JSON.stringify(S);
comeback.show.slip={until:T+1,rare:true};
banterTick(act);T+=.47;
verify(currentGesture()?.kind==='outtake'&&banterBody(),'outtake');restoreCast();
verify(raw===JSON.stringify(S)&&!FB.habitProp?.visible&&!FB.paper?.visible&&!FB.tuft?.visible&&!FB.monocle?.visible,'restore outtake');
__t.spawn('n',{sp:2,x:{st:'land'}});banterTick(act);
verify(!currentGesture(),'move away');
for(const [i,score] of [{ok:6,bad:1},{ok:4,max:3,bad:6},{pf:2},{bad:5}].entries()){
 again();Object.assign(S.n,score);prepareReview(true);
 verify(comeback.show.review?.e===show.review[i]&&reviewMarkup().includes(show.review[i][0]),'score '+i);
}
again();
delete VB[cur][13];
verify(!tryLead(10)&&!feedLine(10),'no audio yet');
VB[cur][13]=bundle;
again();
const extra=scorn[cur],audio14=VB[cur][14];
verify(vAll().includes(scornURL)&&vAll().includes('v/'+VV+'/'+cur+'14.mp3'),'offline scorn');
for(const e of Object.values(extra).flat()){
 speak(e,.2,0,{c:'s'});
 verify(e.scorn&&vo===talk.v&&vo.s.buffer===audio14&&vo.o+e[2]<audio14.duration,'scorn audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length===e.f.length,'scorn face');
}
again();
const pace=comeback.show.timing;
for(const m of [{k:'b'},{k:'K'},{free:true},{st:'sham'}])
 banterEvent('hit',[{k:'n',st:'suck',fat:.98,...m}]);
verify(comeback.show.timing===pace,'bonus ignored');
const beforeTime=nextSlap(),normal={k:'n',st:'suck',fat:.97};
banterEvent('hit',[normal]);
verify(nextSlap()>beforeTime&&quips[cur].timing===comeback.show.timing,'adapt timing');
const slow=nextSlap();banterEvent('hit',[{...normal,fat:.01}]);
verify(nextSlap()<slow,'fast timing');
const unseen=JSON.stringify(S);
for(const kind of ['sneer','crack']){
 startGesture(comeback.bits,kind);T+=.5;
 verify(banterBody()&&scornFace(MX.slice()),'pose '+kind);
 restoreCast();
 verify(![FB.jeer,FB.banknote,FB.habitProp,FB.beckon].some(o=>o?.visible),'prop residue');
 S.st='wind';verify(!currentGesture(),'urgent');S.st='talk';
}
verify(JSON.stringify(S)===unseen,'scorn changes play');
quips[cur].plain=3;
const pose=photoTake();
quips[cur].plain=3;
verify(pose&&photoTake()!==pose,'rare photo rotation');
delete VB[cur][14];
verify(!scornLine('sorry',12),'scorn still loading');
VB[cur][14]=audio14;
again();
const pack15=VB[cur][15],bitsBook=antics[cur];
verify(vAll().includes(anticsURL)&&vAll().includes('v/'+VV+'/'+cur+'15.mp3'),'offline antics');
for(const e of Object.values(bitsBook).flat()){
 speak(e,.2,0,{c:'s'});
 verify(e.antics&&vo===talk.v&&vo.s.buffer===pack15&&vo.o+e[2]<pack15.duration,'antics audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length===e.f.length,'antics face');
}
quips[cur].result='lose';again();
verify(!comeback.bits.bit.rematch,'player lost');
quips[cur].result='win';quips[cur].acts=[];again();
const opening=comeback.bits;
verify(opening.bit.rematch,'player won');
S.t=.35;S.wait=1;opening.opened=true;
rematchBit(opening);
verify(opening.pose?.kind==='haunt'&&bitsBook.haunt.includes(vo?.e),'last win');
quips[cur].result='lose';again();
const bits=comeback.bits,props=()=>[FB.gainProp,FB.hauntProp,FB.idleProp].some(o=>o?.visible);
const state=JSON.stringify(S);
for(const kind of ['gain','haunt','idle','bluff','daze']){
 startGesture(bits,kind);T+=.51;
 verify(banterBody()&&anticsFace(MX.slice()),'acting '+kind);
 if(kind==='gain')verify(FB.gainProp.visible,'missing prop');
 restoreCast();
 verify(!props(),'leftover props');
 S.st='wind';verify(!currentGesture(),'move clear');S.st='talk';
}
verify(JSON.stringify(S)===state,'changed game');
bits.pose=null;S.t=3;S.wait=.1;T+=3;
verify(idleBit(bits),'idle');
banterEvent('none');
verify(!bits.pose&&bits.bit.caught>T&&!idleBit(bits),'caught');
bits.bit.caught=0;startGesture(bits,'idle');
banterHit({zone:'left'});
verify(bits.bit.caught>T&&!bits.pose&&bits.bit.hit==='gain','ordinary slap catches idle');
bits.bit.hit=null;bits.bit.shown.add('gain');S.hp=16;
hitBit({});verify(bits.bit.hit==='bluff','holding it in');
bits.bit.hit=null;bits.bit.shown.add('bluff');
hitBit({strong:true});verify(bits.bit.hit==='daze','hard slap');
verify(!bitLine('daze',.1),'short gap');
delete VB[cur][15];
verify(!bitLine('daze',10),'antics still loading');VB[cur][15]=pack15;
clearBanter();verify(!bits.bit.hit&&!bits.bit.caught,'interrupt');
quips[cur].stillWins=3;
const prank=pickPrank('');
quips[cur].stillWins=3;
verify(prank&&prank!==pickPrank(''),'photo prank rotation');
again();
const pack16=VB[cur][16],book16=facade[cur];
verify(vAll().includes(facadeURL)&&vAll().includes('v/'+VV+'/'+cur+'16.mp3'),'offline facade');
for(const e of Object.values(book16).flat()){
 speak(e,.2,0,{c:'s'});
 verify(e.facade&&vo===talk.v&&vo.s.buffer===pack16&&vo.o+e[2]<pack16.duration,'facade audio');
 verify(mOf(e).length===e[0].replace(/[^一-鿿]/g,'').length&&exOf(e).length===e.f.length,'facade face');
}
again();
verify(!facadeLine('aside',.2)&&facadeLine('aside',10),'aside window');
S.hp=25;verify(!facadeLine('spin',10),'phase change');
S.hp=0;
delete VB[cur][16];verify(!facadeLine('aside',10),'facade still loading');VB[cur][16]=pack16;
const quiet=book16.aside[0];
speak(quiet,.2,0,{c:'s'});talk.a=.23;
verify(facadeFace(MX.slice())&&facadeTurn(quiet)>.18,'mutter');
onBitEvent('none');
verify(talk.busted===.23&&!facadeLine('aside',10),'caught muttering');
again();
S.hp=68;
const beforePrimp=JSON.stringify(S),actor=comeback.bits;
startGesture(actor,'primp');T+=.59;
verify(banterBody()&&facadeFace(MX.slice())&&FB.vanity,'primp');
signTick();
verify(cur==='bus'?room.plaque.rotation.z>0:FB.sign.visible,'scenery');
restoreCast();
verify(!FB.vanity.visible&&!FB.tape?.visible&&!FB.sign?.visible&&!FB.lensCloth?.visible&&JSON.stringify(S)===beforePrimp,'primp cleanup');
S.st='wind';verify(!currentGesture()&&!facadeLine('spin',10),'urgent');
again();
const savedPhoto=photo;
const savedCount=S.n.ok;
S.n.ok=1;photo='photo';comeback.stage.log=[];beatNo=42;
verify(sealQuote()===book16.seal[0],'seal rotation');
comeback.show.peekFrame='wink';verify(!sealQuote(),'one prank');
photo=savedPhoto;S.n.ok=savedCount;
const frame=document.createElement('figure');
stampCard(frame);
verify(frame.querySelector('.seal b').textContent==='本人獲勝'&&photo===savedPhoto,'photo preserved');
again();
const acts=[];
for(let i=0;i<3;i++){
 castHit({show:true,hp:10},.2,0);
 acts.push(recovery.twitch);
 again();
}
verify(new Set(acts).size===3,'expression rotation');
verify(!stageResult(),'no successful hit');
hit('left',.7);hit('right',.7);
verify(stageResult().kind==='right','tie');
hit('left');hit('low',1);
const line=stageResult();
verify(line.kind==='left','weighted zone');
again();
hit('left');
verify(stageResult()!==line,'result rotation');
again();
const first=boastLine();
S.bt=[{s:1}];
verify(first&&hit('high').flip==null,'expired');
delete VB[cur][11];
verify(!stageResult()&&!stageReply({show:true},10),'loading');
VB[cur][11]=pack;
again();
hit('high');
S.over='fired';S.bowl=0;fin();
T+=.25;catchHands();
verify(vo?.e.kind==='high'&&vo.s.buffer===pack&&$('e').querySelector('.quip').textContent===vo.e[0],'loss');
const old=vo,stats=JSON.stringify(S.n),h=HC();
doSlap([],1,0,h.x,h.y,1);
verify(vo!==old&&talk.c==='parry'&&parry&&S.bowl===0&&JSON.stringify(S.n)===stats,'block');
const frozen=JSON.stringify([S.n,S.bowl,S.hp,S.t,localStorage.bmReplies]);
T+=1.24;catchHands();
verify(guard.fuss==='spray'&&FB.tidy.visible&&FB.tidy.spray.visible,'spray');
vStop();talk=null;T+=1.36;catchHands();catchHands();T+=.5;catchHands();
verify(!FB.tidy.visible,'tidy timeout');
verify(victor.invite&&FB.beckon?.visible,'peek');
T+=.56;catchHands();
verify(talk?.c==='dare'&&show.dare.includes(vo?.e),'beckon');
doSlap([],1,0,h.x,h.y,1);
verify(talk?.c==='parry'&&!victor.invite&&!FB.beckon.visible&&parry,'interrupt dare');
verify(guard.fuss==='wipe'&&talk.e===book16.clean[0],'wipe reply');
for(const n of [2,3]){
 T+=.2;doSlap([],-1,0,h.x,h.y,1);
 T+=n===2?.2:.64;catchHands();
 verify(parry.streak===n&&his.visible&&FB.offhand.visible,'double block');
 if(n===3)verify(parry.dust,'brush cuff');
}
vStop();talk=null;T+=.04;catchHands();
verify(!guard.pending,"guard reply flushed");
vStop();talk=null;T+=3.1;catchHands();catchHands();T+=1;catchHands();
verify(talk?.c==='dare'&&vo?.e===extra.cuff[1]&&!FB.offhand.visible,'cuff reply');
verify(JSON.stringify([S.n,S.bowl,S.hp,S.t,localStorage.bmReplies])===frozen,'frozen');
vStop();talk=null;
for(const name of ['wipe','peel']){
 doSlap([],1,0,h.x,h.y,1);
 T+=1.21;catchHands();
 verify(guard.fuss===name&&FB.tidy.visible&&(name==='wipe'?FB.tidy.cloth.visible:FB.tidy.player.visible),name);
 vStop();talk=null;
}
verify(JSON.stringify([S.n,S.bowl,S.hp,S.t,localStorage.bmReplies])===frozen,'post-block stats');
again();
verify(!talk&&!vo&&!parry&&!victor&&!FB.offhand?.visible&&!FB.tidy?.visible&&!stageResult(),'restart');
hit('low');S.over='win';mode='fin';photo='';fin();
verify(lines.low.some(e=>e[0]===$('e').querySelector('.quip')?.textContent),'win');
again();
verify(quips[cur].acts.length<=4,'history');
// 只在測試頁注入的檢查，正式版不對外暴露渲染、語音或選句函式。
{
 again();
 const pair={
  boss:['準時下班','誰讓牠打卡'],zz:['起床','鬧鐘'],bus:['全票','刷卡'],sing:['飆音','走音'],
  loud:['角度','搶鏡頭'],uncle:['里長','投票'],aunt:['牽手','相親'],top:['負債','利息']
 }[cur];
 const memo=quips[cur],prev=memo.phrases;
 memo.phrases=[null,{},pair[0]];
 const remembered=showMemory(memo);
 memo.phrases=prev;
 verify(remembered.phrases.length===1,'valid history');
 const saved=comeback.show;
 comeback.show=remembered;remembered.recent=[];
 const alone=[[pair[1]]],mix=spacePhrases([...alone,['左邊']]);
 verify(mix.length===1&&mix[0][0]==='左邊'&&spacePhrases(alone)===alone,'personal topics');
 comeback.show=saved;
 for(const c of ['hurt','diz','w','s','retort','diz','hurt','s','diz']){
  const e=VX[cur].hurt[0];speak(e,.18,0,{c});
  verify(vo===talk.v&&vo.e===e,'original voice');
 }
 verify(comeback.show.phrases.length===8&&memo.phrases.length===8,'eight recent lines');
 const levels=JSON.stringify(VOL);
 const hitGain=detailBus('hit'),bugGain=detailBus('buzz');
 verify(sB()===bus('s')&&hitGain!==sB()&&bugGain!==sB(),'warning route');
 playImpact(()=>verify(sB()===hitGain,'hit route'));
 const before=detailGains.hit.level;
 verify(before<1&&detailGains.buzz.level<1&&sB()===bus('s'),'speak over impact');
 S.combo=3;balanceEffects();
 verify(detailGains.hit.level<before,'combo');
 S.st='wind';balanceEffects();
 verify(detailGains.buzz.level===1,'warning buzz');
 S.st='talk';S.combo=0;VOL.v=0;volSet();
 verify(detailGains.hit.level===1&&detailGains.buzz.level===1,'voice off');
 Object.assign(VOL,JSON.parse(levels));volSet();
 speak(quiet,.2,0,{c:'s'});
 verify(detailGains.hit.level<before&&vo.s.buffer===pack16,'aside');
 const old=vo;
 speak(VX[cur].hurt[0],.2,0,{c:'hurt'});
 old.s.onended();verify(vo&&detailGains.hit.level===before,'stale end');
 vo.s.onended();
 verify(!vo&&detailGains.hit.level===1&&JSON.stringify(VOL)===levels,'natural end');
 speak(quiet,.2,0,{c:'s'});vStop();
 verify(detailGains.buzz.level===1,'stop');
 again();
 entS=S;entT=4;talkT=30;for(let i=0;i<12;i++)tick(.03);
 const on=__t.spawn('n',{sp:2,x:{st:'full',fat:1,free:1,bounty:true,prizeWave:true}});
 S.st='dizzy';S.tm=1.6;
 mosUp(0);cam.updateMatrixWorld();sc.updateMatrixWorld(true);
 const frameBefore=JSON.stringify(S);
 const center=sc2(on);
 talk={t:pair[1],i:0,n:9,a:.2,hot:1};
 sfx=[{s:1,x:0,y:0,a:0,d:1},{t:'破招！',s:1,x:center.x,y:center.y,a:.2,d:1,z:MW()*.12,r:.04,c:'#ffd466'}];
 hud(0);
 verify(targetAreas.some(p=>p.gold)&&bubbleArea,'gold ring '+JSON.stringify([targetAreas.length,center,!!bubbleArea,on.bounty,!!on.free,!!frm,mode,S.st]));
 verify(!crowding(bubbleArea.x,bubbleArea.y,bubbleArea.w,bubbleArea.h,false),'bubble avoids targets');
 verify(sfx.length===1&&sfx[0].spot,'empty stamp and visible stamp');
 verify(frameBefore===JSON.stringify(S)&&sc2(on).x===center.x&&sc2(on).y===center.y,'unchanged hit');
 again();
 const frames=(ms,n)=>{for(let i=0;i<n;i++)watchFrames(ms)};
 const size=[$("h").width,$("h").height,W,H],game=JSON.stringify(S);
 clearSample();frames(50,20);frames(16,64);
 verify(!rendering.level,'short slowdown');
 S.st='wind';frames(50,40);
 verify(!rendering.level,'do not resize during attack');
 S.st='talk';frames(50,60);
 verify(rendering.level===2&&R.getPixelRatio()===Math.min(1,dpr),'low resolution');
 for(let i=0;i<80;i++)drop(V(),V(1,1),i%2?'#ff0000':'#ffffff',3);
 parts(.01);
 verify(dropMesh.count===48&&dropMesh.instanceColor.array.length===dropLimit*3,'batch limit');
 parts(2);
 verify(!dropMesh.visible&&!dropCount,'batch freed');
 frames(16,63*14);
 verify(!rendering.level&&R.getPixelRatio()===Math.min(dpr,1.8),'restored');
 verify(JSON.stringify([$("h").width,$("h").height,W,H])===JSON.stringify(size)&&JSON.stringify(S)===game,'render only');
 drop(V(),V(),'#dd2222',1);parts(.01);again();
 verify(!dropMesh.visible&&!dropCount,'clear on restart');
}
"""


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True, device_scale_factor=2)
        page.route("**/*", serve)
        page.goto(ORIGIN)
        page.locator("#gr").tap()
        page.locator("#s [data-a=ok]").tap()
        for k in "boss zz bus sing loud uncle aunt top top2".split():
            page.evaluate("""k=>{__t.go(k==='top2'?'top':k);if(k==='top2')__t.form2()}""", k)
            page.wait_for_function("__t.vOn() && __t.vRdy() && __t.VB[__t.cur]?.filter(Boolean).length===__t.VX.N[__t.cur]")
            page.evaluate("__t.check()")
            print(k, "配音配對、改口、記仇、戰況、手勢、評語、語音時機、稀有照片、偷懶、再戰、假笑、補妝、場景、聲量、話題、金圈位置、粒子、畫質、歪章和架擋後動作通過", flush=True)
        page.unroute_all(behavior="wait")
        browser.close()


if __name__ == "__main__":
    main()
