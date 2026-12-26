const cv=$('view'),ctx=cv.getContext('2d'),models={};
let selected=0,spin=-.48,tilt=.60,mesh=false,drag,frame;
const queue=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(render)};
function render(){
 const w=cv.clientWidth,h=cv.clientHeight;if(!w)return;
 const d=Math.min(2,devicePixelRatio),m=models[names[selected]];
 cv.width=w*d;cv.height=h*d;ctx.scale(d,d);ctx.translate(w/2,h/2);
 if(!m){ctx.fillText('Loading geometry…',-48,0);return}
 const z=Math.min(w*.42,h*.84)/127,cs=Math.cos(spin),sn=Math.sin(spin),ct=Math.cos(tilt),st=Math.sin(tilt);
 function project([a,b,c]){let y=sn*a+cs*b;return [(cs*a-sn*b)*z,(y*ct-c*st)*z,(y*st+c*ct)*z]}
 const pts=m.v.map(project);
 ctx.lineWidth=.85;ctx.strokeStyle='#8ca3ad99';ctx.setLineDash([5,6]);ctx.beginPath();ctx.ellipse(0,0,z*127,z*127*Math.abs(ct),0,0,2*Math.PI);ctx.stroke();ctx.setLineDash([]);
 ctx.save();ctx.rotate(Math.atan2(sn*ct,cs));const grad=ctx.createRadialGradient(0,0,0,0,0,z*126);grad.addColorStop(0,'#19344645');grad.addColorStop(1,'#19344600');ctx.translate(0,14);ctx.scale(1,.21);ctx.fillStyle=grad;ctx.fillRect(-z*130,-z*130,z*260,z*260);ctx.restore();
 const faces=m.t.map(t=>[...t,pts[t[0]][2]+pts[t[1]][2]+pts[t[2]][2]]).sort((a,b)=>a[3]-b[3]);
 for(const [i,j,k] of faces){
 let a=pts[i],b=pts[j],c=pts[k],u=b.map((v,l)=>v-a[l]),v=c.map((v,l)=>v-a[l]);
 let nx=u[1]*v[2]-u[2]*v[1],ny=u[2]*v[0]-u[0]*v[2],nz=u[0]*v[1]-u[1]*v[0],len=Math.hypot(nx,ny,nz)||1;
 const light=Math.abs((-.22*nx-.82*ny+.53*nz)/len),shine=Math.pow(Math.abs((-.16*nx-.51*ny+.845*nz)/len),20);
 const f=Math.round(31+95*light+80*shine);
 ctx.fillStyle='rgb('+f+','+(f+14)+','+(f+25)+')';ctx.strokeStyle=mesh?'#213649':ctx.fillStyle;ctx.lineWidth=mesh?.5:.85;
 ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(c[0],c[1]);ctx.closePath();ctx.fill();ctx.stroke()
 }
 const [r,c,b]=m.sections[+$('station').value],beta=b*Math.PI/180;
 const end=s=>project([r*127,s*c*63.5*Math.cos(beta),s*c*63.5*Math.sin(beta)]);
 const a=end(-1),q=end(1);ctx.strokeStyle='#ff5924';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(q[0],q[1]);ctx.stroke();
 for(let p of [a,q]){ctx.beginPath();ctx.arc(p[0],p[1],4,0,7);ctx.fillStyle='white';ctx.fill();ctx.stroke()}
 ctx.fillStyle='#334b5d';ctx.font='13px monospace';ctx.fillText('Drag to rotate',-w/2+15,h/2-22);
 $('radius').textContent=Math.round(r*100)+'% R';$('mm').textContent=(r*127).toFixed(2)+' mm';$('ch').textContent=(c*127).toFixed(2)+' mm';$('tw').textContent=b.toFixed(2)+'°'
}
async function selectShape(i){
 selected=i;const name=names[i];tabs($('prop'),i);$('model').textContent=name+' Slow Fly';$('step').href=name+'.step';queue();
 try{if(!models[name])models[name]=await (await fetch(name+'.json')).json();queue()}catch{$('model').textContent='Model unavailable. Reload to retry.'}
}
;[...$('prop').children].forEach((b,i)=>b.onclick=()=>selectShape(i));$('station').oninput=queue;
cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]};
cv.onpointermove=e=>{if(!drag)return;spin+=(e.clientX-drag[0])*.01;tilt+=(e.clientY-drag[1])*.01;drag=[e.clientX,e.clientY];queue()};
cv.onlostpointercapture=cv.onpointercancel=cv.onpointerup=()=>drag=null;
cv.onkeydown=e=>{if(!e.key.startsWith('Arrow'))return;e.preventDefault();spin+=.1*((e.key==='ArrowRight')-(e.key==='ArrowLeft'));tilt+=.1*((e.key==='ArrowDown')-(e.key==='ArrowUp'));queue()};
$('home').onclick=()=>{spin=-.48;tilt=.60;queue()};$('top').onclick=()=>{spin=tilt=0;queue()};$('wire').onclick=()=>{mesh=!mesh;$('wire').textContent=mesh?'Solid':'Mesh';queue()};
new ResizeObserver(queue).observe(cv);selectShape(0)
