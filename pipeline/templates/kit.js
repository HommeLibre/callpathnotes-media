// Shared drawing kit of the "new formats" templates (crowd, call, hold, machine).
// Contract with render.mjs: setup(timeline), setTime(seconds), frame() -> JPEG data URL, sounds().
const INK='#17202E',CREAM='#F4EEE3',CORAL='#E4613F',TEAL='#1F8F85',MINT='#6CD3C7',AMBER='#EDAE3D',SAND='#E0D5C2',NAVY='#3D4F73',TAU=2*Math.PI;
const cv=document.getElementById('c'),x=cv.getContext('2d',{alpha:false});
const clamp=v=>Math.max(0,Math.min(1,v)),mix=(a,b,p)=>a+(b-a)*p;
const smooth=v=>{v=clamp(v);return v*v*(3-2*v)};
const ramp=(t,a,d)=>smooth((t-a)/d);
const spring=(t,a,d=.55)=>{const u=(t-a)/d;return u<=0?0:u>=1?1:1-Math.pow(1-u,3)*Math.cos(u*7)};
let seedState=5;const reseed=n=>{seedState=n},rnd=()=>{seedState=(seedState*1664525+1013904223)>>>0;return seedState/4294967296};
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const blend=(a,b,p)=>{const u=rgb(a),v=rgb(b);return '#'+u.map((c,i)=>Math.round(mix(c,v[i],clamp(p))).toString(16).padStart(2,'0')).join('')};
let TL;                                  // timeline given by the renderer
const speechEnd=s=>s.end-.35;            // the voice of a scene stops here
const fonts=()=>Promise.all(['600 80px Fraunces','600 40px Inter'].map(f=>document.fonts.load(f)));

function line(pts,c,w){x.beginPath();pts.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.strokeStyle=c;x.lineWidth=w;x.lineCap=x.lineJoin='round';x.stroke()}
function dot(X,Y,r,c){x.beginPath();x.arc(X,Y,Math.max(0,r),0,TAU);x.fillStyle=c;x.fill()}
function box(X,Y,W,H,r,fill,stroke,w){x.beginPath();x.roundRect(X,Y,W,H,Math.max(0,Math.min(r,H/2,W/2)));if(fill){x.fillStyle=fill;x.fill()}if(stroke){x.strokeStyle=stroke;x.lineWidth=w||4;x.stroke()}}
function at(X,Y,s,f,rot=0,a=1){if(s<=.002||a<=.002)return;x.save();x.translate(X,Y);x.rotate(rot);x.scale(s,s);x.globalAlpha*=clamp(a);f();x.restore()}
function shadow(on,blur=30,y=12,a=.22){x.shadowColor=on?`rgba(23,32,46,${a})`:'transparent';x.shadowBlur=on?blur:0;x.shadowOffsetY=on?y:0}

const spriteCache=new Map();
function ballSprite(color,R){               // shaded marble, drawn once per colour
  const k=color+R;if(spriteCache.has(k))return spriteCache.get(k);
  const s=document.createElement('canvas'),n=Math.ceil(R*2+4);s.width=s.height=n*2;const g=s.getContext('2d');g.scale(2,2);const c=n/2;
  g.fillStyle=color;g.beginPath();g.arc(c,c,R-.5,0,7);g.fill();
  const l=g.createRadialGradient(c-R*.35,c-R*.42,R*.05,c,c,R);
  l.addColorStop(0,'rgba(255,255,255,.62)');l.addColorStop(.36,'rgba(255,255,255,.12)');l.addColorStop(.7,'rgba(0,0,0,0)');l.addColorStop(1,'rgba(0,0,0,.26)');
  g.fillStyle=l;g.beginPath();g.arc(c,c,R-.5,0,7);g.fill();spriteCache.set(k,s);return s}
function marble(X,Y,R,color){const n=Math.ceil(R*2+4);x.drawImage(ballSprite(color,R),X-n/2,Y-n/2,n,n)}

// Centred headline: "|" breaks the line, *stars* take the accent colour. Shrinks to fit the width.
function rich(text,X,Y,size,o={}){
  const {font='Fraunces',color=INK,hot=CORAL,a=1,W=930,lh=1.1,align='center'}=o;if(a<=0)return 0;
  const L=text.split('|');let z=size;
  for(;;z-=2){x.font=`600 ${z}px ${font}`;if(z<24||L.every(l=>x.measureText(l.replace(/\*/g,'')).width<=W))break}
  x.save();x.globalAlpha*=a;x.textAlign='left';x.textBaseline='middle';
  L.forEach((l,i)=>{const parts=l.split('*');const w=x.measureText(parts.join('')).width;let px=align==='center'?X-w/2:X;
    parts.forEach((p,k)=>{x.fillStyle=k%2?hot:color;x.fillText(p,px,Y+i*z*lh);px+=x.measureText(p).width})});
  x.restore();return L.length*z*lh}

// One headline per scene. The first is complete on frame 0: a feed shows that frame before anything moves.
function headlines(t,Y=300,size=100,o={}){
  let last=-1;TL.scenes.forEach((s,i)=>{if(s.caption&&t>=s.start-.12)last=i});if(last<0)last=0;
  const s=TL.scenes[last];if(!s.caption)return;
  const p=last===0?1:spring(t,s.start-.12,.4);
  const lines=s.caption.split('|').length;
  at(540,Y,.86+.14*p,()=>rich(s.caption,0,-(lines-1)*size*.55,size,o),0,last===0?1:clamp((t-s.start+.12)/.1))}

function signature(color=INK,note='Simulated example'){
  x.save();x.globalAlpha=.72;x.fillStyle=color;x.textBaseline='middle';x.font='600 32px Inter';x.textAlign='center';
  x.fillText('Call Path Notes',540,120);x.font='600 26px Inter';if(note)x.fillText(note,540,1780);x.restore()}

window.frame=()=>cv.toDataURL('image/jpeg',.93);

// Reason to subscribe, drawn by render.mjs over the last seconds of every video whose script has "follow": "text".
window.follow=(t,text,end,from,Y=1545)=>{const a=from??end-3.2,p=spring(t,a,.45);if(p<=0)return;const pulse=1+.03*Math.sin((t-a)*9);x.save();x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;
  at(540,Y,p*pulse,()=>{x.font='600 46px Inter';const L=text.split('|'),w=Math.min(960,Math.max(330,...L.map(l=>x.measureText(l).width+150))),h=L.length>1?176:112;x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=26;box(-w/2,-h/2,w,h,h>120?50:56,'#FF3B4E');x.shadowBlur=0;
    dot(-w/2+58,0,32,'#FFFFFF');line([[-w/2+43,0],[-w/2+73,0]],'#FF3B4E',9);line([[-w/2+58,-15],[-w/2+58,15]],'#FF3B4E',9);
    L.forEach((l,i)=>rich(l,42,(i-(L.length-1)/2)*58,46,{color:'#FFFFFF',font:'Inter',W:w-140}))});x.restore()};
