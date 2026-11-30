import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import {createHash} from "node:crypto";
import {link, mkdir, readFile, readdir, rename, writeFile} from "node:fs/promises";
import {createRequire} from "node:module";
import {resolve} from "node:path";
import {isDeepStrictEqual} from "node:util";

const fps = 30;
const sourceAudioRate = 44100;
const toFrame = (ms) => Math.ceil(ms * fps / 1000);
const video = resolve("video");
const requireVideo = createRequire(resolve(video,"package.json"));
const {bundle} = requireVideo("@remotion/bundler");
const {selectComposition, renderFrames} = requireVideo("@remotion/renderer");
const output = resolve("data/renders/kreutzer-dissertation");
const original = resolve("data/audio/kreutzer-dissertation-de.m4a");
const projectVariant = "inclulearn-dark-projektbranding";
const variants = ["bildkorrektur","messgeometrie","arbeitsabstand","roboterfahrt","inclulearn-dark",projectVariant];
const requested = variants.filter(name=>process.argv.includes("--"+name));
assert(requested.length <= 1);
const [variant = null] = requested;
const previous = variant === projectVariant ? "roboterfahrt" : variants[variants.indexOf(variant)-1] ?? null;
const variantLabel = variant === projectVariant ? "IncluLearn-Dark-Projektbranding"
  : variant === "inclulearn-dark" ? "IncluLearn-Dark"
  : variant && variant[0].toUpperCase()+variant.slice(1);
const stem = "Millimeter-war-gestern-DE" + (variantLabel ? "-"+variantLabel : "");
const manifestPath = (name) => `data/manifests/kreutzer-dissertation-de${name ? "."+name : ""}.json`;
const manifest = await readFile(manifestPath(variant),"utf8");
const inputProps = {...JSON.parse(manifest), audio:null};
assert.equal(inputProps.burnCaptions,false);
const branding = inputProps.branding;
const intro = toFrame(branding?.introMs ?? 0);
const body = toFrame(inputProps.durationMs);
const bodyEnd = intro + body;
const outroStart = bodyEnd + toFrame(branding?.pauseBeforeOutroMs ?? 0);
const total = outroStart + toFrame(branding?.outroMs ?? 0);
const fade = branding ? Math.min(8,Math.floor(body/2)) : 0;
const preview = process.argv.includes("--vorschau");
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
  assert.equal(mapped.length,body);
  return mapped;
}

const bodyPlan = referenceFrames();
const timeline = Array.from({length:total},(_,frame)=>{
  if (frame < intro) return 0;
  // Use clean title images. The encoder fades through navy so the two titles never overlap.
  if (frame < bodyEnd) return intro+Math.max(fade,bodyPlan[frame-intro]);
  if (frame < outroStart) return intro+bodyPlan.at(-1);
  return outroStart;
});
const previewHead = branding
  ? toFrame(inputProps.scenes.find(scene=>scene.id === "zelle-soll-ist").endMs)
  : toFrame(inputProps.scenes.find(scene=>scene.id === "scanlinien-registrieren").endMs);
// End of the last complete sentence before the farewell starts in the original audio.
const previewTail = toFrame(1184732);
const plan = preview ? [
  ...timeline.slice(0,intro+previewHead),
  ...(branding ? timeline.slice(intro+previewTail) : []),
] : timeline;
const exportFrames = plan.length;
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
  const assets = [...props.scenes.map(scene=>scene.asset),props.branding?.intro,props.branding?.outro];
  for (const asset of new Set(assets.filter(Boolean))) {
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
  assert.equal(old.branding,undefined);
  for (const field of ["language","presentation","reserveSubtitleSpace","burnCaptions","durationMs"]) {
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
    const originalFrame = frame-intro;
    if (existing.has(frame) || originalFrame < fade || !oldFrames.has(originalFrame)
        || !unchanged.some(([a,b])=>a<=originalFrame && originalFrame<b)) continue;
    const file = oldFrames.get(originalFrame);
    const dest = resolve(framesDir,`element-${String(frame).padStart(String(total-1).length,"0")}.jpeg`);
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
const checkpoints = (branding ? [0,4900,5110,5350,11600,17200,25200,
  Math.floor((bodyEnd-1)*1000/fps),Math.floor((bodyEnd+20)*1000/fps),
  Math.floor((outroStart-4)*1000/fps),Math.floor((outroStart+30)*1000/fps)] :
  variant === "roboterfahrt" ? motionCheckpoints
  : !variant ? standard : variant === "bildkorrektur" ? revised : geometryCheckpoints)
  .filter(ms=>toFrame(ms)<(branding ? total : exportFrames));
const selected = [...new Set(sample ? checkpoints.map(ms=>timeline[toFrame(ms)]) : plan)];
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
    checkpoints.map(ms=>({ms,frame:timeline[toFrame(ms)],file:files.get(timeline[toFrame(ms)])})),null,2)+"\n");
} else if (!framesOnly) {
  assert(selected.every(frame=>files.has(frame)));
  const concat = resolve(framesDir,preview ? "bilder-vorschau.ffconcat" : "bilder.ffconcat");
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
  const duration = (exportFrames/fps).toFixed(9);
  const exportOutroStart = exportFrames-(total-outroStart);
  const narration = branding?.narration;
  const audioSamples = (frame)=>frame*sourceAudioRate/fps;
  const podcastAudio = preview
    ? `[1:a]asplit=2[h][t];[h]atrim=end_sample=${audioSamples(previewHead)},asetpts=PTS-STARTPTS,adelay=${branding?.introMs}:all=1[head];`
      + `[t]atrim=start_sample=${audioSamples(previewTail)},asetpts=PTS-STARTPTS[tail];[head][tail]concat=n=2:v=0:a=1[podcast]`
    : `[1:a]adelay=${branding?.introMs}:all=1[podcast]`;
  const audioMix = narration
    ? `[2:a]aresample=${sourceAudioRate},adelay=${audioSamples(exportOutroStart)}S:all=1[narration];`
      + "[podcast][narration]amix=inputs=2:duration=longest:normalize=0,"
    : "[podcast]";
  const audioGraph = `${podcastAudio};${audioMix}apad,atrim=duration=${duration}[program]`;
  const audioArgs = branding
    ? ["-filter_complex",audioGraph,"-map","[program]","-c:a","aac","-b:a","160k"]
    : ["-map","1:a:0","-c:a","copy"];
  const filters = [`fps=${fps}`,`trim=end_frame=${exportFrames}`,
    "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709","format=yuv420p"];
  if (branding) {
    const frames = 6;
    for (const cut of [intro,exportOutroStart]) {
      for (const [type,start] of [["out",cut-frames],["in",cut]]) {
        filters.push(`fade=t=${type}:s=${start}:n=${frames}:color=0x081a2a:enable='between(n,${start},${start+frames-1})'`);
      }
    }
  }
  const args=["-hide_banner","-nostdin","-v","error","-y","-stats_period","15","-progress","pipe:1",
    "-f","concat","-safe","0","-i",concat,"-i",original,
    ...(narration ? ["-i",resolve(video,"public",narration)] : []),
    "-map","0:v:0",...audioArgs,"-map_metadata","-1","-map_chapters","-1",
    "-vf",filters.join(","),
    "-c:v","libx264","-preset","veryfast","-crf","16","-threads","8",
    ...(preview ? ["-t",duration] : []),
    "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv",
    "-movflags","+faststart","-metadata:s:a:0","language=deu","-metadata","title=Millimeter war gestern",temporary];
  await new Promise((ok,fail)=>{
    const child=spawn("ffmpeg",args,{stdio:"inherit"});
    child.on("error",fail);
    child.on("exit",(code,signal)=>code===0 ? ok() : fail(Error(`FFmpeg ${code ?? signal}`)));
  });
  await rename(temporary,target);
  if (branding) {
    const toMs = frame=>Math.round(frame*1000/fps);
    const segments = preview
      ? [{startMs:0,endMs:toMs(previewHead),offsetMs:toMs(intro)},
        {startMs:toMs(previewTail),endMs:inputProps.durationMs,offsetMs:toMs(intro+previewHead-previewTail)}]
      : [{startMs:0,endMs:inputProps.durationMs,offsetMs:toMs(intro)}];
    if (narration) {
      segments.push({source:"funding",startMs:0,endMs:toMs(total-outroStart),offsetMs:toMs(exportOutroStart)});
    }
    await writeFile(resolve(output,"arbeit",exportStem+".tonsegmente.json"),JSON.stringify(segments,null,2)+"\n");
  }
  console.log(target);
}
