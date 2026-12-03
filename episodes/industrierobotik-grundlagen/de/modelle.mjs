// Aufruf aus dem Repository-Stamm. Chromium wird ausschließlich lokal gestartet.
import {spawn} from "node:child_process";
import {mkdtemp, mkdir, readFile, readdir, rm, writeFile} from "node:fs/promises";
import {createRequire} from "node:module";
import {createServer} from "node:net";
import {tmpdir} from "node:os";
import {join, resolve} from "node:path";
import {setTimeout as sleep} from "node:timers/promises";

const video = resolve("video");
const requireVideo = createRequire(join(video,"package.json"));
const {build} = requireVideo("esbuild");
const {outputFiles:[bundle]} = await build({
  entryPoints:["episodes/industrierobotik-grundlagen/de/modelle-web.mjs"],
  nodePaths:[join(video,"node_modules")],
  bundle:true, format:"iife", write:false,
});

const sourceArg = process.argv.slice(2).find(argument => !argument.startsWith("--"));
const source = resolve(sourceArg ?? "assets/models/abb-irb2400");
const meshes = (await readdir(join(source,"meshes"))).filter(entry => entry.endsWith(".dae")).sort();
const files = await Promise.all(["abb-irb2400.urdf", ...meshes.map(entry => "meshes/" + entry)]
  .map(async name => [name, await readFile(join(source,name),"utf8")]));

// Use a dedicated loopback endpoint instead of relying on DevToolsActivePort.
const server = createServer();
await new Promise((ok,fail)=>{server.once("error",fail);server.listen(0,"127.0.0.1",ok);});
const port = server.address().port;
await new Promise((ok,fail)=>server.close(error=>error?fail(error):ok()));
const profile = await mkdtemp(join(tmpdir(), "robotik-glb-"));
const browser = spawn(process.env.REMOTION_BROWSER_EXECUTABLE ?? "chromium", [
  "--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-background-networking",
  "--disable-gpu", "--no-first-run", "--no-default-browser-check",
  "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1",
  "--remote-debugging-address=127.0.0.1", "--remote-debugging-port="+port,
  "--user-data-dir=" + profile, "about:blank",
], {stdio:["ignore","ignore","pipe"]});
let diagnostics = "", spawnError;
browser.stderr.on("data", chunk=>{diagnostics=(diagnostics+chunk.toString()).slice(-8000);});
browser.on("error", error=>{spawnError=error;});
let ws;
try {
  let tabs;
  for (let attempt=0;attempt<200;attempt++){
    if(spawnError)throw spawnError;
    if(browser.exitCode!==null)throw Error("Chromium exited "+browser.exitCode+": "+diagnostics);
    try {
      const response=await fetch("http://127.0.0.1:"+port+"/json/list",{signal:AbortSignal.timeout(500)});
      const list=await response.json();
      if(list.some(tab=>tab.type==="page")){tabs=list;break;}
    } catch { /* Chromium is still starting. */ }
    await sleep(150);
  }
  if(!tabs)throw Error("Chromium did not open a local debugging port: "+diagnostics);
  ws = new WebSocket(tabs.find(tab => tab.type === "page").webSocketDebuggerUrl);
  await new Promise((ok,fail) => {
    ws.addEventListener("open",ok,{once:true});
    ws.addEventListener("error",fail,{once:true});
  });
  let requestId = 0;
  const evaluate = (expression) => new Promise((ok,fail) => {
    const id = ++requestId;
    const onMessage = ({data}) => {
      const message = JSON.parse(data);
      if (message.id !== id) return;
      ws.removeEventListener("message",onMessage);
      if (message.error) fail(Error(message.error.message));
      else if (message.result.exceptionDetails) {
        fail(Error(message.result.exceptionDetails.exception?.description ?? "Error in Chromium."));
      } else ok(message.result.result.value);
    };
    ws.addEventListener("message",onMessage);
    ws.send(JSON.stringify({id,method:"Runtime.evaluate",params:{
      expression,awaitPromise:true,returnByValue:true,
    }}));
  });
  await evaluate(bundle.text);
  const out = resolve(process.env.ROBOTIK_OUT ?? "data/scene-assets/industrierobotik-grundlagen");
  const plan = JSON.parse(await readFile(join(out,"plan.json"),"utf8"));
  await evaluate("window.setupTeaching(" + JSON.stringify(Object.fromEntries(files)) + "," + JSON.stringify(plan) + ")");
  const requested = process.env.ROBOTIK_SCENE;
  const outputs = {};
  if (requested && !plan.scenes.some(s => s[0] === requested)) throw Error("Unknown scene: " + requested);
  for (const [id] of plan.scenes) {
    if (requested && id !== requested) continue;
    if (id === "outro" && !plan.mathCadScenes?.outro) continue;
    outputs[id] = await evaluate("window.exportTeachingScene(" + JSON.stringify(id) + ")");
  }
  await mkdir(out,{recursive:true});
  for (const [name, raw] of Object.entries(outputs)) {
    const file = join(out,name+".glb");
    await writeFile(file,Buffer.from(raw,"base64"));
    console.log(file);
  }
} finally {
  ws?.close();
  browser.kill();
  if (browser.exitCode === null) await sleep(450);
  await rm(profile,{recursive:true,force:true,maxRetries:3});
}
