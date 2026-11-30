import * as Three from "three";
import {ColladaLoader} from "three/addons/loaders/ColladaLoader.js";
import {GLTFExporter} from "three/addons/exporters/GLTFExporter.js";

const vector = (xyz) => new Three.Vector3(...xyz);
const parsedVector = (value) => vector(value.split(/\s+/).map(Number));
const scanStartFrame = 144;
const approachRate = 30;
const colors = {
  floor: 0x223845, grid: 0x3a525f, table: 0x2d4858, stand: 0x687f8c,
  metal: 0xa5b8bd, camera: 0x2e79a3, lens: 0x18313c, glass: 0x63a7ad,
  robot: 0xe47b36, scanner: 0x253644, paper: 0xf3eddb, ink: 0x22292e,
  teal: 0x81dad5, amber: 0xffc979, rose: 0xf3a59c, white: 0xdcebf0,
};

function objects() {
  const scene = new Three.Scene();
  const tracks = [];
  let count = 0;
  const identify = (item, name) => {
    item.name = name ?? "objekt-" + ++count;
    return item;
  };
  const group = (parent, name) => {
    const node = identify(new Three.Group(), name);
    parent.add(node);
    return node;
  };
  const shape = (geometry, color, parent, position, glow = false) => {
    const material = glow
      ? new Three.MeshBasicMaterial({color})
      : new Three.MeshStandardMaterial({color, roughness: .71, metalness: .14});
    const node = identify(new Three.Mesh(geometry, material));
    node.position.set(...position);
    parent.add(node);
    return node;
  };
  const box = (size, color, parent, point, glow = false) =>
    shape(new Three.BoxGeometry(...size), color, parent, point, glow);
  const disk = (radius, height, color, parent, point) =>
    shape(new Three.CylinderGeometry(radius, radius, height, 24), color, parent, point);
  const rod = (parent, a, b, radius, color) => {
    const start = vector(a);
    const delta = vector(b).sub(start);
    const segment = shape(new Three.CylinderGeometry(radius, radius, delta.length(), 8),
      color, parent, start.addScaledVector(delta, .5).toArray(), true);
    segment.quaternion.setFromUnitVectors(vector([0, 1, 0]), delta.normalize());
    return segment;
  };
  const track = (item, property, times, values) => {
    const Keyframe = property === "quaternion" ? Three.QuaternionKeyframeTrack : Three.VectorKeyframeTrack;
    tracks.push(new Keyframe(item.name + "." + property, times, values.flat()));
  };
  const yaw = (item, times, radians) => track(item, "quaternion", times, radians.map((angle) =>
    new Three.Quaternion().setFromAxisAngle(vector([0, 1, 0]), angle).toArray()));
  const scale = (item, times, radii) => track(item, "scale", times, radii.map(value => [value, value, value]));
  const camera = (keyframes, fov = 36) => {
    const view = identify(new Three.PerspectiveCamera(fov, 16 / 9, .035, 36), "bildkamera");
    scene.add(view);
    const eyes = [];
    const directions = [];
    for (const [, point, focus, up] of keyframes) {
      view.position.set(...point);
      view.up.set(...(up ?? [0, 1, 0]));
      view.lookAt(...focus);
      eyes.push(view.position.toArray());
      directions.push(view.quaternion.toArray());
    }
    view.position.fromArray(eyes[0]);
    view.quaternion.fromArray(directions[0]);
    const times = keyframes.map(([time]) => time);
    track(view, "position", times, eyes);
    track(view, "quaternion", times, directions);
    return view;
  };
  return {scene, tracks, identify, group, shape, box, disk, rod, track, yaw, scale, camera};
}

function cameraModule(work, parent, color = colors.camera) {
  const {box, disk} = work;
  box([.078, .056, .09], color, parent, [0, -.077, .106]);
  const mount = disk(.027, .040, colors.lens, parent, [0, -.077, .157]);
  mount.rotateX(Math.PI / 2);
  const glass = disk(.020, .005, colors.glass, parent, [0, -.077, .180]);
  glass.rotateX(Math.PI / 2);
}

function marker(work, parent, size, point, normalAngle, illuminated = false) {
  const {group, box} = work;
  const board = group(parent);
  board.position.set(...point);
  board.rotation.y = normalAngle;
  box([size, size, .012], illuminated ? 0xffdda4 : colors.paper, board, [0, 0, 0], illuminated);
  const width = size * .192;
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 4; col++) {
      if ((row + col) % 2 === 0) box([width, width, .0015], colors.ink,
        board, [(col - 1.5) * width, (row - 1.5) * width, .006]);
    }
  }
  return board;
}

function mountHead(work, tool) {
  const {group, disk, box} = work;
  disk(.153, .028, colors.metal, tool, [0, -.036, 0]);
  disk(.041, .037, colors.metal, tool, [0, -.014, 0]);
  const cameras = [];
  for (let index = 0; index < 3; index++) {
    const unit = group(tool);
    unit.rotation.y = index * Math.PI * 2 / 3;
    cameraModule(work, unit);
    cameras.push(unit);
  }
  box([.036, .051, .034], colors.metal, tool, [0, -.081, 0]);
  box([.090, .084, .087], colors.scanner, tool, [0, -.140, .012]);
  box([.062, .008, .017], colors.glass, tool, [0, -.184, .016]);
  return cameras;
}

function importRobot(work, files, mount = mountHead) {
  const {scene, group, identify} = work;
  const loader = new ColladaLoader();
  const urdf = new DOMParser().parseFromString(files["abb-irb2400.urdf"], "application/xml");
  const links = new Map();
  for (const link of urdf.querySelectorAll("link")) {
    const linkName = link.getAttribute("name");
    const model = identify(new Three.Group(), linkName);
    const modelFile = link.querySelector("visual mesh")?.getAttribute("filename");
    if (modelFile) {
      const part = loader.parse(files[modelFile], "").scene;
      // Every mesh is Z-up. The assembled robot is converted once, below.
      part.rotation.set(0, 0, 0);
      const pieces = [];
      part.traverse((item) => { if (item.isMesh) pieces.push(item); });
      if (!pieces.length) throw Error("Missing DAE geometry: " + modelFile);
      for (const piece of pieces) {
        identify(piece);
        const dark = piece.material.name?.toLowerCase().includes("black");
        piece.material = new Three.MeshStandardMaterial({
          color: dark ? 0x20303d : colors.robot, roughness: .64, metalness: .19,
        });
        model.add(piece);
      }
    }
    links.set(linkName, model);
  }
  const joints = [];
  for (const joint of urdf.querySelectorAll("joint")) {
    const node = (tag) => links.get(joint.querySelector(tag).getAttribute("link"));
    const parent = node("parent");
    const child = node("child");
    const pivot = group(parent, joint.getAttribute("name"));
    const origin = joint.querySelector("origin");
    pivot.position.copy(parsedVector(origin?.getAttribute("xyz") ?? "0 0 0"));
    const rpy = parsedVector(origin?.getAttribute("rpy") ?? "0 0 0");
    pivot.rotation.set(rpy.x, rpy.y, rpy.z, "ZYX");
    pivot.add(child);
    const axis = joint.querySelector("axis");
    if (axis) {
      const limit = joint.querySelector("limit");
      const [lower,upper,speed] = ["lower","upper","velocity"].map(key=>Number(limit.getAttribute(key)));
      joints.push({child, axis: parsedVector(axis.getAttribute("xyz")).normalize(), lower, upper, speed});
    }
  }
  if (joints.length !== 6) throw Error("The IRB 2400 must have six revolute joints.");
  const arm = links.get("base_link");
  scene.add(arm);
  arm.rotation.x = -Math.PI / 2;
  const tool = group(links.get("link_6"), "CPMS-am-Werkzeugflansch");
  tool.rotation.z = Math.PI / 2;
  const cameras = mount(work, tool);
  return {tool, cameras, joints};
}

function scanPose(baseTurn, shoulderOffset = 0) {
  const shoulder = .22 + shoulderOffset;
  const elbow = .36;
  return [baseTurn, shoulder, elbow, 0, Math.PI / 2 - shoulder - elbow, 0];
}

function cell(work, files, shot) {
  const {scene, group, box, disk, rod, track, camera, scale} = work;
  const {tool, cameras, joints} = importRobot(work, files);
  const neutralTurn = -.24;
  const neutralPose = scanPose(neutralTurn);
  const scanning = shot === "zelle" || shot === "scan";
  const poseTimes = scanning ? [0, 1.5, 4, 7, 10.5, 13.8, 18.7, 23] :
    shot === "flansch" ? [0, 4.8, 9.7, 14.35, 18, 23] : [0, 4, 9, 14, 22, 27];
  const poses = (scanning ? [-.34, -.34, -.29, -.22, -.13, -.19, -.34, -.34] :
    shot === "flansch" ? [-.24, -.24, -.24, -.24, -.17, -.22] :
    [-.21, -.14, -.20, -.31, -.25, -.25]).map(turn => scanPose(turn));
  const setPose = (pose) => {
    joints.forEach(({child, axis}, index) => child.quaternion.setFromAxisAngle(axis, pose[index]));
    scene.updateMatrixWorld(true);
  };
  setPose(neutralPose);
  const center = tool.getWorldPosition(new Three.Vector3());
  const standHeight = .558;
  const workpieceY = .666;
  box([7, .055, 6], colors.floor, scene, [.4, -.057, 0]);
  for (let index = -11; index <= 11; index++) {
    box([6.4, .001, .003], colors.grid, scene, [.4, -.0288, index * .25]);
    box([.003, .001, 5.9], colors.grid, scene, [index * .25, -.0288, 0]);
  }
  box([.88, .060, .72], colors.table, scene, [center.x - .013, standHeight, center.z]);
  for (const x of [-.38, .38]) for (const z of [-.30, .30]) {
    box([.049, standHeight, .049], colors.stand, scene, [center.x+x, standHeight / 2, center.z+z]);
  }
  box([.57, .050, .45], colors.metal, scene, [center.x, .613, center.z]);
  box([.47, .03, .34], 0xaeb9bd, scene, [center.x, .654, center.z]);
  for (const i of [-1, 1]) for (const j of [-1, 1]) {
    disk(.026, .064, colors.metal, scene, [center.x+.247*i, .637, center.z+.179*j]);
    disk(.012, .002, colors.scanner, scene, [center.x+.247*i, .670, center.z+.179*j]);
  }
  const cameraTargets = [];
  for (let index = 0; index < cameras.length; index++) {
    const sensor = cameras[index];
    const tip = sensor.localToWorld(vector([0,-.077,.185]));
    const ahead = sensor.localToWorld(vector([0,-.077,1.13]));
    const delta = ahead.clone().sub(tip).setY(0).normalize();
    const x = ahead.x - .028 * delta.x;
    const z = ahead.z - .028 * delta.z;
    const turn = Math.atan2(-delta.x, -delta.z);
    const height = Math.max(ahead.y + .25, 1.43);
    if (!scanning) {
      box([.024, height, .026], colors.stand, scene, [ahead.x, height / 2, ahead.z]);
      for (const y of [ahead.y - .28, ahead.y]) marker(work, scene, .145, [x, y, z], turn);
      const foot = box([.14, .032, .15], colors.stand, scene, [ahead.x, .016, ahead.z]);
      foot.rotation.y = turn;
    }
    cameraTargets.push(vector([x, ahead.y, z]));
  }

  const line = group(scene);
  rod(line, [-.16, 0, 0], [.16, 0, 0], .0022, colors.rose);
  const scanPositions = [];
  for (let index = 0; index < poses.length; index++) {
    const pose = poses[index];
    setPose(pose);
    const point = tool.localToWorld(vector([0, -.19, .014]));
    scanPositions.push([point.x,workpieceY+.004,point.z]);
  }
  line.position.fromArray(scanPositions[0]);
  track(line, "position", poseTimes, scanPositions);
  const redYaw = poses.map(pose => pose[0] + .24);
  work.yaw(line, poseTimes, redYaw);
  for (let index = 0; index < joints.length; index++) {
    const joint = joints[index];
    const rotations = poses.map(pose => new Three.Quaternion().setFromAxisAngle(joint.axis, pose[index]).toArray());
    track(joint.child, "quaternion", poseTimes, rotations);
  }

  if (scanning) {
    const guides = group(scene);
    guides.position.set(center.x, .729, center.z);
    for (let i = 0; i < 16; i++) {
      const t0 = i / 16;
      const t1 = (i + 1) / 16;
      const y = .067;
      const point = (t, offset) => [-.30 + t*.62, y, -.23 + .19*t + offset];
      rod(guides, point(t0, 0), point(t1, 0), .004, colors.teal);
      rod(guides, point(t0, .033 + .039*Math.sin(t0*2.4)),
        point(t0+.034, .033 + .039*Math.sin(t1*2.4)), .0042, colors.amber);
    }
    guides.scale.setScalar(.0001);
    if (shot === "zelle") scale(guides, [0,4.79,5.15,23], [.0001,.0001,1,1]);
    camera([
      [0, [1.87,1.64,-3.13], [.44,.83,.04]],
      [4.76, [1.77,1.60,-2.79], [.53,.83,.11]],
      [11.8, [1.73,1.51,-2.60], [.60,.81,.13]],
      [23, [1.68,1.49,-2.55], [.62,.80,.14]],
    ], 38);
  } else {
    const focus = [center.x,center.y-.070,center.z];
    const cameraPosition = (offset) => center.clone().add(vector(offset)).toArray();
    if (shot === "flansch") {
      camera([
        [0, [1.78,1.63,-2.81], [.56,.79,.08]],
        [3.05, [1.77,1.60,-2.72], [.59,.81,.11]],
        [5.8, cameraPosition([.88,.42,-1.32]), focus],
        [9.9, cameraPosition([.65,.31,-1.03]), focus],
        [14.20, cameraPosition([.94,.38,-1.20]), focus],
        [19.50, cameraPosition([1.68,.63,-2.27]), [center.x-.1,center.y-.03,center.z]],
        [23, cameraPosition([1.68,.63,-2.27]), [center.x-.1,center.y-.03,center.z]],
      ], 38);
    } else {
      camera([
        [0, cameraPosition([1.68,.63,-2.27]), [center.x-.1,center.y-.03,center.z]],
        [9.4, cameraPosition([1.48,.72,-2.05]), focus],
        [14.7, cameraPosition([1.45,.81,-1.84]), focus],
        [26, cameraPosition([1.60,.76,-1.94]), focus],
      ], 38);
    }
    const sightGroup = group(scene);
    const permitted = shot === "flansch" ? 14.372 : 0.25;
    sightGroup.position.copy(center);
    setPose(neutralPose);
    for (let index = 0; index < cameras.length; index++) {
      const start = cameras[index].localToWorld(vector([0,-.077,.181])).sub(center);
      const end = cameraTargets[index].clone().sub(center);
      const color = [colors.teal, colors.amber, 0xd8b1e1][index];
      for (let n = 0; n < 14; n++) {
        rod(sightGroup, start.clone().lerp(end,n/14).toArray(), start.clone().lerp(end,(n+.55)/14).toArray(), .0028, color);
      }
    }
    sightGroup.scale.setScalar(.0001);
    scale(sightGroup, [0,permitted,permitted+.35,shot==="flansch"?23:27], [.0001,.0001,1,1]);
    // Camera rays illustrate the neutral pose. Keep the tool still once they are visible.
    for (let index = 0; index < joints.length; index++) {
      const joint = joints[index];
      const trackForJoint = work.tracks.find(track => track.name === joint.child.name + ".quaternion");
      const still = new Three.Quaternion().setFromAxisAngle(joint.axis, neutralPose[index]).toArray();
      for (let k = 0; k < poseTimes.length; k++) trackForJoint.values.set(still, k*4);
    }
    line.position.fromArray(scanPositions[0]);
    const lineMotion = work.tracks.find(track => track.name === line.name + ".position");
    const neutral = tool.localToWorld(vector([0,-.19,.014]));
    for (let index = 0; index < poseTimes.length; index++) {
      lineMotion.values.set([neutral.x,workpieceY+.004,neutral.z],index*3);
    }
    const lineAngle = work.tracks.find(track => track.name === line.name + ".quaternion");
    for (let index = 0; index < poseTimes.length; index++) lineAngle.values.set([0,0,0,1],index*4);
  }
  setPose(scanning ? poses[0] : neutralPose);
  if (shot === "pose") {
    const axes = group(tool);
    axes.position.set(0, .005, 0);
    drawAxes(work, axes, .27);
    axes.scale.setScalar(.0001);
    scale(axes,[0,8.73,9.14,27],[.0001,.0001,1,1]);
    const turns = group(axes);
    drawTurns(work, turns, .18);
    turns.scale.setScalar(.0001);
    scale(turns,[0,9.64,10.1,27],[.0001,.0001,1,1]);
  }
}

const axisColors = [colors.rose, colors.teal, colors.amber];

function drawAxes(work, axes, length) {
  const directions = [[1,0,0],[0,1,0],[0,0,1]];
  for (const [index, direction] of directions.entries()) {
    const tip = vector(direction).multiplyScalar(length);
    const color = axisColors[index];
    work.rod(axes, [0,0,0], tip.toArray(), .005, color);
    const arrow = work.disk(.013, .033, color, axes, tip.toArray());
    arrow.quaternion.setFromUnitVectors(vector([0,1,0]), vector(direction));
  }
}

function drawTurns(work, turns, radius) {
  const planes = [[1,2],[2,0],[0,1]];
  planes.forEach(([u,v], index) => {
    for (let step=0; step<16; step++) {
      const point = (n) => {
        const angle = .30 + n*.085;
        const position = [0,0,0];
        position[u] = radius*Math.cos(angle);
        position[v] = radius*Math.sin(angle);
        return position;
      };
      work.rod(turns,point(step),point(step+1),.0037,axisColors[index]);
    }
  });
}

function arrangement(work) {
  const {scene, group, box, disk, rod, yaw, scale, camera} = work;
  box([3.5,.05,2.8], colors.floor, scene, [0,-.29,0]);
  for (let k = -5; k <= 5; k++) {
    box([3.25,.001,.002], colors.grid, scene, [0,-.264,k*.25]);
    box([.002,.001,2.75], colors.grid, scene, [k*.25,-.264,0]);
  }
  disk(.13,.030,colors.metal,scene,[0,-.141,0]);
  disk(.043,.075,colors.stand,scene,[0,-.098,0]);
  const axisGroup = (color, angle) => {
    const unit = group(scene);
    unit.rotation.y = angle;
    cameraModule(work, unit);
    for (let i = 0; i < 12; i++) {
      const z = .19 + i*.043;
      rod(unit,[0,-.077,z],[0,-.077,z+.025],.0029,color);
    }
    marker(work,unit,.129,[0,-.069,.735],Math.PI);
    return unit;
  };
  const left = axisGroup(colors.amber,Math.PI/2);
  axisGroup(colors.teal,0);
  const rear = axisGroup(0xe0b4e5,4*Math.PI/3);
  rear.scale.setScalar(.0001);
  yaw(left,[0,8.02,13.35,16.10,45],[Math.PI/2,Math.PI/2,Math.PI/2,2*Math.PI/3,2*Math.PI/3]);
  scale(rear,[0,13.35,14.25,45],[.0001,.0001,1,1]);

  const angleArc = (parent, radius, from, to) => {
    for (let i=0; i<22; i++) {
      const point = fraction => {
        const bearing = from+(to-from)*fraction;
        return [Math.sin(bearing)*radius,-.067,Math.cos(bearing)*radius];
      };
      rod(parent,point(i/22),point((i+1)/22),.0025,colors.white);
    }
  };
  const rightAngle = group(scene);
  angleArc(rightAngle,.39,.05,Math.PI/2-.05);
  scale(rightAngle,[0,7.60,8.05,45],[1,1,.0001,.0001]);
  const planarAngles = group(scene);
  for (let i=0; i<3; i++) {
    const start = i*2*Math.PI/3;
    angleArc(planarAngles,.413,start+.056,start+2*Math.PI/3-.056);
  }
  planarAngles.scale.setScalar(.0001);
  scale(planarAngles,[0,16.05,16.50,45],[.0001,.0001,1,1]);
  const coordinates = group(scene);
  coordinates.position.y = -.063;
  drawAxes(work,coordinates,.24);
  const rotations = group(coordinates);
  drawTurns(work,rotations,.147);
  scale(rotations,[0,40.03,40.44,45],[.0001,.0001,1,1]);
  rotations.scale.setScalar(.0001);
  scale(coordinates,[0,34.57,35.10,45],[.0001,.0001,1,1]);
  coordinates.scale.setScalar(.0001);
  camera([
    [0,[.02,2.26,.81],[0,-.08,0],[0,0,-1]],
    [5.8,[0,2.45,.015],[0,-.074,0],[0,0,-1]],
    [27,[0,2.45,.015],[0,-.074,0],[0,0,-1]],
    [31.5,[.26,2.27,.48],[0,-.073,0],[0,0,-1]],
    [35.2,[.47,2.08,.96],[0,-.073,0],[0,0,-1]],
    [45,[.46,2.09,.94],[0,-.075,0],[0,0,-1]],
  ], 42);
}

window.exportKreutzerModels = async (files, variant = "original") => {
  const glbs = {};
  const approach = variant === "roboterfahrt";
  const shorterDistance = variant === "arbeitsabstand" || approach;
  const revised = variant === "messgeometrie" || shorterDistance;
  const correction = variant === "bildkorrektur";
  const names = approach ? ["scanner-anfang"] : revised
    ? ["scanner-anfang", "scanner-nah", "scan-mit-cpms", "flansch-frei", "flansch-uebersicht",
      "pose-frei", "flansch-detail", "zielbeleuchtung"]
    : correction
    ? ["scanner-anfang", "scanner-nah", "scan-mit-cpms", "flansch-frei", "pose-frei", "kalibrierung-frei"]
    : ["zelle", "scan", "flansch", "pose", "anordnung", "projektion", "achse", "quer", "einzel", "orthogonal", "kalibrierung"];
  for (const name of names) {
    const work = objects();
    if (revised || (correction && name !== "kalibrierung-frei")) {
      workpieceCell(work, files, name, revised, shorterDistance, approach);
    }
    else if (name === "kalibrierung-frei") calibrationRig(work, true);
    else if (name === "anordnung") arrangement(work);
    else if (["projektion", "achse", "quer"].includes(name)) opticalRig(work, name);
    else if (name === "kalibrierung") calibrationRig(work);
    else if (["einzel", "orthogonal"].includes(name)) alternateArrangement(work, name);
    else cell(work, files, name);
    const clip = new Three.AnimationClip("Kamerafahrt", -1, work.tracks);
    const binary = await new GLTFExporter().parseAsync(work.scene, {binary:true, animations:[clip]});
    const array = new Uint8Array(binary);
    let raw = "";
    for (let offset=0; offset<array.length; offset+=0x8000) {
      raw += String.fromCharCode(...array.subarray(offset,offset+0x8000));
    }
    glbs[revised ? `${variant}-${name}` : name] = btoa(raw);
  }
  return glbs;
};

function opticalRig(work, mode) {
  const {scene, group, box, rod, track, camera} = work;
  const projector = group(scene);
  cameraModule(work, projector);
  const sensorHeight = -.077;
  const advanced = mode === "achse" ? [0,0,.14] : mode === "quer" ? [.14,0,0] : [0,0,0];
  const sampleTimes = [0,1.1,2.35,3.8,5.15,8.8];
  const positions = [[0,0,0],[0,0,0],advanced.map(value=>value*.42),advanced,advanced,advanced];
  track(projector,"position",sampleTimes,positions);

  const targetDepth=1.17;
  marker(work,scene,.39,[0,sensorHeight,targetDepth],Math.PI);
  box([.045,.37,.045],colors.stand,scene,[0,-.47,targetDepth+.008]);
  box([.23,.027,.17],colors.stand,scene,[0,-.64,targetDepth+.008]);
  box([3.12,.038,3.34],colors.floor,scene,[0,-.667,.41]);
  for(let i=-5;i<=5;i++) {
    box([2.75,.001,.002],colors.grid,scene,[0,-.647,i*.24+.40]);
    box([.002,.001,3.14],colors.grid,scene,[i*.24,-.647,.40]);
  }
  const frame = group(projector);
  box([.292,.006,.006],colors.teal,frame,[0,sensorHeight+.142,.53],true);
  box([.292,.006,.006],colors.teal,frame,[0,sensorHeight-.142,.53],true);
  box([.006,.292,.006],colors.teal,frame,[.145,sensorHeight,.53],true);
  box([.006,.292,.006],colors.teal,frame,[-.145,sensorHeight,.53],true);
  // Each ray joins the pinhole and a known 3D point. The point on the diagram's
  // plane is calculated by perspective projection at every motion key.
  const points=[[-.126,sensorHeight-.126,targetDepth-.010],[.126,sensorHeight-.126,targetDepth-.010],
    [-.126,sensorHeight+.126,targetDepth-.010],[.126,sensorHeight+.126,targetDepth-.010]];
  for (const point of points) {
    const mark = box([.014,.014,.017],colors.amber,scene,point,true);
    const start0=vector([0,sensorHeight,.18]), end=vector(point);
    const ray=rod(scene,start0.toArray(),point,.0028,colors.teal);
    const naturalLength=end.distanceTo(start0);
    const mid=[], directions=[], scales=[], images=[];
    for(const shift of positions) {
      const start=start0.clone().add(vector(shift)), delta=end.clone().sub(start);
      mid.push(start.clone().lerp(end,.5).toArray());
      directions.push(new Three.Quaternion().setFromUnitVectors(vector([0,1,0]),delta.clone().normalize()).toArray());
      scales.push([1,delta.length()/naturalLength,1]);
      images.push(start.addScaledVector(delta,.35/delta.z).toArray());
    }
    track(ray,"position",sampleTimes,mid);
    track(ray,"quaternion",sampleTimes,directions);
    track(ray,"scale",sampleTimes,scales);
    const projected = box([.012,.012,.011],colors.amber,scene,images[0],true);
    track(projected,"position",sampleTimes,images);
    mark.name = mark.name + "-referenz";
  }
  camera([[0,[1.66,.67,1.45],[0,-.15,.60]],[3.6,[1.50,.70,1.31],[0,-.095,.58]],
    [8.8,[1.4,.71,1.30],[0,-.095,.57]]],39);
}

function alternateArrangement(work, mode) {
  const {scene, group, disk, box, rod, camera} = work;
  disk(.15,.025,colors.metal,scene,[0,-.128,0]);
  box([3.4,.04,2.62],colors.floor,scene,[0,-.29,0]);
  const axes = mode==="einzel" ? [[0,0,0]] : [[0,0,0],[0,Math.PI/2,0],[-Math.PI/2,0,0]];
  axes.forEach(([x,y,z],index)=>{
    const node=group(scene);
    node.rotation.set(x,y,z);
    cameraModule(work,node);
    for(let step=0;step<12;step++) {
      const radius=.20+step*.042;
      rod(node,[0,-.077,radius],[0,-.077,radius+.026],.003,axisColors[index]);
    }
    marker(work,node,.12,[0,-.068,.72],Math.PI);
  });
  camera([[0,[.87,2.00,1.52],[0,-.05,.18]],[5.1,[.53,2.25,1.12],[0,-.03,.17]],
    [9.5,[.29,2.45,.94],[0,-.03,.17]]],37);
}

function calibrationRig(work, wider = false) {
  const {scene, group, box, disk, rod, camera} = work;
  const platform = group(scene);
  disk(.153,.028,colors.metal,platform,[0,-.139,0]);
  disk(.041,.053,colors.stand,platform,[0,-.115,0]);
  const radius=.98;
  for(let index=0;index<3;index++) {
    const angle=index*Math.PI*2/3;
    const assembly=group(platform);
    assembly.rotation.y=angle;
    cameraModule(work,assembly);
    const x=radius*Math.sin(angle), z=radius*Math.cos(angle);
    marker(work,scene,.20,[x,-.077,z],angle+Math.PI);
    box([.026,.43,.028], colors.stand, scene, [x,-.33,z]);
    box([.20,.027,.16], colors.stand, scene, [x,-.565,z]);
    for(let step=0;step<14;step++){
      const pos=.19+step*.053, end=pos+.033;
      rod(scene,[pos*Math.sin(angle),-.077,pos*Math.cos(angle)],
        [end*Math.sin(angle),-.077,end*Math.cos(angle)],.003,[colors.teal,colors.amber,0xe0b4e5][index]);
    }
  }
  box([3.4,.04,3.15],colors.floor,scene,[0,-.595,0]);
  disk(.07,.50,colors.stand,scene,[0,-.32,0]);
  drawAxes(work,platform,.21);
  if (wider) {
    camera([[0,[1.70,1.20,1.95],[0,-.12,.13]],[3.6,[.82,2.02,1.55],[0,-.08,.15]],
      [7.5,[.04,2.70,.49],[0,-.06,.14],[0,0,-1]],[10.6,[0,2.90,.07],[0,-.06,.14],[0,0,-1]]],47);
  } else {
    camera([[0,[1.57,.95,1.78],[0,-.12,.045]],[3.6,[.76,1.62,1.43],[0,-.08,.04]],
      [7.5,[.05,2.12,.44],[0,-.04,.022],[0,0,-1]],[10.6,[0,2.47,.055],[0,-.04,.02],[0,0,-1]]],43);
  }
}

function mountScanner(work, tool, laserOn) {
  const {box, disk} = work;
  disk(.041, .035, colors.metal, tool, [0, -.014, 0]);
  box([.064, .074, .061], colors.metal, tool, [0, -.058, 0]);
  box([.167, .073, .114], 0x263947, tool, [0, -.121, 0]);
  box([.162, .008, .105], 0x405765, tool, [0, -.158, 0]);
  const aperture = [.049, -.164, 0];
  const laserWindow = box([.028, .008, .070], 0xf94943, tool, aperture, true);
  if (laserOn) showLaserAt(work, laserWindow, laserOn);
  const objective = disk(.026, .010, colors.glass, tool, [-.045, -.163, 0]);
  objective.rotation.z = -.18;
  return aperture;
}

function mountCpmsRing(work, tool, withLed) {
  const ring = work.group(tool, "CPMS-Kameratraeger");
  const rim = work.shape(new Three.TorusGeometry(.114, .021, 12, 32), colors.metal, ring, [0, -.040, 0]);
  rim.rotation.x = Math.PI / 2;
  const cameras = [];
  for (let i = 0; i < 3; i++) {
    const module = work.group(ring);
    module.rotation.y = i * 2 * Math.PI / 3;
    cameraModule(work, module);
    if (withLed && i === 1) {
      work.box([.075,.022,.026], colors.scanner, module, [0,-.042,.167]);
      work.box([.061,.012,.006], 0xffda88, module, [0,-.042,.183], true);
    }
    cameras.push(module);
  }
  return {ring, cameras};
}

function workpieceCell(work, files, shot, revised, shorterDistance, approach) {
  const {scene, group, box, disk, rod, track, scale, camera, shape} = work;
  const {tool, joints} = importRobot(work, files, () => []);
  const aperture = mountScanner(work, tool, approach ? scanStartFrame / approachRate : 0);
  const detail = shot === "flansch-detail";
  const lighting = shot === "zielbeleuchtung";
  const flange = shot === "flansch-frei" || shot === "flansch-uebersicht";
  const hasCpms = detail || lighting || flange || shot === "scan-mit-cpms" || shot === "pose-frei";
  const neutral = -.24;
  const makePose = (angle) => scanPose(angle, revised ? -.30 : 0);
  const applyPose = (pose) => {
    joints.forEach(({child, axis}, i) => child.quaternion.setFromAxisAngle(axis, pose[i]));
    tool.updateWorldMatrix(true,false);
  };
  const placeArm = (angle) => applyPose(makePose(angle));
  placeArm(neutral);
  const center = tool.getWorldPosition(new Three.Vector3());
  const fixture = center.clone();
  if (shorterDistance) fixture.x += .009;
  const floorHeight = -.027;
  box([5.5, .055, 4.8], colors.floor, scene, [.5, floorHeight - .0275, 0]);
  for (let i = -9; i <= 9; i++) {
    box([5.2, .001, .003], colors.grid, scene, [.5, floorHeight + .001, i * .24]);
    box([.003, .001, 4.6], colors.grid, scene, [i * .24, floorHeight + .001, 0]);
  }
  const upperFaceY = tool.localToWorld(vector(aperture)).y - .220;
  const fixtureRise = shorterDistance ? upperFaceY - .620 : 0;
  const benchTop = revised ? .508 + fixtureRise : .578;
  box([.87, .06, .75], colors.table, scene, [fixture.x, benchTop - .03, fixture.z]);
  const legHeight = revised ? benchTop - .06 - floorHeight : .535;
  for (const x of [-.38, .38]) for (const z of [-.315, .315]) {
    box([.055, legHeight, .055], colors.stand, scene, [fixture.x + x, revised ? floorHeight + legHeight/2 : .272, fixture.z + z]);
  }
  const baseY = benchTop + .032;
  box(revised ? [.33,.032,.47] : [.71,.032,.63], 0x586d76, scene, [fixture.x, benchTop+.016, fixture.z]);
  const clampX = revised ? .135 : .31;
  const clampZ = revised ? .195 : .258;
  for (const x of [-clampX, clampX]) for (const z of [-clampZ, clampZ]) {
    box(revised ? [.046,.026,.054] : [.068,.039,.073], colors.scanner, scene, [fixture.x + x, revised ? baseY+.013 : .623, fixture.z + z]);
    disk(revised ? .014 : .017, revised ? .016 : .018, colors.metal, scene, [fixture.x + x, revised ? baseY+.035 : .650, fixture.z + z]);
  }
  // The three top faces share the same cross-section along the length of the workpiece.
  const faces = revised
    ? [[-.096,.575 + fixtureRise],[-.036,.575 + fixtureRise],
      [.021,.620 + fixtureRise],[.079,.620 + fixtureRise]]
    : [[-.26,.665],[-.101,.665],[.025,.755],[.26,.755]];
  const depth = revised ? .33 : .50;
  const section = new Three.Shape();
  section.moveTo(faces[0][0], baseY);
  for (const [x,y] of faces) section.lineTo(x,y);
  section.lineTo(faces.at(-1)[0], baseY);
  section.closePath();
  shape(new Three.ExtrudeGeometry(section, {depth, bevelEnabled:false}),
    0xa6c4ce, scene, [fixture.x,0,fixture.z-depth/2]);
  for (const side of [-1,1]) {
    const edge = fixture.z + side*depth/2;
    for (let i = 1; i < faces.length; i++) {
      const [x,y] = faces[i-1];
      const [u,v] = faces[i];
      rod(scene,[fixture.x+x,y+.001,edge],[fixture.x+u,v+.001,edge],.0011,0xd4edf2);
    }
  }
  let litTarget;
  let litCamera;
  if (hasCpms) {
    const {ring,cameras} = mountCpmsRing(work,tool,lighting);
    const guides = group(scene);
    if (flange) {
      ring.scale.setScalar(.0001);
      scale(ring,[0,1.75,4.25,24],[.0001,.0001,1,1]);
      guides.scale.setScalar(.0001);
      scale(guides,[0,14.37,14.73,24],[.0001,.0001,1,1]);
    }
    // Obtain the sight lines of the fully assembled, stationary CPMS.
    ring.scale.setScalar(1);
    scene.updateMatrixWorld(true);
    cameras.forEach((module,index) => {
      const start = module.localToWorld(vector([0,-.077,.184]));
      const target = module.localToWorld(vector([0,-.077,1.00]));
      const direction = target.clone().sub(start).setY(0).normalize();
      const x = target.x - .018*direction.x;
      const z = target.z - .018*direction.z;
      const angle = Math.atan2(-direction.x,-direction.z);
      const height = Math.max(target.y + .09,1.19);
      box([.026,height,.030], colors.stand, scene, [target.x,height/2,target.z]);
      for (const y of [target.y-.30,target.y]) {
        const illuminated = lighting && index === 1 && y === target.y;
        const board = marker(work,scene,.134,[x,y,z],angle,illuminated);
        if (illuminated) {
          litTarget = board;
          litCamera = module;
        }
      }
      box([.12,.029,.13],colors.stand,scene,[target.x,.017,target.z]);
      for (let n=0;!lighting && n<14;n++) {
        const a = start.clone().lerp(target,n/14);
        const b = start.clone().lerp(target,(n+.54)/14);
        rod(guides,a.toArray(),b.toArray(),.0022,[colors.teal,colors.amber,0xe0b4e5][index]);
      }
    });
    if (flange) ring.scale.setScalar(.0001);
    if (shot === "scan-mit-cpms" || detail) guides.scale.setScalar(.0001);
  }

  const targetTop = [center.x-.015,shorterDistance ? .89 : revised ? .82 : .69,center.z];
  const offset = (dx,dy,dz) => [center.x+dx,dy,center.z+dz];
  const closeEye = offset(.48,1.27,-1.30);
  const closeFocus = [center.x-.10,.87,center.z];
  const wideEye = offset(.14,1.95,-2.51);
  const wideFocus = [center.x-.13,.83,center.z+.095];
  if (approach) {
    const eye = [1.87,1.59,-2.22];
    const focus = [.46,.84,.115];
    camera([[0,eye,focus],[14.2,eye,focus]],37);
    coordinatedScan(work,tool,joints,applyPose,aperture,fixture,faces,depth,neutral);
    return;
  }
  if (shot === "scanner-anfang") {
    camera([[0,[1.75,1.66,-2.78],[.53,.82,.05]],
      [4.80,[1.68,1.60,-2.52],[.59,.78,.13]],[13.10,offset(.19,revised ? 1.18 : 1.37,-1.42),targetTop],
      [18.7,offset(-.39,1.20,-1.10),targetTop],[23,offset(-.39,1.20,-1.10),targetTop]],37);
  } else if (shot === "scanner-nah") {
    if (revised) {
      camera([[0,offset(-.30,1.02,-.93),targetTop],[3.9,offset(-.43,.91,-.85),targetTop],
        [10.2,offset(-.34,.95,-.92),targetTop],[23,offset(-.34,.95,-.92),targetTop]],42);
    } else {
      camera([[0,offset(-.36,1.24,-1.12),targetTop],[3.9,offset(-.51,1.19,-1.04),targetTop],
        [10.2,offset(-.39,1.23,-1.12),targetTop],[23,offset(-.39,1.23,-1.12),targetTop]],35);
    }
  } else if (shot === "scan-mit-cpms") {
    camera([[0,[1.75,1.66,-2.82],[.53,.81,.08]],[8.2,[1.71,1.59,-2.62],[.60,.81,.14]],
      [23,[1.71,1.59,-2.62],[.60,.81,.14]]],39);
  } else if (lighting) {
    scene.updateMatrixWorld(true);
    const lamp = litCamera.localToWorld(vector([0,-.042,.189]));
    const board = litTarget.getWorldPosition(new Three.Vector3());
    const focus = lamp.clone().lerp(board,.32).toArray();
    const close = [1.60,1.48,-.10];
    const view = camera([[0,[1.76,1.53,-.20],focus],[3.8,close,focus],[24,close,focus]],42);
    showIllumination(work, lamp, litTarget);
    componentLeader(work, view, close, focus, [42,19.5], lamp, 4.45, 24);
  } else if (detail || (revised && flange)) {
    const keyframes = detail
      ? [[0,closeEye,closeFocus],[12,closeEye,closeFocus]]
      : [[0,[1.70,1.70,-2.75],[.49,.80,.12]],[3.0,[1.67,1.67,-2.62],[.52,.82,.13]],
        [5.8,closeEye,closeFocus],[14.41,closeEye,closeFocus],[18.9,wideEye,wideFocus],[24,wideEye,wideFocus]];
    const view = camera(keyframes,39);
    if (shot !== "flansch-uebersicht") {
      scene.updateMatrixWorld(true);
      const head = tool.localToWorld(vector([0,-.040,.115]));
      const scanner = tool.localToWorld(vector([-.060,-.122,.056]));
      componentLeader(work, view, closeEye, closeFocus, [25,32.8], head, detail ? 1.55 : 6.806, detail ? 12 : 14.372);
      componentLeader(work, view, closeEye, closeFocus, [25,48.4], scanner, detail ? 3.39 : 11.41, detail ? 12 : 14.372);
    }
  } else if (shot === "flansch-frei") {
    const focus=[center.x,.87,center.z];
    camera([[0,[1.75,1.65,-2.65],[.60,.79,.13]],[3.0,[1.75,1.64,-2.62],[.63,.81,.13]],
      [5.8,offset(.72,1.43,-1.43),focus],[12.0,offset(.69,1.41,-1.38),focus],
      [14.2,offset(.80,1.48,-1.46),focus],
      [19.50,offset(1.63,1.60,-2.20),[center.x-.10,.86,center.z]],
      [24,offset(1.63,1.60,-2.20),[center.x-.10,.86,center.z]]],39);
  } else {
    if (revised) {
      const poseEye = offset(.22,1.84,-2.37);
      camera([[0,wideEye,wideFocus],[8.3,poseEye,wideFocus],[26,poseEye,wideFocus]],39);
    } else {
      camera([[0,offset(1.63,1.60,-2.20),[center.x-.10,.86,center.z]],
        [9.4,offset(1.49,1.66,-2.10),[center.x-.08,.85,center.z]],
        [14.7,offset(1.44,1.70,-1.98),[center.x-.07,.84,center.z]],
        [26,offset(1.53,1.67,-2.08),[center.x-.10,.85,center.z]]],39);
    }
    const axes = group(tool);
    drawAxes(work, axes, .24);
    axes.scale.setScalar(.0001);
    scale(axes,[0,8.73,9.14,26],[.0001,.0001,1,1]);
    const turns = group(axes);
    drawTurns(work,turns,.16);
    turns.scale.setScalar(.0001);
    scale(turns,[0,9.64,10.1,26],[.0001,.0001,1,1]);
  }

  const moving = ["scanner-anfang","scanner-nah","scan-mit-cpms"].includes(shot);
  if (!moving) {
    plotLaserOnPiece(work, tool, aperture, fixture, faces, depth, [0], () => placeArm(neutral), revised, shorterDistance);
    placeArm(neutral);
    return;
  }
  const sweep = [[0,-.305],[2.2,-.296],[7,-.268],[12,-.229],[16.5,-.203],[20,-.181],[23,-.173]];
  const anglesAt = (time) => {
    const i = sweep.findIndex(entry => entry[0] > time);
    if (i < 1) return sweep.at(-1)[1];
    const [t0,a0]=sweep[i-1], [t1,a1]=sweep[i];
    return a0+(a1-a0)*(time-t0)/(t1-t0);
  };
  for (const [i,{child,axis}] of joints.entries()) {
    const values=sweep.map(([,turn])=>new Three.Quaternion().setFromAxisAngle(axis,makePose(turn)[i]).toArray());
    track(child,"quaternion",sweep.map(([time])=>time),values);
  }
  const frames=Array.from({length:23*30+1},(_,i)=>i/30);
  plotLaserOnPiece(work, tool, aperture, fixture, faces, depth, frames,
    (time)=>placeArm(anglesAt(time)), revised, shorterDistance);
  placeArm(sweep[0][1]);
}

function componentLeader(work, camera, eye, focus, label, part, begins, ends) {
  const view = camera.clone();
  view.position.set(...eye);
  view.lookAt(...focus);
  view.updateMatrixWorld(true);
  const projected = part.clone().project(view);
  if (Math.abs(projected.x) >= 1 || Math.abs(projected.y) >= 1) {
    throw Error("The annotation target is outside the detail shot.");
  }
  const layer = work.group(work.scene);
  const at = (x,y) => new Three.Vector3(x,y,.76).unproject(view);
  const start = at(label[0]/50-1,1-label[1]/50);
  const end = at(projected.x,projected.y);
  work.rod(layer,start.toArray(),end.toArray(),.00041,colors.white);
  work.shape(new Three.SphereGeometry(.00125,12,8),colors.white,layer,end.toArray(),true);
  layer.scale.setScalar(.000001);
  work.scale(layer,[0,begins-.004,begins,ends-.004,ends],[.000001,.000001,1,1,.000001]);
}

function showIllumination(work, lamp, board) {
  const corners = [[-.064,-.064],[.064,-.064],[.064,.064],[-.064,.064]].map(([x,y]) =>
    board.localToWorld(vector([x,y,.009])));
  const vertices = corners.flatMap((point,index) =>
    [...lamp.toArray(),...point.toArray(),...corners[(index+1)%corners.length].toArray()]);
  const geometry = new Three.BufferGeometry();
  geometry.setAttribute("position",new Three.Float32BufferAttribute(vertices,3));
  geometry.computeVertexNormals();
  const beam = work.shape(geometry,0xffcf76,work.scene,[0,0,0],true);
  beam.material.transparent = true;
  beam.material.opacity = .13;
  beam.material.side = Three.DoubleSide;
  beam.material.depthWrite = false;
}

function showLaserAt(work, object, time) {
  const hidden = .000001;
  object.scale.setScalar(hidden);
  work.scale(object,[0,time-1/approachRate,time],[hidden,hidden,1]);
}

// Axes 2, 3 and 5 keep the tool vertical. Axis 6 cancels the base yaw.
function solveScanPose(goal, seed, neutral, applyPose, outlet) {
  const angles = ([base,shoulder,elbow]) =>
    [base,shoulder,elbow,0,Math.PI/2-shoulder-elbow,base-neutral];
  const forward = (parameters) => {
    applyPose(angles(parameters));
    return outlet();
  };
  let parameters = seed;
  const step = .00001;
  for (let iteration=0; iteration<12; iteration++) {
    const point = forward(parameters);
    const error = goal.clone().sub(point);
    if (error.length() < .000002) return angles(parameters);
    const columns = parameters.map((_,axis) =>
      forward(parameters.map((value,i)=>value+(i === axis ? step : 0))).sub(point).divideScalar(step));
    const jacobian = new Three.Matrix3().set(
      ...[0,1,2].flatMap(axis=>columns.map(column=>column.getComponent(axis))),
    );
    if (Math.abs(jacobian.determinant()) < .000001) {
      throw Error("The scan passes a singular robot configuration.");
    }
    const change = error.applyMatrix3(jacobian.invert());
    parameters = parameters.map((value,i)=>value+change.getComponent(i));
  }
  throw Error("The robot scan does not reach the requested tool position.");
}

function coordinatedScan(work,tool,joints,applyPose,aperture,fixture,faces,depth,neutral) {
  const scanEndFrame = 417;
  const blend = (u) => u*u*u*(10+u*(-15+6*u));
  const times = Array.from({length:scanEndFrame+1},(_,frame)=>frame/approachRate);
  const outlet = () => tool.localToWorld(vector(aperture));
  const height = outlet().y;
  const scanCenterX = fixture.x + (faces[0][0]+faces.at(-1)[0])/2;
  const scanTimes = times.slice(scanStartFrame);
  let seed = [neutral,-.08,.36];
  const scans = scanTimes.map((_,i)=>{
    const progress = blend(i/(scanTimes.length-1));
    const goal = vector([scanCenterX,height,fixture.z+.125-.25*progress]);
    const pose = solveScanPose(goal,seed,neutral,applyPose,outlet);
    seed = pose.slice(0,3);
    return pose;
  });
  const park = [-.65,-.50,.64,0,1.02,.24];
  const poses = times.slice(0,scanStartFrame).map((_,i)=>{
    const progress = blend(i/scanStartFrame);
    return park.map((angle,joint)=>Three.MathUtils.lerp(angle,scans[0][joint],progress));
  }).concat(scans);
  const toolBounds = new Three.Box3();
  poses.forEach((pose,frame)=>{
    joints.forEach(({lower,upper,speed},i)=>{
      if (pose[i] < lower || pose[i] > upper ||
          (frame > 0 && Math.abs(pose[i]-poses[frame-1][i])*approachRate > speed)) {
        throw Error(`Joint ${i+1} exceeds its URDF limit at frame ${frame}.`);
      }
    });
    applyPose(pose);
    if (toolBounds.setFromObject(tool).min.y < faces.at(-1)[1]+.12) {
      throw Error(`The scanner has insufficient clearance at frame ${frame}.`);
    }
  });
  joints.forEach(({child,axis},i)=>{
    const values = poses.map(pose=>new Three.Quaternion().setFromAxisAngle(axis,pose[i]).toArray());
    work.track(child,"quaternion",times,values);
  });
  plotLaserOnPiece(work,tool,aperture,fixture,faces,depth,scanTimes,
    time=>applyPose(poses[Math.round(time*approachRate)]),true,true);
  applyPose(park);
}

// Intersect each planar top face with the scanner's laser plane. All top faces
// are extruded along Z, so only the two longitudinal ends need clipping.
function plotLaserOnPiece(work, tool, aperture, center, profile, depth, times, placeArm, revised, shorterDistance) {
  const {scene, rod, track} = work;
  const up = vector([0,1,0]);
  const minZ = center.z-depth/2;
  const maxZ = center.z+depth/2;
  const pieces = profile.slice(1).map(() => ({positions:[], rotations:[], lengths:[]}));
  for (const time of times) {
    placeArm(time);
    const outlet = tool.localToWorld(vector(aperture));
    const across = tool.localToWorld(vector([1+aperture[0],aperture[1],0])).sub(outlet);
    if (Math.abs(across.z) < .9) throw Error("Scanner geometry rotated out of the planned scan plane.");
    const point = ([x,y]) => {
      const px = center.x+x;
      const projected = vector([px,y,outlet.z-across.x*(px-outlet.x)/across.z]);
      if (revised) {
        const drop = outlet.y-y;
        const radial = Math.hypot(projected.x-outlet.x, projected.z-outlet.z);
        const angle = Three.MathUtils.radToDeg(Math.atan2(radial,drop));
        // wenglor MLWL2x2 measurement field, interpolated from the two ends.
        const fieldWidth = .120 + (drop - .120) * (.395 - .120) / (.470 - .120);
        const outside = shorterDistance
          ? drop < .120 || drop > .470 || 2 * radial > fieldWidth
          : drop < .35 || drop > .43 || angle > 17;
        if (outside) {
          throw Error(`Workpiece at ${time.toFixed(3)} s exceeds scanner geometry: ${drop.toFixed(3)} m, ${angle.toFixed(1)}°.`);
        }
      }
      projected.y += revised ? .0014 : .0035;
      return projected;
    };
    for (const [index,piece] of pieces.entries()) {
      const a=point(profile[index]), b=point(profile[index+1]);
      const offset=b.z-a.z;
      let lo=0,hi=1;
      if (Math.abs(offset) > 1e-6) {
        const t0=(minZ-a.z)/offset,t1=(maxZ-a.z)/offset;
        lo=Math.max(0,Math.min(t0,t1));
        hi=Math.min(1,Math.max(t0,t1));
      } else if (a.z < minZ || a.z > maxZ) {
        hi=-1;
      }
      if (hi <= lo) throw Error("The scan plane misses a workpiece face.");
      const start=a.clone().lerp(b,lo), end=a.clone().lerp(b,hi), direction=end.clone().sub(start);
      piece.positions.push(start.lerp(end,.5).toArray());
      piece.rotations.push(new Three.Quaternion().setFromUnitVectors(up,direction.clone().normalize()).toArray());
      piece.lengths.push([1,direction.length(),1]);
    }
  }
  const laser = times[0] === 0 ? scene : work.group(scene,"Laserlinie");
  if (laser !== scene) showLaserAt(work,laser,times[0]);
  for (const piece of pieces) {
    const segment = rod(laser,[0,0,0],[0,1,0],revised ? .0021 : .0044,0xff383a);
    segment.position.fromArray(piece.positions[0]);
    segment.quaternion.fromArray(piece.rotations[0]);
    segment.scale.fromArray(piece.lengths[0]);
    if (times.length > 1) {
      track(segment,"position",times,piece.positions);
      track(segment,"quaternion",times,piece.rotations);
      track(segment,"scale",times,piece.lengths);
    }
  }
}
