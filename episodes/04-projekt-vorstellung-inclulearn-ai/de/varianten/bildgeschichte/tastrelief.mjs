// Aus dem Repository-Stamm mit installierter Videoumgebung ausführen.
import {mkdir, writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const locate = createRequire(resolve('video/package.json')).resolve;
const addon = (file) => import(pathToFileURL(locate('three/addons/' + file)));
const T = await import(pathToFileURL(locate('three').replace(/three\.cjs$/, 'three.module.js')));
const {GLTFExporter} = await addon('exporters/GLTFExporter.js');
globalThis.FileReader = class {
  async readAsArrayBuffer(blob) { this.result = await blob.arrayBuffer(); this.onloadend?.(); }
};

const out = 'data/scene-assets/inclulearn-bildgeschichte';
await mkdir(out, {recursive: true});
const ink = 0x123543, teal = 0x217770, gold = 0xefad4f, paper = 0xe6eddf;
const dir = new T.Vector3(0,1,0);
function mesh(parent, geometry, color, x,y,z) {
  const m = new T.Mesh(geometry,new T.MeshStandardMaterial({color,roughness:.82}));
  m.position.set(x,y,z); parent.add(m); return m;
}
function box(p,c,x,y,z,w,h,d) { return mesh(p,new T.BoxGeometry(w,h,d),c,x,y,z); }
function text(p,word,x,y,z,size=.32) {
  // Bake local DejaVu Sans lettering into the GLB so the renderer needs no fonts.
  const pixels=execFileSync('ffmpeg',['-v','error','-f','lavfi','-i','color=black:s=512x98',
    '-vf','drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:fontsize=64:fontcolor=white:text='+word,
    '-frames:v','1','-pix_fmt','gray','-f','rawvideo','pipe:1']);
  let width=0,height=0;
  for(let n=0;n<pixels.length;n++) if(pixels[n]>127){
    width=Math.max(width,n%512+1);height=Math.max(height,Math.floor(n/512)+1);
  }
  const shapes=[], scale=size/48;
  for(let row=0;row<Number(height);row++){
    let col=0;
    while(col<Number(width)){
      const start=col;
      while(col<Number(width) && pixels[row*512+col]>127) col++;
      if(col===start){col++;continue;}
      const l=(start-width/2)*scale,r=(col-width/2)*scale,y=(height-row)*scale;
      const shape=new T.Shape();shape.moveTo(l,y);shape.lineTo(r,y);shape.lineTo(r,y-scale);
      shape.lineTo(l,y-scale);shape.closePath();shapes.push(shape);
    }
  }
  const g = new T.ShapeGeometry(shapes);
  const m=mesh(p,g,ink,x,y,z); m.rotation.x=-Math.PI/2;
}
function line(p,c,a,b,r=.045) {
  const v = new T.Vector3(...a), w = new T.Vector3(...b), delta=w.clone().sub(v);
  const m=mesh(p,new T.CylinderGeometry(r,r,delta.length(),16),c,...v.lerp(w,.5).toArray());
  m.quaternion.setFromUnitVectors(dir,delta.normalize()); return m;
}
function board(p,x,z,w,d) { box(p,teal,x,-.12,z,w,.24,d);box(p,paper,x,.015,z,w-.06,.07,d-.06); }
function resistance(p,lift=0) {
  const y=.14+lift;
  for(const sign of [-1,1]){
    line(p,ink,[sign*2.2,y,0],[sign*.65,y,0],.07);
    mesh(p,new T.CylinderGeometry(.14,.14,.14,24),gold,sign*2.2,y,0);
    text(p,sign<0?'A':'B',sign*2.2,.07,.62,.34);
  }
  box(p,ink,0,y,0,1.4,.16,.55);box(p,gold,0,y+.087,0,1.26,.04,.42);
  text(p,'R1',0,.07,lift ? 1.02 : -.55,.46);
}

const scene = new T.Scene();
const table = new T.Group();
scene.add(table);
board(table, 0, 0, 6.4, 3.4);
resistance(table, .22);
for (const sign of [-1, 1]) {
  box(table, ink, sign*1.43, .20, 0, 1.56, .28, .11);
  mesh(table, new T.CylinderGeometry(.14, .14, .28, 24), gold, sign*2.2, .20, 0);
}
box(table, ink, 0, .20, 0, 1.4, .28, .55);
box(scene, 0x23404a, 0, -.37, 0, 18, .22, 12);

// The same board moves from plan view to a shallow angle at the word “taktil”.
const camera = new T.PerspectiveCamera(36, 16/9, .1, 60);
camera.name = 'Kamera';
scene.add(camera);
const times = [0, 1.2, 2.4, 3.6, 4.8, 5.5, 16];
const angles = [84, 84, 75, 56, 36, 29, 29];
const positions = [], rotations = [];
for (const angle of angles) {
  const pitch = T.MathUtils.degToRad(angle);
  camera.position.set(.06, 7.25*Math.sin(pitch), 7.25*Math.cos(pitch));
  camera.lookAt(0, .05, 0);
  positions.push(...camera.position.toArray());
  rotations.push(...camera.quaternion.toArray());
}
camera.position.fromArray(positions);
camera.quaternion.fromArray(rotations);
const clip = new T.AnimationClip('Vom Plan zum Relief', -1, [
  new T.VectorKeyframeTrack('Kamera.position', times, positions),
  new T.QuaternionKeyframeTrack('Kamera.quaternion', times, rotations),
]);
const bytes = await new GLTFExporter().parseAsync(scene, {binary:true, animations:[clip]});
await writeFile(resolve(out, 'tastrelief.glb'), Buffer.from(bytes));
