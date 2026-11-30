import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import {createHash} from "node:crypto";
import {link, mkdir, readFile, readdir, rename, writeFile} from "node:fs/promises";
import {createRequire} from "node:module";
import {resolve} from "node:path";
import {isDeepStrictEqual} from "node:util";

const fps = 30;
const toFrame = (ms) => Math.ceil(ms * fps / 1000);
const video = resolve("video");
const requireVideo = createRequire(resolve(video,"package.json"));
const {bundle} = requireVideo("@remotion/bundler");
const {selectComposition, renderFrames} = requireVideo("@remotion/renderer");
const output = resolve("data/renders/kreutzer-dissertation");
const original = resolve("data/audio/kreutzer-dissertation-de.m4a");
const variants = ["bildkorrektur","messgeometrie","arbeitsabstand","roboterfahrt"];
const requested = variants.filter(name=>process.argv.includes("--"+name));
assert(requested.length <= 1);
const [variant = null] = requested;
const previous = variants[variants.indexOf(variant)-1] ?? null;
const stem = "Millimeter-war-gestern-DE" + (variant ? "-"+variant[0].toUpperCase()+variant.slice(1) : "");
const manifestPath = (name) => `data/manifests/kreutzer-dissertation-de${name ? "."+name : ""}.json`;
const manifest = await readFile(manifestPath(variant),"utf8");
const inputProps = {...JSON.parse(manifest), audio:null};
assert.equal(inputProps.burnCaptions,false);
assert.equal(inputProps.branding,undefined);
const total = toFrame(inputProps.durationMs);
const preview = process.argv.includes("--vorschau");
const exportFrames = preview
  ? toFrame(inputProps.scenes.find(scene=>scene.id === "scanlinien-registrieren").endMs)
  : total;
const exportStem = preview ? stem+"-Vorschau" : stem;

function referenceFrames() {
  const mapped = [];
  for (const scene of inputProps.scenes) {
    const first = toFrame(scene.startMs);
    const end = toFrame(scene.endMs);
    assert.equal(mapped.length, first);
    const motionEnd = scene.type === "model"
      ? (scene.modelPlayback
        ? first + toFrame(scene.modelPlayback.endMs-scene.modelPlayback.startMs)
        : end-1)
      : scene.motion && scene.motion !== "static" ? end-1 : first;
    const transitions = new Set((scene.annotations ?? []).flatMap(({startMs,endMs}) =>
      [toFrame(scene.startMs+startMs),toFrame(scene.startMs+endMs)]));
    let ref = first;
    for (let frame = first; frame < end; frame++) {
      if (frame <= motionEnd || transitions.has(frame)) ref = frame;
      mapped.push(ref);
    }
  }
  assert.equal(mapped.length,total);
  return mapped;
}

const plan = referenceFrames().slice(0,exportFrames);
const rendererFiles = await Promise.all(["video.tsx","model.tsx","root.tsx","episode.tsx"].map(
  name => readFile(resolve(video,"src",name))
));
const content = new Map();
async function assetBytes(path) {
  if (!path) return Buffer.alloc(0);
  if (!content.has(path)) content.set(path,await readFile(resolve(video,"public",path)));
  return content.get(path);
}
async function cacheRevision(raw,props) {
  const h = createHash("sha256").update(raw);
  for (const asset of new Set(props.scenes.map(scene=>scene.asset).filter(Boolean))) {
    h.update(await assetBytes(asset));
  }
  for (const code of rendererFiles) h.update(code);
  return h.digest("hex").slice(0,16);
}
const revision = await cacheRevision(manifest,inputProps);
const framesDir = resolve(output,"arbeit",revision);
await mkdir(framesDir,{recursive:true});

const scan = (directory=framesDir) => readdir(directory).then(files => new Map(files.flatMap(name => {
  const match = /^element-(\d+)\.jpeg$/.exec(name);
  return match ? [[Number(match[1]),resolve(directory,name)]] : [];
})));
async function reuseBaseline(selected,existing) {
  const oldManifest = await readFile(manifestPath(previous),"utf8").catch(error=>{
    if (error.code !== "ENOENT") throw error;
    return null;
  });
  if (!oldManifest) return 0;
  const old = JSON.parse(oldManifest);
  for (const field of ["language","presentation","reserveSubtitleSpace","burnCaptions","durationMs","branding"]) {
    if (!isDeepStrictEqual(old[field],inputProps[field])) return 0;
  }
  const oldDir = resolve(output,"arbeit",await cacheRevision(oldManifest,old));
  const oldFrames = await scan(oldDir).catch(error=>{
    if (error.code !== "ENOENT") throw error;
    return new Map();
  });
  const oldScenes = new Map(old.scenes.map(scene=>[scene.id,scene]));
  const unchanged = [];
  for (const scene of inputProps.scenes) {
    const previous = oldScenes.get(scene.id);
    if (!previous) continue;
    const {asset:before,...beforeSettings} = previous;
    const {asset:after,...afterSettings} = scene;
    if (isDeepStrictEqual(beforeSettings,afterSettings) && (await assetBytes(before)).equals(await assetBytes(after))) {
      unchanged.push([toFrame(scene.startMs),toFrame(scene.endMs)]);
    }
  }
  let copied = 0;
  for (const frame of selected) {
    if (existing.has(frame) || !oldFrames.has(frame) || !unchanged.some(([a,b])=>a<=frame && frame<b)) continue;
    const file = oldFrames.get(frame);
    const dest = resolve(framesDir,file.split("/").at(-1));
    await link(file,dest);
    existing.set(frame,dest);
    copied++;
  }
  return copied;
}
const sample = process.argv.includes("--stichproben");
const framesOnly = process.argv.includes("--nur-bilder");
const standard = [0,33950,56800,70000,99940,128920,208000,231000,270000,314775,346250,364000,374000,397000,
  416000,446100,461800,473000,521000,534000,563000,602000,632000,653000,682000,712000,744000,767523,
  789100,810000,845000,896000,926000,941000,957000,975000,1015000,1038000,1078000,1124500,1168000,1192500];
const revised = [0,6800,11500,16700,20450,24500,34350,37660,40690,45600,60800,78800,105267,137900,140300,
  143300,149850,155900,158900,170200,195400,212000,299000,537800,591600,711300,874000,943600,948500,
  995500,1005433,1006800,1043800,1078000,1115900,1117900,1151800,1179070,1192500];
const geometryCheckpoints = [0,6800,11500,16700,20450,24500,34350,37660,40690,45600,53200,60800,78800,105267,
  137900,140300,143300,146850,149850,151900,154000,155900,158900,165900,170200,187900,195700,198400,207000,
  212000,299000,480900,484900,486800,492000,497200,537800,554000,591600,711300,874000,890000,900000,906400,910600,
  948500,1005433,1078000,1086000,1115900,1151800,1192500];
const motionCheckpoints = [0,6583,7135,8215,9515,10715,11383,11400,12615,14725,16915,18815,20450,
  24500,34350,37660,40690,45600,...geometryCheckpoints.filter(ms=>ms>=48085)];
const checkpoints = (variant === "roboterfahrt" ? motionCheckpoints
  : !variant ? standard : variant === "bildkorrektur" ? revised : geometryCheckpoints)
  .filter(ms=>toFrame(ms)<exportFrames);
const selected = [...new Set(sample ? checkpoints.map(ms=>plan[toFrame(ms)]) : plan)];
const existing = await scan();
if (variant) console.log(`Aus der vorherigen Fassung übernommen: ${await reuseBaseline(selected,existing)} Bilder`);
const missing = selected.filter(frame => !existing.has(frame));
console.log(`${exportFrames} Videoframes · ${new Set(plan).size} verschiedene Bilder · ${missing.length} zu rendern`);
if (missing.length) {
  const browserExecutable = process.env.REMOTION_BROWSER_EXECUTABLE ?? "/usr/local/bin/chromium";
  const options = {
    serveUrl: await bundle({entryPoint:resolve(video,"src/index.ts"),publicDir:resolve(video,"public"),symlinkPublicDir:true}),
    browserExecutable,chromiumOptions:{gl:"swangle"},inputProps,
  };
  const composition = await selectComposition({...options,id:"OwliPodcast"});
  assert.equal(composition.durationInFrames,total);
  let rendered = 0;
  await renderFrames({...options,composition,frames:missing,outputDir:framesDir,imageFormat:"jpeg",
    jpegQuality:94,scale:1,concurrency:sample ? 3 : 5,muted:true,
    onStart(){},onFrameUpdate(count){
      if (count >= rendered+180 || count === missing.length) {
        rendered=count;
        console.log(`Bilder ${count}/${missing.length}`);
      }
    },
  });
}
const files = await scan();
if (sample) {
  await writeFile(resolve(output,`stichproben${variant ? "-"+variant : ""}.json`),JSON.stringify(
    checkpoints.map(ms=>({ms,frame:plan[toFrame(ms)],file:files.get(plan[toFrame(ms)])})),null,2)+"\n");
} else if (!framesOnly) {
  assert(selected.every(frame=>files.has(frame)));
  const concat = resolve(framesDir,"bilder.ffconcat");
  const list = ["ffconcat version 1.0"];
  const add = (index,length) => {
    const escaped=files.get(index).replaceAll("'","'\\''");
    list.push(`file '${escaped}'`,"option framerate 30",`duration ${(length/fps).toFixed(10)}`);
  };
  for (let start=0;start<plan.length;) {
    let end=start+1;
    while (end<plan.length && plan[end]===plan[start]) end++;
    add(plan[start],end-start);
    start=end;
  }
  add(plan.at(-1),1);
  await writeFile(concat,list.join("\n")+"\n");
  const target=resolve(output,exportStem+".mp4");
  const temporary=resolve(output,"arbeit",exportStem+".encoding.mp4");
  const args=["-hide_banner","-nostdin","-v","error","-y","-stats_period","15","-progress","pipe:1",
    "-f","concat","-safe","0","-i",concat,"-i",original,
    "-map","0:v:0","-map","1:a:0","-map_metadata","-1","-map_chapters","-1",
    "-vf",`fps=30,trim=end_frame=${exportFrames},scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p`,
    "-c:v","libx264","-preset","veryfast","-crf","16","-threads","8",
    ...(preview ? ["-t",(exportFrames/fps).toFixed(9)] : []),
    "-c:a","copy","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv",
    "-movflags","+faststart","-metadata:s:a:0","language=deu","-metadata","title=Millimeter war gestern",temporary];
  await new Promise((ok,fail)=>{
    const child=spawn("ffmpeg",args,{stdio:"inherit"});
    child.on("error",fail);
    child.on("exit",(code,signal)=>code===0 ? ok() : fail(Error(`FFmpeg ${code ?? signal}`)));
  });
  await rename(temporary,target);
  console.log(target);
}
