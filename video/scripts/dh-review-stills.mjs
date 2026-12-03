import {readFileSync,writeFileSync,mkdirSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {resolve} from "node:path";
import {bundle} from "@remotion/bundler";
import {openBrowser,selectComposition,renderStill} from "@remotion/renderer";

const root=resolve(process.argv[2]);
const props=JSON.parse(readFileSync(process.argv[3]));
mkdirSync(root,{recursive:true});
const browser=await openBrowser("chrome",{browserExecutable:process.env.REMOTION_BROWSER_EXECUTABLE,chromiumOptions:{gl:"angle-egl"}});
try {
  const serveUrl=await bundle({entryPoint:fileURLToPath(new URL("../src/index.ts",import.meta.url)),onProgress:()=>{}});
  const settings={serveUrl,puppeteerInstance:browser,inputProps:props};
  const composition=await selectComposition({...settings,id:"OwliPodcast"});
  const catalogue=[];
  for(const scene of props.scenes){
    const steps=scene.mathBoard.steps;
    for(const [index,step] of steps.entries()){
      const end=steps[index+1]?.atMs??(scene.endMs-scene.startMs);
      const n=Math.floor((scene.startMs+(step.atMs+end)/2)*30/1000);
      const file=String(catalogue.length+1).padStart(3,"0")+"-"+scene.id+".png";
      await renderStill({...settings,composition,frame:n,output:resolve(root,file),imageFormat:"png"});
      catalogue.push({file,frame:n,scene:scene.id,at:Math.round(n*1000/30),title:step.title});
      console.log(file,n);
    }
  }
  writeFileSync(resolve(root,"catalogue.json"),JSON.stringify(catalogue,null,2)+"\n");
} finally {
  await browser.close({silent:true});
}
