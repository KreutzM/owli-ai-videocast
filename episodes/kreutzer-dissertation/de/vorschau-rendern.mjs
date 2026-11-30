import {execFileSync} from "node:child_process";
import {mkdir, readFile, unlink} from "node:fs/promises";
import {createRequire} from "node:module";
import {resolve} from "node:path";

const video = resolve("video");
const requireVideo = createRequire(resolve(video,"package.json"));
const {bundle} = requireVideo("@remotion/bundler");
const {selectComposition, renderMedia, renderStill} = requireVideo("@remotion/renderer");

const source = resolve("data/audio/kreutzer-dissertation-de.m4a");
const output = resolve("data/Dissertationen/Kreutzer/pruefung/vorschau");
const manifests = resolve("data/manifests/kreutzer-dissertation-de.vorschau.json");
const inputProps = JSON.parse(await readFile(manifests,"utf8"));
const fps = 30;
const ranges = [
  ["01-einstieg", 0, 27883],
  ["02-auge-in-hand", 137564, 172528],
  ["03-kameraanordnung", 748726, 792983],
  ["04-simulationsergebnisse", 803573, 864525],
];
const frame = (milliseconds) => Math.ceil(milliseconds*fps/1000);
const browserExecutable = process.env.REMOTION_BROWSER_EXECUTABLE ?? "/usr/local/bin/chromium";

await mkdir(output,{recursive:true});
const settings = {
  serveUrl: await bundle({entryPoint:resolve(video,"src/index.ts"),publicDir:resolve(video,"public"),symlinkPublicDir:true}),
  browserExecutable, chromiumOptions:{gl:"swangle"}, inputProps:{...inputProps,audio:null},
};
const composition = await selectComposition({...settings,id:"OwliPodcast"});

if (process.argv.includes("--stills")) {
  const samples = [3200,9800,14500,146100,157900,169400,751200,765800,779500,808000,830000,838000,844100,852500];
  await mkdir(resolve(output,"stills"),{recursive:true});
  for (const ms of samples) {
    await renderStill({...settings,composition,frame:frame(ms),imageFormat:"jpeg",scale:2/3,
      output:resolve(output,"stills",String(ms).padStart(6,"0")+".jpg")});
  }
} else {
  const selected = process.argv.slice(2);
  const jobs = selected.length ? ranges.filter(([name])=>selected.includes(name)) : ranges;
  if (!jobs.length) throw Error("No preview selected.");
  for (const [name,start,end] of jobs) {
    const first = frame(start);
    const past = frame(end);
    const seconds = (past-first)/fps;
    const silent = resolve(output,name+".bild.mp4");
    const target = resolve(output,name+".mp4");
    console.log("Rendere", name, first, past-1);
    let progress = 0;
    await renderMedia({...settings,composition,frameRange:[first,past-1],scale:2/3,
      codec:"h264",x264Preset:"veryfast",crf:18,concurrency:3,muted:true,outputLocation:silent,
      onProgress({renderedFrames,totalFrames}){
        if (renderedFrames < progress + 120) return;
        progress = renderedFrames;
        console.log(name, renderedFrames, totalFrames ?? past-first);
      },
    });
    execFileSync("ffmpeg",["-nostdin","-v","error","-y","-i",silent,
      "-ss",(first/fps).toFixed(9),"-i",source,"-t",seconds.toFixed(9),
      "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k",
      "-movflags","+faststart", target],{stdio:"inherit"});
    await unlink(silent);
    console.log(target);
  }
}
