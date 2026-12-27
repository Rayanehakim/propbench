const $=id=>document.getElementById(id), names=['APC','GWS'];
const ranges=[['Target thrust',1,7.5,.1,4,' N'],['Rotation speed',2400,6250,10,4000,' rpm'],['Advance ratio J',.12,.57,.01,.4,'']];
let mode=0,x=4,exercise=0,answers=new Set(),csv;
const sta=names.map(n=>data[n].static.map(([r,t,p])=>[r,t*1.225*(r/60)**2*.254**4,p*1.225*(r/60)**3*.254**5]));
const wind=names.map((n,i)=>data[n].wind.find(a=>a[0]===[5018,5015][i]));
function interp(rows,k,val){
 const idx=rows.findIndex(r=>r[k]>=val);
 if(idx<0||val<rows[0][k])throw Error('Outside test range');
 if(!idx)return rows[0];
 const a=rows[idx-1],b=rows[idx],f=(val-a[k])/(b[k]-a[k]);
 return a.map((v,i)=>v+(b[i]-v)*f)
}
function point(i,v,m=mode){
 if(m!==2)return interp(sta[i],m===0?1:0,v);
 const [rpm,run]=wind[i],[j,t,p]=interp(run,0,v);
 return [rpm,t,p,100*j*t/p]
}
function tabs(list,n){[...list.children].forEach((b,i)=>b.setAttribute('aria-pressed',i===n))}
function setMode(m,v=ranges[m][4]){
 mode=m;tabs($('modes'),m);const [name,min,max,step]=ranges[m];
 Object.assign($('param'),{min,max,step,value:v});$('kind').textContent=name;$('low').textContent=min;$('high').textContent=max;update()
}
function update(){
 x=+$('param').value;
 $('value').textContent=x.toFixed([1,0,2][mode])+ranges[mode][5];
 const a=point(0,x),b=point(1,x),labels=mode===2?['Speed (rpm)','Thrust coefficient','Power coefficient','Efficiency (%)']:['Speed (rpm)','Thrust (N)','Shaft power (W)'];
 csv=[['Mode','Input','Quantity','APC','GWS']];
 $('results').innerHTML=labels.map((l,i)=>{
 csv.push([ranges[mode][0],x,l,a[i],b[i]]);
 const d=(mode===2?[0,4,4,2]:[0,3,2])[i];
 return '<tr><td>'+l+'</td><td>'+a[i].toFixed(d)+'</td><td>'+b[i].toFixed(d)+'</td></tr>'
 }).join('');
 const gap=(j,unit)=>Math.abs(a[j]-b[j]).toFixed(2)+unit;
 $('insight').textContent=mode===0?'At equal thrust, '+(a[2]>b[2]?'GWS':'APC')+' needs '+gap(2,' W')+' less shaft power in this estimate. Small differences may fall within measurement uncertainty.':mode===1?'At equal rpm, GWS produces '+gap(1,' N')+' more thrust and draws '+gap(2,' W')+' more shaft power.':'At the same advance ratio, '+(a[3]>b[3]?'APC':'GWS')+' leads by '+gap(3,' percentage points')+'. The two test speeds differ by 3 rpm.';
 drawChart()
}
function drawChart(){
 const svg=$('plot'),w=svg.clientWidth||620,h=svg.clientHeight||240,lo=ranges[mode][1],hi=ranges[mode][2],max=[90,8,70][mode],k=[2,1,3][mode];
 const X=v=>47+(w-80)*(v-lo)/(hi-lo),Y=v=>h-36-v/max*(h-48);
 const text=(x,y,str,anchor='middle')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="#4c5d66" font-size="13">'+str+'</text>';
 let s='';
 for(let i=0;i<=4;i++){let y=Y(max*i/4);s+='<path d="M47 '+y+'H'+(w-33)+'" stroke="#dae1e5"/>'+text(39,y+4,max*i/4,'end')}
 const ticks=w<480?4:8;
 for(let i=0;i<=ticks;i++){let v=lo+(hi-lo)*i/ticks;s+=text(X(v),h-10,v.toFixed([1,0,2][mode]))}
 s+='<path stroke="#48555d" stroke-dasharray="4 4" d="M'+X(x)+' 10V'+(h-36)+'"/>';
 for(let i=0;i<2;i++){
 const color=i?'#c54219':'#1755a3';
 const pts=Array.from({length:181},(_,j)=>{const v=lo+(hi-lo)*j/180;return X(v)+','+Y(point(i,v)[k])});
 s+='<polyline points="'+pts.join(' ')+'" stroke="'+color+'" stroke-width="2.6" fill="none" '+(i?'stroke-dasharray="7 4"':'')+'/>';
 const y=Y(point(i,x)[k]);s+='<circle cx="'+X(x)+'" cy="'+y+'" r="'+(i?4:7)+'" fill="'+color+'" stroke="white" stroke-width="1.2"/>'
 }
 svg.innerHTML=s;$('caption').textContent=['Shaft power (W) vs thrust (N)','Thrust (N) vs rotation speed (rpm)','Efficiency (%) vs advance ratio J'][mode];
 $('legend').textContent=['The power curves nearly overlap. Use the table to compare exact estimates.','Drag the speed slider to compare both propellers at the same rpm.','Forward-flow measurements near 5,000 rpm. The vertical line marks the selected ratio.'][mode]
}
$('param').oninput=update;[...$('modes').children].forEach((b,i)=>b.onclick=()=>setMode(i));$('reset').onclick=()=>setMode(mode);
$('export').onclick=()=>{let link=document.createElement('a');link.href=URL.createObjectURL(new Blob([csv.map(r=>r.join(',')).join('\r\n')],{type:'text/csv'}));link.download='propbench-'+mode+'-'+x+'.csv';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000)};
const qs=[
[0,4,'At 4 N, how many watts does GWS save compared with APC?','W',.2233,.01,'Subtract GWS shaft power from APC shaft power.','32.961 − 32.737 ≈ 0.22 W. That is a small margin.'],
[1,4000,'At 4,000 rpm, what is the percentage increase in thrust from APC to GWS?','%',13.18,.12,'Divide the change in thrust by the APC value, then multiply by 100.','(2.968 − 2.622) / 2.622 × 100 ≈ 13.2%.'],
[2,.4,'At J = 0.40, what is the efficiency gap in percentage points?','points',3.25,.02,'Subtract the two efficiency values.','63.25 − 60.00 = 3.25 percentage points.'],
[0,6,'At 6 N and 85% drive efficiency, estimate the electrical input power for APC.','W',70.257,.06,'Electrical power equals shaft power divided by 0.85.','59.718 / 0.85 ≈ 70.26 W. The drive efficiency is assumed.'],
[0,4,'The APC chord at 75% radius is 0.197 times the blade radius. For a 254 mm diameter, calculate the chord.','mm',25.019,.05,'The radius is half the diameter.','127 × 0.197 = 25.019 mm. Check the station in the viewer.']];
function ask(){
 const q=qs[exercise];setMode(q[0],q[1]);if(exercise===4){$("station").value=12;selectShape(0)}$('count').textContent='Exercise '+(exercise+1)+' / '+qs.length+' · '+answers.size+' solved';$('question').textContent=q[2];$('unit').textContent=q[3];$('answer').reset();$('feedback').textContent='';$('skip').textContent=exercise===4?'First exercise':'Next exercise'
}
$('skip').onclick=()=>{exercise=(exercise+1)%qs.length;ask()};
$('hint').onclick=()=>$('feedback').textContent=qs[exercise][6];
$('answer').onsubmit=e=>{e.preventDefault();let q=qs[exercise];let ok=Math.abs(e.target.querySelector('input').valueAsNumber-q[4])<=q[5];if(ok){answers.add(exercise);$('count').textContent='Exercise '+(exercise+1)+' / '+qs.length+' · '+answers.size+' solved'}$('feedback').textContent=ok?'Correct. '+q[7]:'Try again. '+q[6]};
const nav=document.querySelector('nav');
function go(i){tabs(nav,i);$('title').textContent=['Propeller workbench','Practice lab','Methods & CAD'][i];$('intro').textContent=['Compare two 10 × 4.7 in propellers using University of Illinois wind-tunnel data.','Use the workbench below to solve five engineering problems.','Inspect the geometry, calculations and limits of the experiment.'][i];$('practice').hidden=i!==0;$('lab').hidden=i===2;$('source').hidden=i!==2;$('challenge').hidden=i!==1;if(i===1)ask();if(i!==2)drawChart();window.scrollTo(0,0)}
;[...nav.children].forEach((b,i)=>b.onclick=()=>go(i));$('practice').onclick=()=>go(1);$('why').onclick=()=>go(2);window.addEventListener('resize',drawChart);setMode(0)
