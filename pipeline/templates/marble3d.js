// 3D stage shared by the glass marble pages (spiral.html, panes.html). Load after kit.js, viral.js and three.js; needs "webgl": true.
let R3,S3,CAM,GLW,BLM;
const V3=(a,b,c)=>new T.Vector3(a,b,c);
const canvasOf=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
function texture(c){const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
// Renderer, night background and a studio of soft boxes that the glass and the gold reflect.
function stage3d(top,mid,low,fov=33){GLW=document.createElement('canvas');GLW.width=1080;GLW.height=1920;BLM=canvasOf(270,480,()=>{});
  R3=new T.WebGLRenderer({canvas:GLW,antialias:true,preserveDrawingBuffer:true});R3.setSize(1080,1920,false);S3=new T.Scene();CAM=new T.PerspectiveCamera(fov,1080/1920,.5,200);
  S3.background=texture(canvasOf(540,960,(g,w,h)=>{g.fillStyle=low;g.fillRect(0,0,w,h);const l=g.createRadialGradient(w/2,h*.54,20,w/2,h*.54,h*.62);l.addColorStop(0,top);l.addColorStop(.5,mid);l.addColorStop(1,low);g.fillStyle=l;g.fillRect(0,0,w,h)}));
  const e=new T.CanvasTexture(canvasOf(1024,512,(g,w,h)=>{const l=g.createLinearGradient(0,0,0,h);l.addColorStop(0,'#5A6C9C');l.addColorStop(.5,'#1C2540');l.addColorStop(1,'#0A0D18');g.fillStyle=l;g.fillRect(0,0,w,h);g.filter='blur(5px)';for(const[X,Y,W,H,c]of[[90,50,170,120,'#FFFFFF'],[420,30,240,60,'#FFFFFF'],[760,80,130,150,'#FFE2B8'],[600,210,40,110,'#9FD0FF'],[300,230,30,80,'#FFB3D9']]){g.fillStyle=c;g.fillRect(X,Y,W,H)}}));
  e.mapping=T.EquirectangularReflectionMapping;e.colorSpace=T.SRGBColorSpace;const p=new T.PMREMGenerator(R3);S3.environment=p.fromEquirectangular(e).texture;S3.environmentIntensity=1.5;
  const key=new T.DirectionalLight('#FFFFFF',2.2);key.position.set(5,14,8);S3.add(key,new T.HemisphereLight('#FFFFFF','#35406E',.9))}
// Cat's eye marble: ribbons of lighter and darker glass under a hard shine.
function marbleMat(c,seed=1){reseed(seed*7919+3);const d=blend(c,'#000000',.45),l=blend(c,'#FFFFFF',.72);
  return new T.MeshStandardMaterial({roughness:.06,metalness:.12,map:texture(canvasOf(512,256,(g,w,h)=>{g.fillStyle=c;g.fillRect(0,0,w,h);for(let i=0;i<7;i++){const y0=h*(.1+.8*rnd()),a=14+22*rnd(),q=rnd()*6,W=7+20*rnd();g.beginPath();for(let X=-10;X<=w+10;X+=8){const Y=y0+a*Math.sin(X/w*TAU*2+q);X<0?g.moveTo(X,Y):g.lineTo(X,Y)}g.strokeStyle=i%2?l:d;g.lineWidth=W;g.stroke()}}))})}
const goldMat=()=>new T.MeshStandardMaterial({color:'#FFC02E',roughness:.14,metalness:1,emissive:'#5A3300',emissiveIntensity:.5});
// Draws the scene on the page with a soft light around whatever shines.
function shoot(b=.45){R3.render(S3,CAM);x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-over';x.globalAlpha=1;x.drawImage(GLW,0,0);const g=BLM.getContext('2d');g.globalCompositeOperation='copy';g.filter='brightness(.8) contrast(1.5) blur(8px)';g.drawImage(GLW,0,0,270,480);g.filter='none';x.save();x.globalCompositeOperation='lighter';x.globalAlpha=b;x.drawImage(BLM,0,0,1080,1920);x.restore()}
function veil(h=470){const f=x.createLinearGradient(0,0,0,h);f.addColorStop(0,'rgba(8,10,20,.85)');f.addColorStop(.6,'rgba(8,10,20,.5)');f.addColorStop(1,'rgba(8,10,20,0)');x.fillStyle=f;x.fillRect(0,0,1080,h)}
function confetti(u,n=90){if(u<=0)return;reseed(9);for(let i=0;i<n;i++){const v=rnd()*1080,s=260+380*rnd(),y=-60-900*rnd()+s*u;if(y<1960)at(v+50*Math.sin(u*3+i),y,1,()=>box(-11,-7,22,14,3,['#FFD23F','#FF5548','#5CC8FF','#58E0A0','#FFFFFF'][i%5]),i+u*(3+i%4))}}
