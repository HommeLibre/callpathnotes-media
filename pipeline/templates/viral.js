// Night-stage helpers of the "viral" contact center templates (split, roof, relay). Load after kit.js.
const YEL='#FFD75E',RED='#FF5548',SKY='#5CC8FF',GRN='#58E0A0',WHITE='#FFFFFF';
let nightCv;function night(cy=985){if(!nightCv){nightCv=document.createElement('canvas');nightCv.width=1080;nightCv.height=1920;const g=nightCv.getContext('2d');g.fillStyle='#0C1018';g.fillRect(0,0,1080,1920);
  const l=g.createRadialGradient(540,cy,60,540,cy,980);l.addColorStop(0,'#27365A');l.addColorStop(.45,'#172036');l.addColorStop(1,'#0B0F18');g.fillStyle=l;g.fillRect(0,0,1080,1920)}x.drawImage(nightCv,0,0)}
// Headline of the current scene: white, yellow for *stars*. Complete on frame 0.
function shout(t,Y=250,size=94){let k=0;TL.scenes.forEach((s,i)=>{if(s.caption&&t>=s.start-.08)k=i});const s=TL.scenes[k],p=k?spring(t,s.start-.08,.4):1,n=s.caption.split('|').length;
  x.save();x.shadowColor='rgba(0,0,0,.65)';x.shadowBlur=20;at(540,Y,.82+.18*p,()=>rich(s.caption,0,-(n-1)*size*.55,size,{color:WHITE,hot:YEL,font:'Inter',W:960}),0,k?clamp(p*2):1);x.restore()}
function txt(s,X,Y,size,o={}){rich(s,X,Y,size,{color:WHITE,hot:YEL,font:'Inter',...o})}
const emo=new Map();function emoji(ch,X,Y,size,rot=0,a=1){let s=emo.get(ch);if(!s){s=document.createElement('canvas');s.width=s.height=320;const g=s.getContext('2d');g.font='240px "Noto Color Emoji"';g.textAlign='center';g.textBaseline='middle';g.fillText(ch,160,176);emo.set(ch,s)}
  const k=size*320/240;x.save();x.globalAlpha*=clamp(a);x.translate(X,Y);x.rotate(rot);x.drawImage(s,-k/2,-k/2,k,k);x.restore()}
function glow(pts,c,w){x.save();for(const [m,a] of [[3.2,.1],[2,.2],[1,1]]){x.globalAlpha=a;line(pts,c,w*m)}x.restore()}
// Head-on agent with a headset. busy 0..1 makes them worried; beat 0..1 is a nod.
function agentFace(X,Y,s,busy,c,beat,t){at(X+busy*4*Math.sin(t*47),Y,s*(1+.04*beat),()=>{dot(0,0,72,c);dot(0,6,51,'#F6D9BE');x.fillStyle='#17202E';x.beginPath();x.arc(0,-6,52,Math.PI*1.06,-Math.PI*.06);x.quadraticCurveTo(0,-34,-50,-14);x.fill();
  const sq=1-.45*busy;for(const q of [-1,1]){x.fillStyle=INK;x.beginPath();x.ellipse(q*18,8,5.5,7.5*sq+1,0,0,TAU);x.fill();if(busy>.35)line([[q*27,-8-3*busy],[q*11,-11+6*busy]],INK,4)}
  x.beginPath();if(busy>.45){x.ellipse(0,34,9,5+6*beat,0,0,TAU);x.fillStyle=INK;x.fill()}else{x.arc(0,24,13,.25,Math.PI-.25);x.strokeStyle=INK;x.lineWidth=5;x.stroke()}
  line([[-53,2],[-53,22]],CORAL,17);line([[53,2],[53,22]],CORAL,17);x.beginPath();x.arc(0,0,59,Math.PI*1.03,-Math.PI*.03);x.strokeStyle=CORAL;x.lineWidth=8;x.stroke();line([[53,26],[42,46],[18,46]],CORAL,5);
  if(busy>.4)for(const o of [0,.5]){const d=(t*1.4+o)%1,q=o?-1:1;x.globalAlpha=(1-d)*busy;x.fillStyle='#7CC4E8';x.beginPath();x.arc(q*62,-32+60*d,8,0,TAU);x.fill()}})}
// Marble physics between fixed segments. o: {R,G,sub,segs(t)->[[x1,y1,x2,y2]...],take(b,t)->bool, spawn(t)->[balls]}. Returns one snapshot per frame.
function marbles(seconds,o,FPS=60){const {R,G=2400,sub=6}=o,D=2*R,dt=1/FPS/sub,live=[],all=[],T=[],hits=[];
  for(let f=0;f<seconds*FPS;f++){const t=f/FPS;for(const b of o.spawn(t)){b.i=all.length;all.push(b);live.push(b)}
    for(let i=live.length-1;i>=0;i--){const b=live[i];if(b.y>2100||(o.take&&o.take(b,t))){b.gone=t;live.splice(i,1)}}
    T.push(new Map(live.map(b=>[b.i,[b.x,b.y]])));const S=o.segs(t);
    for(let s=0;s<sub;s++){for(const b of live){b.vy=Math.max(b.vy,-260);if(b.hit&&!s)b.vx+=(rnd()-.5)*70;b.px=b.x;b.py=b.y;b.vy+=G*dt;b.x+=b.vx*dt;b.y+=b.vy*dt}
      for(let it=0;it<3;it++){const grid=new Map();for(const b of live){const k=((b.x/D|0)+50)*1000+(b.y/D|0);b.key=k;const g=grid.get(k);g?g.push(b):grid.set(k,[b])}
        for(const a of live)for(const q of [0,1,1000,1001,999]){const g=grid.get(a.key+q);if(g)for(const b of g){if(q===0&&b.i<=a.i)continue;const dx=b.x-a.x,dy=b.y-a.y,z=dx*dx+dy*dy;if(z<D*D&&z>.01){const l=Math.sqrt(z),m=(D-l)/2/l*.92;a.x-=dx*m;a.y-=dy*m;b.x+=dx*m;b.y+=dy*m}}}
        for(const b of live)for(const q of S){const ex=q[2]-q[0],ey=q[3]-q[1],u=clamp(((b.x-q[0])*ex+(b.y-q[1])*ey)/(ex*ex+ey*ey)),dx=b.x-q[0]-ex*u,dy=b.y-q[1]-ey*u,l=Math.hypot(dx,dy)||1;if(l<R+6){const m=(R+6-l)/l;b.x+=dx*m;b.y+=dy*m;if(!b.hit){b.hit=1;hits.push([t,b])}}}}
      for(const b of live){b.vx=Math.max(-1900,Math.min(1900,(b.x-b.px)/dt))*.998;b.vy=Math.max(-1900,Math.min(1900,(b.y-b.py)/dt))*.998}}}
  return{all,T,hits,at(t,i){const f=t*FPS,k=Math.min(T.length-1,Math.max(0,Math.floor(f))),a=T[k].get(i),b=T[Math.min(T.length-1,k+1)].get(i);if(!a)return null;if(!b)return a;const u=clamp(f-k);return[mix(a[0],b[0],u),mix(a[1],b[1],u)]},
    each(t,fn){const k=Math.min(T.length-1,Math.max(0,Math.floor(t*FPS)));for(const i of T[k].keys())fn(all[i],this.at(t,i))}}}
