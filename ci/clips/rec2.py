import sys,base64,subprocess,time,json,re
from playwright.sync_api import sync_playwright
from plan import P
FPS=60; SUB=1
ICON='data:image/png;base64,'+base64.b64encode(open('/home/claude/stack/Ascent/Assets.xcassets/AppIcon.appiconset/icon-1024.png','rb').read()).decode()
INIT="""(()=>{let seed=%d;Math.random=()=>{seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
let v=1000,id=1,q=[],raf=[];performance.now=()=>v;const D0=Date.UTC(2027,0,5,20);Date.now=()=>D0+v;
window.setTimeout=(f,d=0,...a)=>{q.push({id:id,t:v+Math.max(d||0,1),f,a});return id++};window.setInterval=(f,d,...a)=>{q.push({id:id,t:v+d,f,a,i:Math.max(d,1)});return id++};
window.clearTimeout=window.clearInterval=x=>{q=q.filter(e=>e.id!==x)};window.requestAnimationFrame=f=>{raf.push(f);return 0};
const seen=new Map();
window.__step=ms=>{const end=v+ms;for(;;){let b=null;for(const e of q)if(e.t<=end&&(!b||e.t<b.t))b=e;if(!b)break;v=Math.max(v,b.t);if(b.i)b.t+=b.i;else q=q.filter(e=>e!==b);b.f(...b.a)}v=end;const r=raf;raf=[];for(const f of r)f(v)};
window.__anim=()=>{for(const a of document.getAnimations()){if(!seen.has(a)){seen.set(a,v);try{a.pause()}catch(e){}}const t=v-seen.get(a),e=a.effect.getComputedTiming().endTime;if(t>=e){seen.delete(a);try{a.finish()}catch(_){}}else a.currentTime=t}};
})();"""
CSS="""#hud{padding-top:96px!important}#zone{top:352px!important}#toast{bottom:300px!important}#over{display:none!important}
#hook{position:fixed;z-index:50;left:44px;right:44px;top:236px;text-align:center;font:800 34px/1.18 Inter,sans-serif;color:#fff;text-wrap:balance;letter-spacing:-.3px}
#hook span{background:#0b1030;box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:5px 13px;border-radius:7px;line-height:1.5}
#end{position:fixed;inset:0;z-index:60;background:rgba(8,12,36,.9);display:none;flex-direction:column;align-items:center;justify-content:center;color:#fff;font-family:Inter,sans-serif;text-align:center}
#end img{width:148px;height:148px;border-radius:33px}#end b{font-size:52px;font-weight:900;letter-spacing:6px;margin:26px 0 0 6px}#end i{font-style:normal;font-size:22px;font-weight:600;color:#c9d4f2;margin-top:4px}#end u{text-decoration:none;font-size:25px;font-weight:800;margin-top:34px;color:#ffcf4d}#end em{font-style:normal;font-size:19px;font-weight:500;color:#c9d4f2;margin-top:6px}"""
BOT="""(c)=>{window.__b={plan:null,p:c.skipP,err:[.03,.07],crash:null};const R=Math.random;
window.__bot=()=>{const b=__b;if(state!=='play'||!mover)return;const top=blocks[blocks.length-1],step=mover.v*(1+wind*mover.dir)*%f;
if(!b.plan||b.plan.i!==mover.i){let off=0;const roll=R();const room=d=>{const x=top.x+1.05*mover.w*d;return x>-.53*mover.w&&x<PW-.47*mover.w};if(b.crash!==null&&score>=b.crash){off=1.05*mover.w*(room(mover.dir)?mover.dir:-mover.dir)}else if(b.crash!==null&&score>=b.crash-2&&mover.w>PW*.3){off=(R()<.5?-1:1)*mover.w*(.33+R()*.1)}else if((b.nogold&&combo>=7)||(b.cut&&score===b.cut-1))off=(R()<.5?-1:1)*mover.w*.09;else if(roll>b.p&&(b.free||mover.w>PW*.2))off=(R()<.5?-1:1)*mover.w*(b.err[0]+R()*(b.err[1]-b.err[0]));b.plan={i:mover.i,off,min:.25}}
const tx=top.x+b.plan.off,dx=mover.x-tx;if(mover.age>b.plan.min&&(Math.abs(dx)<=step/2+.01||(b.plan.last!==undefined&&Math.sign(b.plan.last)!==Math.sign(dx)&&Math.abs(dx)<step*1.01)))drop();else b.plan.last=dx;}}"""%(1/(FPS*SUB))
def rec(c,test=False):
    n,slug,s,e,skin,p,hook,title,cap,o=c; dt=1000/(FPS*SUB)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--disable-gpu-vsync'])
        pg=b.new_page(viewport={'width':540,'height':960},device_scale_factor=2);errs=[];pg.on('pageerror',lambda x:errs.append(str(x)))
        pg.add_init_script(INIT%(n*7919+o.get('seed',0)));pg.goto('file:///home/claude/stack/Ascent/Resources/index.html')
        pg.add_style_tag(content=CSS);J=pg.evaluate;J(BOT,{'skipP':.93});J('([g,c])=>{__b.nogold=g;__b.cut=c}',[n in(16,19,28),s if n==10 else 0])
        J("""([hook,icon,skn,bst])=>{const h=document.createElement('div');h.id='hook';h.innerHTML='<span></span>';h.firstChild.textContent=hook;document.body.append(h);const d=document.createElement('div');d.id='end';d.innerHTML='<img src="'+icon+'"><b>ASCENT</b><i>Stack to Space</i><u>Free on the App Store</u><em>iPhone and iPad</em>';document.body.append(d);
        soundOn=false;skin=skn;best=bst;runBest=999;store.set('best',bst);menuTower();hideAll();startGame();runBest=999;window.__r=render;}""",[hook,ICON,skin,o.get('best',0)])
        # play the real game up to the starting floor (not filmed)
        if s: J("""([s,dt,thin])=>{render=()=>{};let g=0;while(score<s&&state==='play'&&g++<60000){if(thin&&score>s-9){const w=blocks[blocks.length-1].w/PW;__b.free=true;__b.p=w>thin?0:1;__b.err=[.12,.2]}__bot();__step(dt)}__b.free=false;render=__r;}""",[s,dt,o.get('thin',0)])
        if J("state")!='play' or J("score")!=s: raise SystemExit(f'{n} skip failed {J("state")} {J("score")}')
        J("""([p,err,e,bst])=>{__b.p=p;__b.err=err;__b.crash=e;__b.plan=null;if(bst){runBest=bst;passedBest=score>=bst}$('toast').style.opacity=0;$('zone').style.opacity=0;toastT0=0;
        soundOn=true;const A=new OfflineAudioContext(2,48000*40,48000),t0=performance.now();Object.defineProperty(A,'currentTime',{get:()=>(performance.now()-t0)/1000});ac=A;master=A.createGain();master.gain.value=.5;master.connect(A.destination);startMusic();}""".replace("toastT0=0;",""),[p,o.get('err',(.03,.08)),e,o.get('best',0)])
        cdp=pg.context.new_cdp_session(pg);out=f'out/tmp{n:02d}.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-vf','scale=1080:1920:in_range=pc:out_range=tv','-color_range','tv',out],stdin=subprocess.PIPE)
        f=0;overAt=None;endAt=None;t=time.time()
        while True:
            for _ in range(SUB): J("(d)=>{__bot();__step(d)}",dt)
            T=f/FPS
            J("([T,oa])=>{const h=document.getElementById('hook');h.style.opacity=T<3.6?1:Math.max(0,1-(T-3.6)/.35);__anim()}",[T,0])
            if overAt is None and J("state")=='over': overAt=T; score=J("score"); J("groundTarget=H*.86;zoomTarget=Math.min(1,(H*.86-250)/((blocks.length+.6)*BH));clearTimeout(revealT)")
            if overAt is not None and endAt is None and T>overAt+2.3: endAt=T; J("document.getElementById('end').style.display='flex';chime()")
            if endAt is not None: J("k=>{document.getElementById('end').style.opacity=k}",min(1,(T-endAt)/.3))
            ff.stdin.write(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'jpeg','quality':93,'optimizeForSpeed':True})['data']));f+=1
            if endAt is not None and T>endAt+2.7: break
            if T>38: raise SystemExit(f'{n} too long')
        ff.stdin.close();ff.wait();dur=f/FPS
        wav=J("""async d=>{const r=await ac.startRendering();const n=Math.floor(d*48000),L=r.getChannelData(0),R=r.getChannelData(1),o=new Int16Array(n*2);for(let i=0;i<n;i++){o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,R[i]))*32767}const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}""",dur)
        open(f'out/{n:02d}.pcm','wb').write(base64.b64decode(wav));b.close()
    fin=f'redo/ASCENT-{n:02d}-{slug}.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',out,'-f','s16le','-ar','48000','-ac','2','-i',f'out/{n:02d}.pcm','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',fin],check=True)
    print(json.dumps({'n':n,'slug':slug,'score':score,'want':e,'dur':round(dur,1),'over':round(overAt,1),'errs':errs,'took':round(time.time()-t)}),flush=True)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]): rec(P[n-1])
