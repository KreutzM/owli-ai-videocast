// Aufruf aus dem Repository-Stamm mit Node 22+.
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const resolveVideo = createRequire(resolve('video/package.json')).resolve;
const T = await import(pathToFileURL(resolveVideo('three').replace(/three\.cjs$/, 'three.module.js')));
const {GLTFExporter} = await import(pathToFileURL(resolveVideo('three/addons/exporters/GLTFExporter.js')));
globalThis.FileReader = class {
  async readAsArrayBuffer(blob) { this.result = await blob.arrayBuffer(); this.onloadend?.(); }
};
const timingFile = process.argv[2];
const out = timingFile ? 'data/scene-assets/ahrus-en' : 'data/scene-assets/ahrus';
await mkdir(out, {recursive: true});
const teal = 0x55d6c5, amber = 0xf5b462, stone = 0x819598, white = 0xe6e1d3;
const V = (x,y,z) => new T.Vector3(x,y,z);
let root, tracks, serial;
function part(parent, geo, color, x,y,z) {
  const m = new T.Mesh(geo,new T.MeshStandardMaterial({color,roughness:.78}));
  m.name='mesh'+serial++; m.position.set(x,y,z);parent.add(m);return m;
}
function box(p,c,x,y,z,w,h,d){return part(p,new T.BoxGeometry(w,h,d),c,x,y,z);}
function ball(p,c,x,y,z,r){return part(p,new T.SphereGeometry(r,24,16),c,x,y,z);}
function rod(p,c,a,b,r=.035){
  const mid=a.clone().lerp(b,.5), axis=b.clone().sub(a);
  const obj=part(p,new T.CylinderGeometry(r,r,axis.length(),14),c,mid.x,mid.y,mid.z);
  obj.quaternion.setFromUnitVectors(V(0,1,0),axis.normalize());return obj;
}
function group(x=0,y=0,z=0){const g=new T.Group();g.name='group'+serial++;g.position.set(x,y,z);root.add(g);return g;}
function animate(obj,prop,times,values){
  const K=prop==='quaternion'?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
  tracks.push(new K(obj.name+'.'+prop,times,values.flat()));
}
function yaw(obj,angles,times=[0,3,5,9,12]){
  animate(obj,'quaternion',times,angles.map(a=>new T.Quaternion().setFromAxisAngle(V(0,1,0),a).toArray()));
}
function person(x,z){
  const p=group(x,0,z);part(p,new T.CapsuleGeometry(.27,.62,8,18),0x547988,0,.65,0);
  ball(p,0xe6bf99,0,1.48,0,.29); ball(p,0xe2b78c,.27,1.46,0,.075);
  return p;
}
function ray(parent,c,a,b,dashed=false){
  if(!dashed){rod(parent,c,a,b);return;}
  for(let i=0;i<12;i++)rod(parent,c,a.clone().lerp(b,i/12),a.clone().lerp(b,(i+.62)/12));
}
function reflection(tilt,rough=false,turnTimes){
  person(0,3.6);const wall=group(0,0,0);box(wall,stone,0,1.16,-.09,4.6,2.32,.18);
  const reflected=group(0,1.46,0);const angles=tilt?[0,0,.48,.48,0]:[0,0,0,0,0];
  // Die glatte Wand dreht sich zum gesprochenen „also schräg“.
  const times=turnTimes ?? (tilt && !rough ? [0,9.6,11.27,18.4,20] : [0,3,5,9,12]);
  yaw(wall,angles,times);yaw(reflected,angles.map(a=>a*2),times);
  ray(root,teal,V(0,1.46,3.3),V(0,1.46,.015));
  ray(reflected,amber,V(0,0,.022),V(0,0,3.3),true);
  if(rough){
    for(let i=0;i<13;i++)for(let j=0;j<6;j++)ball(wall,0x97a8a4,(i-6)*.32,.25+j*.35,.016,.09+.04*Math.abs(Math.sin(i*7+j)));
    for(const a of [-.73,-.32,.36,.8])ray(reflected,amber,V(0,0,.025),V(2.5*Math.sin(a),.3,2.5*Math.cos(a)),true);
  }
  const marker=ball(reflected,amber,0,0,.03,.092);
  animate(marker,'position',[0,1.4,2.9,3],[[0,0,.03],[0,0,.03],[0,0,3.3],[0,0,3.3]]);
  const send=ball(root,teal,0,1.46,3.3,.085);
  animate(send,'position',[0,1.4,3],[[0,1.46,3.3],[0,1.46,.03],[0,1.46,.03]]);
}
function corridor(){
  for(const [x,z,w,d] of [[-2.3,-1.45,.16,2.3],[-2.3,2.1,.16,1.1],[2.4,.4,.16,5.8],[-3.2,-.38,1.9,.18],[-3.2,1.47,1.9,.18]]){
    box(root,stone,x,.88,z,w,1.76,d);box(root,0xb9c8bf,x,1.79,z,w+.035,.09,d+.035);
  }
  person(.25,2.35);
  const pulse=ball(root,teal,.25,1.46,2.1,.1);
  animate(pulse,'position',[0,2,4,7,10],[[.25,1.46,2.1],[2.25,1.46,1],[.25,1.46,2.1],[-3.7,1.46,.55],[.25,1.46,2.1]]);
}
function landscape(times){
  box(root,stone,0,1.15,-1.1,4.8,2.3,.15);
  for(let i=0;i<11;i++){const a=i*2.4;ball(root,0x7b9c69,1.25+.36*Math.sin(a),.65+.4*Math.cos(a),.67+.28*Math.cos(a*.8),.32);}
  const pivot=group(0,1.25,3.8);ball(pivot,white,0,0,0,.15);
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4,r=4.65*Math.tan(2.5*Math.PI/180);
    rod(pivot,teal,V(0,0,0),V(r*Math.cos(a),r*Math.sin(a),-4.65),.012);
  }
  yaw(pivot,[.36,.36,-.39,-.39,.36],times);
}
function triangle(times=[0,6.22,7.79,20.4,22]){
  person(0,3.3);const a=V(0,1.4,3),b=V(.8,1.4,3),target=V(1.25,1.4,-1.4);
  rod(root,stone,V(target.x,0,target.z),V(target.x,2,target.z),.19);
  rod(root,white,a,b);ray(root,teal,a,target);ray(root,amber,b,target,true);
  const marker=ball(root,amber,a.x,a.y,a.z,.11);animate(marker,'position',times,[a,a,b,b,a].map(p=>p.toArray()));
}
function array(){
  const p=group(0,1.15,.7);
  for(let q=-2;q<=2;q++)for(let r=-2;r<=2;r++)if(Math.abs(q+r)<=2){
    const x=.54*(q+r/2),y=.468*r;
    rod(p,0x95a5a0,V(x,y,-.15),V(x,y,.08),.24);
    rod(p,0x37454b,V(x,y,.085),V(x,y,.095),.18);
  }
  rod(p,0x3f5962,V(0,0,-.45),V(0,0,-.2),1.36);
  yaw(p,[-.48,-.18,.2,.28,-.48]);
}
function carry(mode){
  person(0,2.6);
  const start=mode==='kopf'?V(0,1.62,2.30):mode==='brust'?V(0,.98,2.29):V(.46,.95,1.98);
  rod(root,0x547988,V(.17,1.09,2.58),V(.46,.95,1.98),.085);
  rod(root,white,V(-.24,.85,2.42),V(-.53,.04,1.05),.025);
  box(root,stone,0,.94,-1.55,4.4,1.87,.16);
  const pivot=group(start.x,start.y,start.z);
  box(pivot,0x39494e,0,0,0,.20,.14,.25);
  rod(pivot,teal,V(0,0,-.12),V(0,0,-3.45),.025);
  yaw(pivot,[-.19,-.19,.24,.24,-.19]);
}
const models=[
  ...['kopf','brust','hand'].map(mode=>[mode,()=>carry(mode),[3.6,2.8,6.1],[0,.93,1.2]]),
  ['durchgang',corridor,[5.8,5.9,8.8],[0,.7,.45]],
  ['echo',()=>reflection(false),[5.3,4.4,7.4],[0,.85,1.4]],
  ['reflexion',times=>reflection(true,false,times),[5.3,4.4,7.4],[0,.85,1.4]],
  ['streuung',()=>reflection(true,true),[5.3,4.4,7.4],[0,.85,1.4]],
  ['scan',landscape,[4.8,5.3,8.1],[0,.85,1.1]],
  ['triangulation',triangle,[3.7,5.5,7.5],[.55,.85,.8]],
  ['array',array,[1.5,2.25,4.95],[0,1.15,.7]],
];
const jobs = timingFile ? Object.entries(JSON.parse(await readFile(timingFile,'utf8'))).map(([name,{model,timesMs}])=>{
  const modelSpec=models.find(([id])=>id===model);
  if(!/^[a-z0-9-]+$/.test(name) || !modelSpec ||
      !['reflexion','scan','triangulation'].includes(model) ||
      !Array.isArray(timesMs) || timesMs.length!==5 || timesMs[0]!==0 ||
      timesMs.some((ms,i)=>!Number.isSafeInteger(ms) || (i>0 && ms<=timesMs[i-1]))) {
    throw new Error('Invalid animation timing for '+name);
  }
  const [,build,eye,look]=modelSpec;
  return [name,()=>build(timesMs.map(ms=>ms/1000)),eye,look];
}) : models;
for(const [name,build,eye,look] of jobs){
  root=new T.Scene();tracks=[];serial=0;
  box(root,0x314852,0,-.16,1,10,.25,8.5);
  for(let i=-4;i<=4;i++)box(root,0x3c5560,i,-.031,1,.012,.009,8.4);
  for(let i=-3;i<=5;i++)box(root,0x3c5560,0,-.031,i,9.9,.009,.012);
  build();
  const camera=new T.PerspectiveCamera(38,16/9,.1,100);
  camera.position.set(...eye);camera.lookAt(...look);root.add(camera);
  const clips=tracks.map((track,i)=>new T.AnimationClip('Bewegung'+i,-1,[track]));
  const bytes=await new GLTFExporter().parseAsync(root,{binary:true,animations:clips});
  await writeFile(resolve(out,name+'.glb'),Buffer.from(bytes));
}
