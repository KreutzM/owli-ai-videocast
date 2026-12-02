// Browser-side GLB authoring. Uses the repository's URDF/DAE assets, no network.
import * as T from "three";
import {ColladaLoader} from "three/addons/loaders/ColladaLoader.js";
import {GLTFExporter} from "three/addons/exporters/GLTFExporter.js";
import {fitFraming} from "./framing.mjs";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";

let files, plan;
window.setupTeaching = (f, p) => { files = f; plan = p; };
const C = {orange:0xe47b36, cyan:0x68dce5, floor:0x172837, grid:0x385164,
  x:0xf07878, y:0x84e1a3, z:0x78a9ff, white:0xf5faff, amber:0xffc979};
const V = (p) => new T.Vector3(...p);
const world = ([x,y,z]) => [x,z,-y]; // right-handed Z-up URDF -> Y-up render world
const triple = (e,k,d="0 0 0") => (e?.getAttribute(k) ?? d).trim().split(/\s+/).map(Number);
const rad = Math.PI/180;

function stage(seconds, floor=true) {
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
  const label = (parent,text,p,color=C.white,options={}) => {
    const g=group(parent);
    g.position.set(...p);
    g.userData.projectedLabel={text,color:'#'+color.toString(16).padStart(6,'0'),...options};
    return g;
  };
  const frame = (parent,len=.22,letters=false) => {
    const g=group(parent);
    [[C.x,[len,0,0],"X"],[C.y,[0,len,0],"Y"],[C.z,[0,0,len],"Z"]].forEach(([color,end,axis])=>{
      rod([0,0,0],end,.009,color,g);
      const arrow=shape(new T.ConeGeometry(.025,.065,12),color,g,end,true);
      arrow.quaternion.setFromUnitVectors(V([0,1,0]),V(end).normalize());
      if(letters)label(g,axis,end.map(v=>v*1.34),color);
    });
    return g;
  };
  const track = (o,k,t,values,interpolation) => {
    const K=k==="quaternion"?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
    tracks.push(new K(o.name+"."+k,t,values.flat(),interpolation));
  };
  const visibleDuring = (object, start=0, end=seconds) => {
    const full=object.scale.toArray(), hidden=full.map(size=>size*.00001);
    const initial=start===0?full:hidden;
    const times=[0], values=[initial];
    if(start>0){
      times.push(Math.max(start/2,start-.001),start);
      values.push(hidden,full);
    }
    if(end<seconds){
      times.push(end,end+.001);
      values.push(full,hidden);
    }
    times.push(seconds+.1);
    values.push(values.at(-1));
    object.scale.fromArray(initial);
    track(object,"scale",times,values);
  };
  const stepVisible = (object, start, end=seconds+.1) => {
    const full=object.scale.toArray(), hidden=full.map(size=>size*.00001);
    object.scale.fromArray(start===0?full:hidden);
    const times=start===0?[0,end]:[0,start,end];
    const values=start===0?[full,hidden]:[hidden,full,hidden];
    track(object,"scale",times,values,T.InterpolateDiscrete);
  };
  const camera = (focus=[0,.85,0], distance=3.8, planar=false, orbit, discrete=false) => {
    const cam=name(new T.PerspectiveCamera(planar?35:38,16/9,.025,40)); scene.add(cam);
    const positions=[], quats=[];
    const views = orbit ?? [[0,42,distance,1.25],[.5,58,distance,1.25],[1,46,distance,1.25]];
    const ts=views.map(([time])=>time === 1 ? seconds+.1 : seconds*time);
    for(const [,angle,radius,height,anchor] of views) {
      const aim=anchor??focus;
      cam.position.set(...(planar?[0,aim[1]+.28,radius]:[(anchor?.[0]??0)+radius*Math.cos(angle*rad),
        aim[1]+height,(anchor?.[2]??0)+radius*Math.sin(angle*rad)]));
      cam.lookAt(...aim); positions.push(cam.position.toArray()); quats.push(cam.quaternion.toArray());
    }
    cam.position.fromArray(positions[0]);cam.quaternion.fromArray(quats[0]);
    const interpolation=discrete?T.InterpolateDiscrete:undefined;
    track(cam,"position",ts,positions,interpolation);track(cam,"quaternion",ts,quats,interpolation);
    return cam;
  };
  if(floor){
    shape(new T.BoxGeometry(10,.04,7),C.floor,scene,[0,-.02,0]);
    for(let i=-8;i<=8;i++){
      line([[-4,.001,i*.25],[4,.001,i*.25]],C.grid);
      line([[i*.5,.001,-2],[i*.5,.001,2]],C.grid);
    }
  }
  return {scene,tracks,group,shape,line,rod,dot,frame,label,visibleDuring,stepVisible,track,camera,name};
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

function animateRobot(w,r,id,seconds,comparison=false,kinematicsOnly=false) {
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
  if(kinematicsOnly)return;
  if(id==="axes"||id==="singularity"){
    r.joints.forEach((j,i)=>{
      if(plan.production&&id==="singularity"&&i!==3&&i!==5)return;
      const axis=j.axis.toArray();
      const g=w.group(j.pivot);
      const extent=plan.production&&id==="singularity"?(i===3?.38:.28):.26;
      const color=plan.production&&id==="singularity"&&i===5?C.amber:C.cyan;
      w.rod(axis.map(x=>-extent*x),axis.map(x=>extent*x),.017,color,g);
      if(plan.production)w.label(g,`A${i+1}`,axis.map(x=>x*extent*1.25),color);
      if(id==="singularity" && plan.visualReview)w.visibleDuring(g,0,plan.cues.singularity[0]/1000);
      if(id==="axes"){
        const boundaries=plan.cues?.axes;
        const start=boundaries?boundaries[i]/1000:i*duration/6;
        const stop=boundaries?boundaries[i+1]/1000:(i+1)*duration/6;
        w.visibleDuring(g,start,stop);
      }
    });
  }
  if(!plan.production&&["chain","frames","fk6r","dhchain"].includes(id)){
    w.frame(r.base,.32);
    r.joints.forEach(j=>{w.frame(j.pivot,.17);w.dot([0,0,0],C.cyan,.035,j.pivot);});
    w.frame(r.tcp,.26);
    if(id==="chain"||id==="dhchain"){
      // Geometry remains recognizable but the serial axes become visually dominant.
      r.links.forEach(g=>g.children.forEach(o=>{if(o.isMesh){o.material.transparent=true;o.material.opacity=.26;}}));
    }
  }
  if(["tcp","ik6r","ptp","lin","circ","trajectory"].includes(id))w.frame(r.tcp,.22,plan.production&&id==="tcp");
  if(!comparison&&(["ptp","lin","circ"].includes(id)||(id==="finale"&&!plan.production))){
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
    r.cell=[block];
    for(const [name,{size:[x,y,z],center}] of Object.entries(geometry.stations)){
      const plate=name.endsWith("plate");
      r.cell.push(w.shape(new T.BoxGeometry(x,z,y),plate?0x849daa:0x30485b,w.scene,world(center)));
    }
  }
  if(id==="workspace"){
    const unit=new T.SphereGeometry(.008,5,3);
    const layers=plan.production?5:1;
    for(let index=0;index<layers;index++){
      const begin=Math.floor(plan.points.length*index/layers);
      const end=Math.floor(plan.points.length*(index+1)/layers);
      const gs=plan.points.slice(begin,end).map(p=>unit.clone().translate(...world(p)));
      if(!gs.length)continue;
      const geometry=mergeGeometries(gs);
      gs.forEach(g=>g.dispose());
      const pointCloud=w.shape(geometry,C.cyan,w.scene,[0,0,0],true);
      if(layers>1)w.visibleDuring(pointCloud,seconds*(.13+.095*index));
    }
    if(plan.production)w.dot(world(plan.points[0]),C.amber,.022);
    unit.dispose();
  }
}

function productionRobotGraphics(w,r,id,seconds){
  const accent=plan.finalVisual?Number.parseInt(plan.factorAccent.slice(1),16):C.amber;
  if(["chain","fk6r"].includes(id)){
    const split=(id==="fk6r" && plan.visualReview ? plan.visualReview.fk6r[0][0] : plan.cues?.chain?.[0]??seconds*180)/1000;
    for(const link of r.links.values()){
      for(const mesh of link.children.filter(child=>child.isMesh)){
        const faded=w.name(mesh.clone());
        faded.material=mesh.material.clone();
        faded.material.transparent=true;
        faded.material.opacity=.23;
        link.add(faded);
        w.visibleDuring(mesh,0,split);
        w.visibleDuring(faded,split);
      }
    }
    r.joints.forEach((joint,i)=>{
      const pivot=w.group(joint.pivot);
      w.dot([0,0,0],C.cyan,.024,pivot);
      w.label(pivot,`A${i+1}`,[0,.08,.03],C.cyan);
      w.visibleDuring(pivot,split);
      const next=r.joints[i+1];
      if(next){
        const link=w.group(joint.child);
        w.rod([0,0,0],next.pivot.position.toArray(),.017,C.cyan,link);
        w.visibleDuring(link,split);
      }
    });
  }
  if(id==="fk6r" && plan.visualReview){
    const beats=plan.visualReview.fk6r.map(([at])=>at/1000);
    const switchTimes=plan.fk6rFactorMs.map(at=>at/1000);
    r.joints.forEach((joint,i)=>{
      const marker=w.group(joint.pivot);
      w.frame(marker,.24,true);
      w.dot([0,0,0],accent,.049,marker);
      if(plan.finalVisual)w.stepVisible(marker,switchTimes[i],switchTimes[i+1]);
      else w.visibleDuring(marker,switchTimes[i],switchTimes[i+1]);
    });
    const point=w.group(r.tcp);
    w.frame(point,.27,true);
    w.label(point,"TCP",[0,.13,.09],C.cyan);
    w.visibleDuring(point,beats[8]);
    if(plan.finalVisual){
      const toolFocus=w.dot([0,0,0],accent,.059,r.tcp);
      w.stepVisible(toolFocus,beats[8],beats[9]);
    }
    const active=w.group(r.joints[2].pivot);
    w.dot([0,0,0],accent,.053,active);
    if(plan.finalVisual)w.stepVisible(active,beats[9],beats[10]);
    else w.visibleDuring(active,beats[9],beats[10]);
  }
  if(id==="tcp" && plan.visualReview){
    const point=w.group(w.scene);
    const [x,y,z]=world(plan.trails.tcp[0]);
    point.position.set(x,y,z);
    w.dot([0,0,0],C.amber,.026,point);
    w.line([[0,-.52,0],[0,0,0]],C.amber,point);
    w.visibleDuring(point,plan.visualReview.tcp[0][0]/1000);
  }
  if(id==="singularity" && plan.visualReview){
    const joint=r.joints[3], axis=joint.axis.toArray();
    const common=w.group(joint.pivot);
    const guide=w.rod(axis.map(x=>-.15*x),axis.map(x=>.89*x),.012,C.amber,common);
    if(plan.finalVisual){
      const q=plan.motions.singularity.at(-1), reach=plan.motionTimes.singularity.singularity.at(-1);
      if(Math.abs(q[4])>1e-10) throw Error("Common axis requires q5=0");
      for(const [index,j] of r.joints.entries()) j.child.quaternion.setFromAxisAngle(j.axis,q[index]);
      const first=w.scene.getObjectByName(joint.pivot.name);
      const sixth=r.joints[5];
      const d4=V(axis).applyQuaternion(first.getWorldQuaternion(new T.Quaternion()));
      const d6=sixth.axis.clone().applyQuaternion(sixth.pivot.getWorldQuaternion(new T.Quaternion()));
      const separation=sixth.pivot.getWorldPosition(new T.Vector3()).sub(first.getWorldPosition(new T.Vector3()));
      if(d6.cross(d4).length()>1e-7||separation.cross(d4).length()>1e-7) throw Error("Wrist axes are not coaxial");
      r.joints.forEach((j,i)=>j.child.quaternion.setFromAxisAngle(j.axis,plan.motions.singularity[0][i]));
      guide.userData.lessonOverlay=true;
      w.label(common,"A4 / A6",axis.map(x=>.58*x),C.amber,{required:true,fontSize:27,below:true});
      w.stepVisible(common,Math.max(reach,plan.cues.singularity[0]/1000));
    }else{
      w.label(common,"A4 / A6",axis.map(x=>.94*x),C.amber);
      w.visibleDuring(common,plan.cues.singularity[0]/1000);
    }
    r.axisGuide=common;
  }
  if(id==="frames"){
    const base=w.frame(r.base,plan.visualReview ? .40 : .32,true);
    w.label(base,"Welt / Basis",[.18,0,.14]);
    const beats=plan.visualReview?.frames?.map(([at])=>at/1000);
    w.visibleDuring(base,0,beats?.[2]??seconds*.47);
    const shoulder=w.frame(r.joints[1].pivot,.24,true);
    w.label(shoulder,"A2",[0,.15,.12]);
    w.visibleDuring(shoulder,beats?.[2]??seconds*.30,beats?.[4]??seconds*.69);
    const tool=w.frame(r.tcp,.28,true);
    w.label(tool,"Werkzeug",[0,.11,.10]);
    w.visibleDuring(tool,beats?.[3]??seconds*.55);
  }
  if(id==="tcp"){
    w.label(r.links.get("tool0"),"tool0",[0,.09,-.02]);
    w.label(r.tcp,"TCP",[0,.09,0],C.cyan);
  }
  if(id==="limits"){
    w.rod([0,0,0],[0,0,.55],.016,C.cyan,r.base);
    w.label(r.base,"A1",[0,0,.61],C.cyan);
  }
  if(id==="dhchain"){
    r.links.forEach(link=>link.children.forEach(child=>{
      if(child.isMesh){child.material.transparent=true;child.material.opacity=.25;}
    }));
    const convert=new T.Matrix4().makeRotationX(-Math.PI/2);
    const attach=(matrix)=>{
      const group=w.group(w.scene);
      new T.Matrix4().set(...matrix.flat()).premultiply(convert)
        .decompose(group.position,group.quaternion,group.scale);
      return group;
    };
    const urdf=w.frame(r.joints[3].pivot,.26,true);
    w.label(urdf,"URDF",[-.12,-.17,.21]);
    w.visibleDuring(urdf,0,seconds*.61);
    const dh=w.frame(attach(plan.dhFrames[2]),.27,true);
    w.label(dh,"DH 3",[.12,.17,.17]);
    w.visibleDuring(dh,seconds*.24,seconds*.61);
    const tcp=w.frame(attach(plan.tcpFrame),.30,true);
    w.label(tcp,"gemeinsamer TCP",[0,.12,.16]);
    w.visibleDuring(tcp,seconds*.61);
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
    if(plan.production&&plan.cues?.ik6r){
      const ghost=robot(w,false);
      ghost.base.userData.view="left";
      ghost.joints.forEach((joint,i)=>joint.child.quaternion.setFromAxisAngle(joint.axis,plan.wristAlternative[i]));
      for(const [name,link] of ghost.links){
        for(const mesh of link.children.filter(child=>child.isMesh)){
          // Display the differing wrist parts without drawing the coincident forearm twice.
          if(!["link_5","link_6"].includes(name)){
            mesh.removeFromParent();
            continue;
          }
          mesh.material.color.setHex(C.cyan);
          mesh.material.transparent=true;
          mesh.material.opacity=.46;
          mesh.material.depthWrite=false;
        }
      }
      w.visibleDuring(ghost.base,...plan.cues.ik6r.map(ms=>ms/1000));
    }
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
    return alternative;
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
      const arm=configuration(q1,q2,color);
      if(plan.production){
        w.label(arm.b,sign>0?"A":"B",[0,.19,0],color);
        w.visibleDuring(arm.a,sign>0?0:seconds*.15,seconds*.59);
      }
    }
    w.dot([origin[0]+x,origin[1]+y,0],C.amber,.075);
    if(plan.production){
      const reach=w.group(w.scene);
      for(const [radius,color] of [[l1+l2,C.cyan],[Math.abs(l1-l2),C.z]]){
        w.shape(new T.TorusGeometry(radius,.007,6,96),color,reach,origin,true);
      }
      w.label(reach,"0,30 m",[origin[0]-.33,origin[1]-.12,0],C.z);
      w.label(reach,"1,70 m",[origin[0],origin[1]+1.79,0],C.cyan);
      w.dot([origin[0]+1.93,origin[1]+.45,0],C.x,.057,reach);
      w.label(reach,"Ziel außerhalb",[origin[0]+1.93,origin[1]+.64,0],C.x);
      w.visibleDuring(reach,seconds*.45);
    }
  }else{
    const {a,b}=configuration(35*rad,55*rad,C.orange);
    const qs=plan.production?[[35,55],[55,27],[35,55],[35,55]]:[[35,55],[60,30],[20,85],[35,55]];
    const ts=plan.production?[0,seconds*.32,seconds*.54,seconds+.1]:[0,seconds*.3,seconds*.65,seconds+.1];
    for(const [i,o] of [a,b].entries())
      w.track(o,"quaternion",ts,qs.map(q=>new T.Quaternion().setFromAxisAngle(V([0,0,1]),q[i]*rad).toArray()));
    if(plan.production){
      const guides=w.group(w.scene);
      const projectedX=w.group(guides), projectedY=w.group(guides);
      w.rod([0,0,0],[1,0,0],.007,C.x,projectedX);
      w.rod([0,0,0],[0,1,0],.007,C.y,projectedY);
      const samples=[];
      for(let step=0;step<3;step++){
        for(let i=0;i<70;i++){
          const u=i/70;
          const a=(qs[step][0]+u*(qs[step+1][0]-qs[step][0]))*rad;
          const b=(qs[step][1]+u*(qs[step+1][1]-qs[step][1]))*rad;
          samples.push([ts[step]+u*(ts[step+1]-ts[step]),
            Math.cos(a)*l1+Math.cos(a+b)*l2,Math.sin(a)*l1+Math.sin(a+b)*l2]);
        }
      }
      samples.push([ts.at(-1),Math.cos(35*rad)*l1,Math.sin(35*rad)*l1+l2]);
      const clock=samples.map(([time])=>time);
      w.track(projectedX,"position",clock,samples.map(([,x,y])=>[origin[0],origin[1]+y,0]));
      w.track(projectedX,"scale",clock,samples.map(([,x])=>[x,1,1]));
      w.track(projectedY,"position",clock,samples.map(([,x])=>[origin[0]+x,origin[1],0]));
      w.track(projectedY,"scale",clock,samples.map(([,,y])=>[1,y,1]));
      w.visibleDuring(guides,(plan.cues?.fk2r?.[0]??seconds*310)/1000);
    }
  }
  w.rod(origin,[origin[0]+2,origin[1],0],.009,C.x);
  w.rod(origin,[origin[0],origin[1]+1.7,0],.009,C.y);
  if(plan.production){
    w.label(w.scene,"X",[origin[0]+2.07,origin[1]-.09,0],C.x);
    w.label(w.scene,"Y",[origin[0]-.07,origin[1]+1.72,0],C.y);
  }
  if(plan.production&&id==="ik2r")w.camera([-.52,.58,0],6.6,true);
  else w.camera([0,1.05,0],4.6,true);
}

function dhOperationViews(w,base,stages,moving,seconds,parameters,cues){
  const accent=Number.parseInt(plan.factorAccent.slice(1),16);
  const vectors=[[1,0,0],[0,1,0],[0,0,1]];
  function arrow(parent,from,to,color,radius){
    w.rod(from,to,radius,color,parent);
    const tip=w.shape(new T.ConeGeometry(radius*2.7,.095,14),color,parent,to,true);
    tip.quaternion.setFromUnitVectors(V([0,1,0]),V(to).sub(V(from)).normalize());
  }
  vectors.forEach((v,i)=>{
    const end=v.map(component=>component*.68);
    const color=[C.x,C.y,C.z][i];
    arrow(moving,[0,0,0],end,color,.015);
    w.label(moving,"XYZ"[i],v.map(component=>component*.827),color,
      {fontSize:29,required:true,screenOffset:[0,0]});
  });
  w.dot([0,0,0],C.cyan,.039,moving);
  const {thetaDeg,dM,aM,alphaDeg}=parameters;
  const values=[`θ = ${thetaDeg}°`,`d = ${dM.toFixed(2)} m`,`a = ${aM.toFixed(2)} m`,`α = ${alphaDeg}°`];
  const axisIndices=[2,2,0,0];
  const aimPoints=stages.map(matrix=>new T.Vector3().setFromMatrixPosition(matrix).applyMatrix4(base.matrixWorld));
  const setup=[0,46,1.55,.65,aimPoints[0].toArray()];
  const camera=[setup];
  for(let i=0;i<4;i++){
    const begin=cues[i]/1000, end=(cues[i+1]??seconds*1000)/1000;
    const previous=w.group(base);
    previous.applyMatrix4(stages[i]);
    // Six short independent dashes per axis distinguish the reference frame in depth.
    for(const vector of vectors){
      for(let j=0;j<6;j++){
        const from=vector.map(value=>value*(.06+j*.100)), to=vector.map(value=>value*(.113+j*.100));
        w.rod(from,to,.010,0x88a5b6,previous);
      }
    }
    const axis=vectors[axisIndices[i]];
    const rotate=i===0||i===3;
    let labelPosition;
    if(rotate){
      const theta=(i===0?thetaDeg:alphaDeg)*rad;
      const arcShape=(angle,radius)=>i===0?[radius*Math.cos(angle),radius*Math.sin(angle),0]
        :[0,radius*Math.cos(angle),radius*Math.sin(angle)];
      const points=Array.from({length:29},(_,j)=>V(arcShape(theta*j/28,.52)));
      w.shape(new T.TubeGeometry(new T.CatmullRomCurve3(points),30,.018,8,false),accent,previous,[0,0,0],true);
      arrow(previous,points.at(-2).toArray(),points.at(-1).toArray(),accent,.016);
      labelPosition=arcShape(theta*.48,.74);
    }else{
      const displacement=i===1?dM:aM;
      const endpoint=axis.map(value=>value*displacement);
      arrow(previous,[0,0,0],endpoint,accent,.024);
      labelPosition=i===1?[-.18,.14,displacement*.58]:[displacement*.56,-.11,.22];
    }
    const screenOffset=[[0,42],[-142,5],[0,105],[112,40]][i];
    w.label(previous,values[i].replace(".",","),labelPosition,accent,{required:true,fontSize:30,screenOffset});
    const explanationEnd=plan.visualReview.dh[9][0]/1000;
    w.stepVisible(previous,begin,i===3?explanationEnd:end);

    const aim=aimPoints[i].clone().lerp(aimPoints[i+1],.53);
    // View z-rotation from above. View x-rotation approximately along the rotated x-axis.
    const [azimuth,distance,height]=[[43,1.28,1.38],[28,1.77,.40],[67,1.85,.56],[-48,1.52,.40]][i];
    if(i===0||i===3) aim.y+=.16;
    camera.push([begin/seconds,azimuth,distance,height,aim.toArray()]);
  }
  camera.push([1,...camera.at(-1).slice(1)]);
  w.camera(undefined,undefined,false,camera,true);
}

function dh(w,seconds){
  // Generic classical DH example, independent of the ABB dimensions.
  const base=w.group(w.scene);base.position.set(-.48,.65,0);
  base.rotation.x=-Math.PI/2;
  const moving=w.group(base);
  if(!plan.finalVisual){
    w.frame(base,.38,Boolean(plan.production));
    w.frame(moving,.38,Boolean(plan.production));w.dot([0,0,0],C.cyan,.035,moving);
  }
  const {thetaDeg=35,dM=.38,aM=.65,alphaDeg=65}=plan.dhParameters??{};
  const m=new T.Matrix4(),rz=new T.Matrix4().makeRotationZ(thetaDeg*rad);
  const stages=[new T.Matrix4(),rz.clone(),rz.clone().multiply(new T.Matrix4().makeTranslation(0,0,dM)),
    rz.clone().multiply(new T.Matrix4().makeTranslation(0,0,dM)).multiply(new T.Matrix4().makeTranslation(aM,0,0))];
  stages.push(stages.at(-1).clone().multiply(new T.Matrix4().makeRotationX(alphaDeg*rad)));
  const positions=[], rotations=[];
  for(const stage of stages){const p=new T.Vector3(),q=new T.Quaternion();m.copy(stage).decompose(p,q,new T.Vector3());
    positions.push(p.toArray());rotations.push(q.toArray());}
  if(!plan.finalVisual)w.line(positions,C.cyan,base);
  const dhCues=plan.cues?.dh;
  if(plan.visualReview&&!plan.finalVisual){
    stages.slice(0,4).forEach((matrix,index)=>{
      const start=dhCues[index]/1000, end=(dhCues[index+1]??seconds*1000)/1000;
      const previous=w.group(base);
      previous.applyMatrix4(matrix);
      const ghost=w.frame(previous,.30);
      ghost.traverse(mesh=>{
        if(mesh.isMesh){mesh.material.transparent=true;mesh.material.opacity=.32;mesh.material.depthWrite=false;}
      });
      const graphic=w.group(previous);
      if(index===0||index===3){
        const arc=Array.from({length:29},(_,i)=>{
          const angle=(index===0?thetaDeg:alphaDeg)*rad*i/28;
          return index===0?[.61*Math.cos(angle),.61*Math.sin(angle),0]
            :[0,.54*Math.cos(angle),.54*Math.sin(angle)];
        });
        w.line(arc,C.amber,graphic);
        w.dot(arc.at(-1),C.amber,.028,graphic);
      }else{
        const endpoint=index===1?[0,0,dM]:[aM,0,0];
        w.rod([0,0,0],endpoint,.015,C.amber,graphic);
        const tip=w.shape(new T.ConeGeometry(.035,.07,12),C.amber,graphic,endpoint,true);
        tip.quaternion.setFromUnitVectors(V([0,1,0]),V(endpoint).normalize());
      }
      w.visibleDuring(previous,start,end);
    });
  }
  if(dhCues){
    const times=[0], p=[positions[0]], q=[rotations[0]];
    dhCues.forEach((ms,index)=>{
      const start=ms/1000,end=(dhCues[index+1]??seconds*1000)/1000;
      times.push(start,start+Math.min(2.7,(end-start)*.68));
      p.push(positions[index],positions[index+1]);
      q.push(rotations[index],rotations[index+1]);
    });
    times.push(seconds+.1);p.push(positions.at(-1));q.push(rotations.at(-1));
    w.track(moving,"position",times,p);w.track(moving,"quaternion",times,q);
  }else{
    const times=[0,seconds*.2,seconds*.4,seconds*.6,seconds*.8,seconds+.1];
    w.track(moving,"position",times,[...positions,positions.at(-1)]);
    w.track(moving,"quaternion",times,[...rotations,rotations.at(-1)]);
  }
  if(plan.finalVisual){
    base.updateWorldMatrix(true,false);
    dhOperationViews(w,base,stages,moving,seconds,plan.dhParameters,dhCues);
  }else if(plan.visualReview){
    const first=dhCues[0]/(seconds*1000);
    w.camera([-.30,.80,-.08],2.12,false,[[0,42,1.18,.43],[first-.045,49,1.28,.47],
      [first+.02,52,1.99,.70],[.55,55,2.08,.72],[1,62,2.14,.70]]);
  }else w.camera([-.23,.98,-.08],2.12,false,[[0,45,2.12,.68],[.48,53,2.06,.73],[1,62,2.14,.7]]);
  return base;
}

const wristMeshes = r => ["link_4", "link_5", "link_6", "tool0"]
  .flatMap(name => r.links.get(name).children.filter(child => child.isMesh));

function cadTeachingOverlays(w, overlays, convert) {
  for (const overlay of overlays) {
    const group=w.group(w.scene);
    for (const line of overlay.lines??[]) {
      const color=Number.parseInt(line.color.slice(1),16);
      const points=[line.from,line.to].map(world);
      const marker=w.rod(...points,.012,color,group);
      if(marker)marker.userData.lessonOverlay=true;
      if(line.label)w.label(group,line.label,points[1],color,{required:true,fontSize:23,screenOffset:[0,-22]});
    }
    for (const frame of overlay.frames??[]) {
      const anchor=w.group(group);
      anchor.applyMatrix4(new T.Matrix4().set(...frame.transform.flat()).premultiply(convert));
      w.frame(anchor,frame.length??.17);
      w.label(anchor,frame.label,[.04,0,.03],C.white,{required:true,fontSize:22,screenOffset:[0,-30]});
    }
    w.stepVisible(group,overlay.start,overlay.end);
  }
}

window.exportTeachingScene=async(id)=>{
  const [,seconds]=plan.scenes.find(s=>s[0]===id);
  const review = Boolean(plan.visualReview);
  const w=stage(seconds,!(plan.production&&["ik2r","fk2r","dh"].includes(id)));
  let subjects, mode="single";
  const mathCad=plan.mathCadScenes?.[id]??(plan.mathCad?.id===id?plan.mathCad:null);
  if(mathCad){
    const r=robot(w);
    animateRobot(w,r,id,seconds,false,true);
    if (mathCad.axisLabel !== false) {
      // z_0 is the first DH joint axis. The first joint's pivot is on that line.
      const axis=r.joints[0].axis.toArray();
      const marker=w.rod(axis.map(x=>-.16*x),axis.map(x=>.72*x),.018,C.cyan,r.joints[0].pivot);
      marker.userData.lessonOverlay=true;
      w.label(r.joints[0].pivot,"z₀ / A1",axis.map(x=>.77*x),C.cyan,{required:true,fontSize:26});
    }
    w.frame(r.tcp,.20);
    if(mathCad.panel)w.label(r.tcp,"TCP",[0,0,.24],C.cyan,{required:true,fontSize:24});
    const convert=new T.Matrix4().makeRotationX(-Math.PI/2);
    const poses=plan.motions[id];
    for(let i=0;i<poses.length;i++){
      r.joints.forEach((j,k)=>j.child.quaternion.setFromAxisAngle(j.axis,poses[i][k]));
      r.tcp.updateWorldMatrix(true,false);
      const expected=new T.Matrix4().set(...mathCad.tcpFrames[i].flat()).premultiply(convert);
      if(r.tcp.matrixWorld.elements.some((v,j)=>Math.abs(v-expected.elements[j])>1e-7))
        throw Error("CAD reference TCP pose mismatch at "+i);
    }
    r.joints.forEach((j,k)=>j.child.quaternion.setFromAxisAngle(j.axis,poses[0][k]));
    w.camera([.20,.85,0],3.7,false,mathCad.camera??[[0,43,3.7,.95],[1,43,3.7,.95]]);
    cadTeachingOverlays(w,mathCad.overlays??[],convert);
    const times=plan.motionTimes[id][id];
    w.scene.userData.framing=fitFraming(w,seconds,"single",false,[{roots:[r.base],kind:"DH CAD reference",margin:.86}],times,mathCad.panel??{width:760,height:490});
  }
  else if(id==="fk2r"||id==="ik2r")planar(w,id,seconds);
  else if(id==="dh"){
    const diagram=dh(w,seconds);
    if(review) subjects=[{roots:[diagram],kind:"DH-Triaden und Vektoren",
      margin:plan.finalVisual?.91:.86, independentShots:Boolean(plan.finalVisual)}];
  }
  else if(id==="trajectory"){
    const robots=[];
    for(const [i,name] of ["ptp","lin","circ"].entries()){
      const r=robot(w);
      animateRobot(w,r,name,seconds,true);
      const offset=review?0:(i-1)*2.5;
      r.base.position.x=offset;
      const trail=plan.trails[name].map(p=>{const v=world(p);v[0]+=offset;return v;});
      const panel=w.group(w.scene);
      if(review){
        panel.userData.view=i+1;
        panel.add(r.base);
      }
      const color=[C.white,C.cyan,C.amber][i];
      w.line(trail,color,panel);
      w.dot(trail[0],C.white,.025,panel);w.dot(trail.at(-1),C.amber,.025,panel);
      robots.push(panel);
    }
    if(review){
      mode="triple";w.scene.userData.panelLayout=mode;
      subjects=robots.map((root,i)=>({roots:[root],kind:["PTP","LIN","CIRC"][i],margin:.86}));
      robots.forEach(()=>w.camera([.36,.74,0],3.7,false,[[0,48,3.7,.74],[1,60,3.7,.82]]));
    }else w.camera([.4,.85,0],6.9,true);
  }
  else{
    const pick=["intro","finale"].includes(id);
    const r=robot(w,!pick);
    animateRobot(w,r,id,seconds);
    if(plan.production)productionRobotGraphics(w,r,id,seconds);
    if(review && id!=="workspace") subjects=[{roots:[r.base],kind:"Totale",margin:.90}];
    if(pick){
      w.camera(review?[.36,.73,0]:[.36,.87,0],3.6,false,[[0,59,3.85,1.05],[.27,55,3.56,.93],
        [.54,51,3.31,.9],[.78,48,3.3,1.0],[1,46,3.56,1.15]]);
      w.camera([.78,1.09,0],1.25,false,[[0,18,1.28,.42],[.45,20,1.24,.40],
        [1,24,1.26,.40]]);
      if(review){
        mode="inset";
        subjects[0].roots.push(...r.cell);
        subjects.push({roots:[r.cell[0],r.links.get("tool0")],kind:"Greifdetail · Werkstück und Greifer",margin:.82});
      }
    }else if(id==="ik6r"){
      const alternative=wristAlternative(w,r,seconds);
      if(review){
        mode="split";
        subjects=[r,alternative].map((arm,i)=>({roots:wristMeshes(arm),kind:`Handgelenk ${i+1}`,margin:.87}));
      }else if(plan.wristView!=="split"){
        const [x,y,z]=world(plan.trails.ik6r[0]);
        w.camera([x-.26,y-.09,z],2.05,false,[[0,52,2.35,.71],[.48,64,1.96,.76],[1,76,2.03,.83]]);
      }
    }else if(review&&["tcp","singularity"].includes(id)){
      const [x,y,z]=world(plan.trails[id][0]);
      mode="inset";
      w.scene.userData.detailLabels=true;
      w.camera([.28,.72,0],3.25,false,[[0,48,3.25,.78],[.52,57,3.25,.72],[1,67,3.25,.85]]);
      w.camera([x-.25,y-.06,z],1.8,false,[[0,46,1.8,.40],[.55,53,1.8,.55],[1,66,1.8,.42]]);
      const detail=wristMeshes(r);
      if(r.axisGuide)detail.push(r.axisGuide);
      subjects.push({roots:detail,kind:"Werkzeugdetail",margin:.88});
    }else if(plan.production&&["tcp","singularity"].includes(id)){
      const [x,y,z]=world(plan.trails[id][0]);
      w.camera([x-.33,y-.25,z],2.44,false,[[0,46,2.72,.63],[.52,62,2.34,.73],[1,72,2.49,.76]]);
    }else if(plan.production&&["ptp","lin","circ"].includes(id)){
      const [x,y,z]=world(plan.trails[id][0]);
      w.camera([x*.53,(y+.9)/2,z*.35],3.55,false,[[0,48,3.62,.94],[.45,55,3.36,1.23],[1,62,3.41,1.02]]);
    }else if(review&&id!=="workspace"){
      const focus = id==="fk6r" ? [.29,.73,0] : [.21,.72,0];
      w.camera(focus,3.25,false,[[0,41,3.25,.70],[.32,58,3.25,.82],[.66,47,3.25,.69],[1,62,3.25,.86]]);
    }else{
      w.camera([0,.85,0],id==="workspace"?5.2:id==="axes"?3.25:3.65);
    }
  }
  if(review){
    w.scene.userData.studioLight=true;
    if(!["fk2r","ik2r","dh"].includes(id)){
      for(const [i,radius] of [.37,.29,.21].entries()){
        const contact=w.shape(new T.CircleGeometry(radius,36),0x07121b,w.scene,[0,.002+i*.0001,0],true);
        contact.rotateX(-Math.PI/2);
        contact.material.transparent=true;contact.material.opacity=.18;contact.material.depthWrite=false;
      }
    }
  }
  if(subjects){
    const comparison=["ptp","lin","circ","trajectory"].includes(id);
    const clock=Object.values(plan.motionTimes[id]??{}).flat();
    w.scene.userData.framing=fitFraming(w,seconds,mode,comparison,subjects,clock);
  }
  const clip=new T.AnimationClip("Lehrszene",-1,w.tracks);
  const buffer=await new GLTFExporter().parseAsync(w.scene,{binary:true,animations:[clip]});
  const bytes=new Uint8Array(buffer);let out="";
  for(let i=0;i<bytes.length;i+=32768)out+=String.fromCharCode(...bytes.subarray(i,i+32768));
  return btoa(out);
};
