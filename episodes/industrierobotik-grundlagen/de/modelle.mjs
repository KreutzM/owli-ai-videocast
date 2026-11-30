// Aufruf aus dem Repository-Stamm. Chromium wird ausschließlich lokal gestartet.
import {spawn} from "node:child_process";
import {mkdtemp, mkdir, readFile, readdir, rm, writeFile} from "node:fs/promises";
import {createRequire} from "node:module";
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

const profile = await mkdtemp(join(tmpdir(), "robotik-glb-"));
const browser = spawn(process.env.REMOTION_BROWSER_EXECUTABLE ?? "chromium", [
  "--headless", "--no-sandbox", "--disable-dev-shm-usage", "--disable-background-networking",
  "--host-resolver-rules=MAP * ~NOTFOUND", "--remote-debugging-port=0",
  "--user-data-dir=" + profile, "about:blank",
], {stdio:["ignore","ignore","ignore"]});
let ws;
try {
  const portFile = join(profile,"DevToolsActivePort");
  let port;
  for (let attempt = 0; attempt < 100 && !port; attempt++) {
    const address = await readFile(portFile,"utf8").catch((error) => {
      if (error.code !== "ENOENT") throw error;
      return "";
    });
    port = address.split("\n")[0];
    if (!port) await sleep(100);
  }
  if (!port) throw Error("Chromium did not open a local debugging port.");
  const tabs = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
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
    if (id === "outro") continue;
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
