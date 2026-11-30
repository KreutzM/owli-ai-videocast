// Browser-side GLB authoring. Uses the repository's URDF/DAE assets, no network.
import * as T from "three";
import {ColladaLoader} from "three/addons/loaders/ColladaLoader.js";
import {GLTFExporter} from "three/addons/exporters/GLTFExporter.js";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";

let files, plan;
window.setupTeaching = (f, p) => { files = f; plan = p; };
const C = {orange:0xe47b36, cyan:0x68dce5, floor:0x172837, grid:0x385164,
  x:0xf07878, y:0x84e1a3, z:0x78a9ff, white:0xf5faff, amber:0xffc979};
const V = (p) => new T.Vector3(...p);
const world = ([x,y,z]) => [x,z,-y]; // right-handed Z-up URDF -> Y-up render world
const triple = (e,k,d="0 0 0") => (e?.getAttribute(k) ?? d).trim().split(/\s+/).map(Number);
const rad = Math.PI/180;

function stage(seconds) {
  const scene = new T.Scene(), tracks = [];
  let index = 0;
  const name = (node) => { node.name = "n" + (++index); return node; };
  const group = (parent) => {const g=name(new T.Group()); parent.add(g); return g;};
  const shape = (g,color,parent,p=[0,0,0],glow=false) => {
    const m=name(new T.Mesh(g, glow ? new T.MeshBasicMaterial({color}) :
      new T.MeshStandardMaterial({color,roughness:.65,metalness:.18})));
    m.position.set(...p); parent.add(m); return m;
  };
  const line = (points,color,parent=scene) => {
    if (points.length<2) return;
    const g=new T.BufferGeometry().setFromPoints(points.map(V));
    const o=name(new T.Line(g,new T.LineBasicMaterial({color}))); parent.add(o); return o;
  };
  const rod = (a,b,r,color,parent=scene) => {
    const delta=V(b).sub(V(a));
    if(delta.length()<1e-8) return;
    const m=shape(new T.CylinderGeometry(r,r,delta.length(),12),color,parent,V(a).addScaledVector(delta,.5).toArray(),true);
    m.quaternion.setFromUnitVectors(V([0,1,0]),delta.normalize()); return m;
  };
  const dot = (p,color,r=.025,parent=scene) => shape(new T.SphereGeometry(r,12,8),color,parent,p,true);
  const frame = (parent,len=.22) => {
    const g=group(parent);
    [[C.x,[len,0,0]],[C.y,[0,len,0]],[C.z,[0,0,len]]].forEach(([color,end])=>{
      rod([0,0,0],end,.009,color,g);
      const arrow=shape(new T.ConeGeometry(.025,.065,12),color,g,end,true);
      arrow.quaternion.setFromUnitVectors(V([0,1,0]),V(end).normalize());
    });
    return g;
  };
  const track = (o,k,t,values) => {
    const K=k==="quaternion"?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
    tracks.push(new K(o.name+"."+k,t,values.flat()));
  };
  const camera = (focus=[0,.85,0], distance=3.8, planar=false, orbit) => {
    const cam=name(new T.PerspectiveCamera(planar?35:38,16/9,.025,40)); scene.add(cam);
    const positions=[], quats=[];
    const views = orbit ?? [[0,42,distance,1.25],[.5,58,distance,1.25],[1,46,distance,1.25]];
    const ts=views.map(([time])=>time === 1 ? seconds+.1 : seconds*time);
    for(const [,angle,radius,height] of views) {
      cam.position.set(...(planar?[0,focus[1]+.28,radius]:[radius*Math.cos(angle*rad),focus[1]+height,radius*Math.sin(angle*rad)]));
      cam.lookAt(...focus); positions.push(cam.position.toArray()); quats.push(cam.quaternion.toArray());
    }
    cam.position.fromArray(positions[0]);cam.quaternion.fromArray(quats[0]);
    track(cam,"position",ts,positions);track(cam,"quaternion",ts,quats);
  };
  if(seconds>0){
    shape(new T.BoxGeometry(10,.04,7),C.floor,scene,[0,-.02,0]);
    for(let i=-8;i<=8;i++){
      line([[-4,.001,i*.25],[4,.001,i*.25]],C.grid);
      line([[i*.5,.001,-2],[i*.5,.001,2]],C.grid);
    }
  }
  return {scene,tracks,group,shape,line,rod,dot,frame,track,camera,name};
}

function robot(w, toolMarker=true) {
  const xml=new DOMParser().parseFromString(files["abb-irb2400.urdf"],"application/xml");
  if(xml.querySelector("parsererror")) throw Error("Invalid URDF");
  const loader=new ColladaLoader(), links=new Map(), pivots=[], joints=[];
  for(const link of xml.querySelectorAll("link")) {
    const id=link.getAttribute("name"), node=w.name(new T.Group());
    links.set(id,node);
    const file=link.querySelector("visual mesh")?.getAttribute("filename");
    if(!file) continue;
    if(!files[file]) throw Error("Missing mesh "+file);
    const part=loader.parse(files[file],"").scene;
    // Match the existing dissertation importer: these specific DAE meshes are Z-up.
    part.rotation.set(0,0,0);
    const meshes=[]; part.traverse(o=>{if(o.isMesh)meshes.push(o);});
    if(!meshes.length)throw Error("Empty mesh "+file);
    for(const mesh of meshes){
      w.name(mesh);
      const black=mesh.material.name?.toLowerCase().includes("black");
      mesh.material=new T.MeshStandardMaterial({color:black?0x253644:C.orange,roughness:.62,metalness:.2});
      node.add(mesh);
    }
  }
  const specs=[...xml.querySelectorAll("joint")];
  for(const j of specs){
    const parent=links.get(j.querySelector("parent").getAttribute("link"));
    const child=links.get(j.querySelector("child").getAttribute("link"));
    const pivot=w.group(parent), o=j.querySelector("origin");
    pivot.position.set(...triple(o,"xyz"));
    pivot.rotation.set(...triple(o,"rpy"),"ZYX");
    pivot.add(child);
    if(j.getAttribute("type")==="revolute"){
      const id=j.getAttribute("name"), axis=V(triple(j.querySelector("axis"),"xyz")).normalize();
      const lim=j.querySelector("limit");
      const limits=["lower","upper","velocity"].map(k=>Number(lim?.getAttribute(k)));
      if(!limits.every(Number.isFinite)||limits[2]<=0)throw Error("Invalid URDF limits: "+id);
      joints.push({id,child,axis,pivot,limits});pivots.push(pivot);
    }
  }
  joints.sort((a,b)=>a.id.localeCompare(b.id));
  if(joints.length!==6)throw Error("Expected six joints");
  const base=links.get("base_link");w.scene.add(base);base.rotation.x=-Math.PI/2;
  const tcp=w.group(links.get("tool0"));tcp.position.z=plan.tcpOffset;
  if (toolMarker) {
    w.rod([0,0,0],[0,0,plan.tcpOffset],.022,C.white,links.get("tool0"));
    w.dot([0,0,0],C.cyan,.018,tcp);
  }
  return {base,tcp,joints,pivots,links};
}

function animateRobot(w,r,id,seconds,comparison=false) {
  const poses=plan.motions[id]??plan.motions.chain;
  const sceneId=comparison?"trajectory":id;
  const times=plan.motionTimes?.[sceneId]?.[id]?.map(Math.fround);
  if(!times||times.length!==poses.length||times[0]!==0||times.length<2)
    throw Error("Missing validated keyframe times: "+sceneId+"/"+id+"; regenerate plan.py");
  const duration=times.at(-1);
  if(!(duration>0&&duration<seconds))throw Error("Keyframes exceed scene: "+sceneId);
  // Recheck the exact exported times and the URDF read by the renderer.
  for(let k=0;k<poses.length;k++){
    const dt=k?times[k]-times[k-1]:1;
    if(!(Number.isFinite(times[k])&&dt>0)||poses[k].length!==r.joints.length)
      throw Error("Invalid keyframe: "+sceneId+"/"+id+" "+k);
    for(const [i,j] of r.joints.entries()){
      const [lower,upper,velocity]=j.limits, q=poses[k][i];
      if(!Number.isFinite(q)||q<lower||q>upper)throw Error("Joint limit: "+sceneId+"/"+j.id);
      if(k){
        const delta=Math.abs(q-poses[k-1][i]);
        if(delta>=Math.PI||delta/dt>velocity+1e-8)
          throw Error("Joint velocity/keyframe arc: "+sceneId+"/"+id+" "+j.id+" frame "+k);
      }
    }
  }
  for(const [i,j] of r.joints.entries()){
    const values=poses.map(q=>new T.Quaternion().setFromAxisAngle(j.axis,q[i]).toArray());
    j.child.quaternion.fromArray(values[0]);
    w.track(j.child,"quaternion",[...times,seconds+.1],[...values,values.at(-1)]);
  }
  // Independent Python FK and rendered Three.js hierarchy must agree at sampled poses.
  const trail=plan.trails[id]??plan.trails.chain;
  for(const sample of new Set([0,Math.floor(poses.length/2),poses.length-1])){
    r.joints.forEach((j,i)=>j.child.quaternion.setFromAxisAngle(j.axis,poses[sample][i]));
    const actual=r.tcp.getWorldPosition(new T.Vector3());
    if(actual.distanceTo(V(world(trail[sample])))>1e-7)
      throw Error("Renderer/Python TCP disagreement: "+id+" sample "+sample);
  }
  r.joints.forEach((j,i)=>j.child.quaternion.setFromAxisAngle(j.axis,poses[0][i]));
  if(id==="axes"||id==="singularity"){
    r.joints.forEach((j,i)=>{
      const axis=j.axis.toArray();
      const g=w.group(j.pivot);
      w.rod(axis.map(x=>-.26*x),axis.map(x=>.26*x),.017,C.cyan,g);
      if(id==="axes"){
        const start=i*duration/6,stop=(i+1)*duration/6;
        const t=[0, Math.max(.001,start-.001),Math.max(.002,start),stop-.001,stop,seconds+.1];
        // Nondecreasing key times, including axis 1 at t=0.
        const small=[.00001,.00001,.00001], full=[1,1,1];
        const vals=i===0?[full,full,full,full,small,small]:[small,small,full,full,small,small];
        g.scale.fromArray(vals[0]);w.track(g,"scale",t,vals);
      }
    });
  }
  if(["chain","frames","fk6r","dhchain"].includes(id)){
    w.frame(r.base,.32);
    r.joints.forEach(j=>{w.frame(j.pivot,.17);w.dot([0,0,0],C.cyan,.035,j.pivot);});
    w.frame(r.tcp,.26);
    if(id==="chain"||id==="dhchain"){
      // Geometry remains recognizable but the serial axes become visually dominant.
      r.links.forEach(g=>g.children.forEach(o=>{if(o.isMesh){o.material.transparent=true;o.material.opacity=.26;}}));
    }
  }
  if(["tcp","ik6r","ptp","lin","circ","trajectory"].includes(id))w.frame(r.tcp,.22);
  if(!comparison&&["finale","ptp","lin","circ"].includes(id)){
    const trail=plan.trails[id].map(world);w.line(trail,C.cyan);
    w.dot(trail[0],C.white,.028);w.dot(trail.at(-1),C.amber,.028);
  }
  if(id==="trajectory"){
    const colors={ptp:C.white,lin:C.cyan,circ:C.amber};
    for(const [k,v] of Object.entries(plan.comparison))w.line(v.map(world),colors[k]);
  }
  if(["intro","finale"].includes(id)){
    const demo=plan.pickScene;
    const tool=r.links.get("tool0");
    const geometry=demo.geometry;
    for(const [name,{size,center}] of Object.entries(geometry.gripper)){
      w.shape(new T.BoxGeometry(...size),name==="mount"?0x9cacb9:0x394c5c,tool,center);
    }
    for(const sign of [-1,1]){
      const values=demo.jawHalfOpening.map(x=>[sign*x,0,geometry.jawZ]);
      const jaw=w.shape(new T.BoxGeometry(...geometry.jawSize),0xd6e5ed,tool,values[0]);
      w.track(jaw,"position",[...times,seconds+.1],[...values,values.at(-1)]);
    }
    const block=w.shape(new T.BoxGeometry(...geometry.pieceSize),C.amber,w.scene);
    const convert=new T.Matrix4().makeRotationX(-Math.PI/2), positions=[],rotations=[];
    for(const matrix of demo.objectFrames){
      const p=new T.Vector3(),q=new T.Quaternion(),m=new T.Matrix4().set(...matrix.flat());
      m.premultiply(convert).decompose(p,q,new T.Vector3());
      positions.push(p.toArray());rotations.push(q.toArray());
    }
    block.position.fromArray(positions[0]);block.quaternion.fromArray(rotations[0]);
    w.track(block,"position",[...times,seconds+.1],[...positions,positions.at(-1)]);
    w.track(block,"quaternion",[...times,seconds+.1],[...rotations,rotations.at(-1)]);
    for(const [name,{size:[x,y,z],center}] of Object.entries(geometry.stations)){
      const plate=name.endsWith("plate");
      w.shape(new T.BoxGeometry(x,z,y),plate?0x849daa:0x30485b,w.scene,world(center));
    }
  }
  if(id==="workspace"){
    const unit=new T.SphereGeometry(.008,5,3);
    const gs=plan.points.map(p=>unit.clone().translate(...world(p)));
    const geometry=mergeGeometries(gs);gs.forEach(g=>g.dispose());unit.dispose();
    w.shape(geometry,C.cyan,w.scene,[0,0,0],true);
  }
}

function wristAlternative(w, nominal, seconds) {
  const alternative=robot(w,plan.wristView==="split");
  alternative.joints.forEach((joint,i)=>joint.child.quaternion.setFromAxisAngle(joint.axis,plan.wristAlternative[i]));
  const tcp=nominal.tcp.getWorldPosition(new T.Vector3());
  const target=nominal.tcp.getWorldQuaternion(new T.Quaternion());
  if(tcp.distanceTo(alternative.tcp.getWorldPosition(new T.Vector3()))>1e-7 ||
     target.angleTo(alternative.tcp.getWorldQuaternion(new T.Quaternion()))>1e-6)
    throw Error("Wrist alternatives must share position and orientation");
  if(plan.wristView==="split"){
    w.scene.userData.splitView=true;
    nominal.base.userData.view="left";
    alternative.base.userData.view="right";
    w.frame(alternative.tcp,.22);
    for(const r of [nominal,alternative]){
      const joint=r.joints[4], axis=joint.axis.toArray();
      w.rod(axis.map(value=>-.16*value),axis.map(value=>.16*value),.012,C.white,joint.pivot);
    }
    for(const name of ["link_4","link_5","link_6"]){
      for(const child of alternative.links.get(name).children){
        if(child.isMesh) child.material.color.setHex(C.cyan);
      }
    }
    const focus=[tcp.x-.21,tcp.y-.07,tcp.z];
    const common=[[0,55,2.18,.54],[.44,55,2.18,.54]];
    w.camera(focus,2.18,false,[...common,[1,60,2.18,.54]]);
    w.camera(focus,2.18,false,[...common,[1,94,2.18,.54]]);
    return;
  }
  const hidden=[.00001,.00001,.00001], shown=[1,1,1];
  for(const [name,link] of alternative.links){
    for(const mesh of link.children.filter(child=>child.isMesh)){
      if(!["link_4","link_5","link_6"].includes(name)){mesh.removeFromParent();continue;}
      mesh.material.color.setHex(C.cyan);
      mesh.material.transparent=true;
      mesh.material.opacity=.46;
      mesh.scale.fromArray(hidden);
      w.track(mesh,"scale",[0,seconds*.21,seconds*.27,seconds+.1],[hidden,hidden,shown,shown]);
    }
  }
}

function planar(w,id,seconds){
  const origin=[-.85,.48,0], l1=1., l2=.7;
  const configuration=(q1,q2,color)=>{
    const g=w.group(w.scene);g.position.set(...origin);
    const a=w.group(g), b=w.group(a);b.position.x=l1;
    w.rod([0,0,0],[l1,0,0],.065,color,a);
    w.rod([0,0,0],[l2,0,0],.055,color,b);
    w.dot([0,0,0],C.white,.085,a);w.dot([0,0,0],C.white,.075,b);
    w.dot([l2,0,0],C.cyan,.055,b);
    a.rotation.z=q1;b.rotation.z=q2;
    return {a,b};
  };
  if(id==="ik2r"){
    const x=1.1,y=.55,c=(x*x+y*y-l1*l1-l2*l2)/(2*l1*l2);
    for(const [sign,color] of [[1,C.orange],[-1,C.z]]){
      const q2=sign*Math.acos(c),q1=Math.atan2(y,x)-Math.atan2(l2*Math.sin(q2),l1+l2*Math.cos(q2));
      configuration(q1,q2,color);
    }
    w.dot([origin[0]+x,origin[1]+y,0],C.amber,.075);
  }else{
    const {a,b}=configuration(35*rad,55*rad,C.orange);
    const qs=[[35,55],[60,30],[20,85],[35,55]];
    const ts=[0,seconds*.3,seconds*.65,seconds+.1];
    for(const [i,o] of [a,b].entries())
      w.track(o,"quaternion",ts,qs.map(q=>new T.Quaternion().setFromAxisAngle(V([0,0,1]),q[i]*rad).toArray()));
  }
  w.rod(origin,[origin[0]+2,origin[1],0],.009,C.x);
  w.rod(origin,[origin[0],origin[1]+1.7,0],.009,C.y);
  w.camera([0,1.05,0],4.6,true);
}

function dh(w,seconds){
  // Generic classical DH example, independent of the ABB dimensions.
  const base=w.group(w.scene);base.position.set(-.48,.65,0);
  base.rotation.x=-Math.PI/2;
  w.frame(base,.38);
  const moving=w.group(base);w.frame(moving,.38);w.dot([0,0,0],C.cyan,.035,moving);
  const m=new T.Matrix4(),rz=new T.Matrix4().makeRotationZ(35*rad);
  const stages=[new T.Matrix4(),rz.clone(),rz.clone().multiply(new T.Matrix4().makeTranslation(0,0,.38)),
    rz.clone().multiply(new T.Matrix4().makeTranslation(0,0,.38)).multiply(new T.Matrix4().makeTranslation(.65,0,0))];
  stages.push(stages.at(-1).clone().multiply(new T.Matrix4().makeRotationX(65*rad)));
  const positions=[], rotations=[];
  for(const stage of stages){const p=new T.Vector3(),q=new T.Quaternion();m.copy(stage).decompose(p,q,new T.Vector3());
    positions.push(p.toArray());rotations.push(q.toArray());}
  w.line(positions,C.cyan,base);
  const times=[0,seconds*.2,seconds*.4,seconds*.6,seconds*.8,seconds+.1];
  w.track(moving,"position",times,[...positions,positions.at(-1)]);
  w.track(moving,"quaternion",times,[...rotations,rotations.at(-1)]);
  w.camera([-.23,.98,-.08],2.12,false,[[0,45,2.12,.68],[.48,53,2.06,.73],[1,62,2.14,.7]]);
}

window.exportTeachingScene=async(id)=>{
  const [,seconds]=plan.scenes.find(s=>s[0]===id);
  const w=stage(seconds);
  if(id==="fk2r"||id==="ik2r")planar(w,id,seconds);
  else if(id==="dh")dh(w,seconds);
  else if(id==="trajectory"){
    for(const [i,name] of ["ptp","lin","circ"].entries()){
      const r=robot(w);
      animateRobot(w,r,name,seconds,true);
      // Translate entire model after the independent FK comparison, keeping its local axes.
      const offset=(i-1)*2.5;
      r.base.position.x=offset;
      const trail=plan.trails[name].map(p=>{const v=world(p);v[0]+=offset;return v;});
      w.line(trail,[C.white,C.cyan,C.amber][i]);
      w.dot(trail[0],C.white,.025);w.dot(trail.at(-1),C.amber,.025);
    }
    w.camera([.4,.85,0],6.9,true);
  }
  else{
    const pick=["intro","finale"].includes(id);
    const r=robot(w,!pick);
    animateRobot(w,r,id,seconds);
    if(pick){
      w.camera([.36,.87,0],3.6,false,[[0,59,3.85,1.05],[.27,55,3.56,.93],
        [.54,51,3.31,.9],[.78,48,3.3,1.0],[1,46,3.56,1.15]]);
      w.camera([.78,1.09,0],1.25,false,[[0,18,1.28,.42],[.45,20,1.24,.40],
        [1,24,1.26,.40]]);
    }else if(id==="ik6r"){
      wristAlternative(w,r,seconds);
      if(plan.wristView!=="split"){
        const [x,y,z]=world(plan.trails.ik6r[0]);
        w.camera([x-.26,y-.09,z],2.05,false,[[0,52,2.35,.71],[.48,64,1.96,.76],[1,76,2.03,.83]]);
      }
    }else{
      w.camera([0,.85,0],id==="workspace"?5.2:id==="axes"?3.25:3.65);
    }
  }
  const clip=new T.AnimationClip("Lehrszene",-1,w.tracks);
  const buffer=await new GLTFExporter().parseAsync(w.scene,{binary:true,animations:[clip]});
  const bytes=new Uint8Array(buffer);let out="";
  for(let i=0;i<bytes.length;i+=32768)out+=String.fromCharCode(...bytes.subarray(i,i+32768));
  return btoa(out);
};
