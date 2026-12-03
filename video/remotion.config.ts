import {Config} from "@remotion/cli/config";

const renderer = process.env.OWLI_RENDER_GL;
if (renderer) {
  if (renderer !== "angle-egl" && renderer !== "swangle") {
    throw new Error("OWLI_RENDER_GL must be angle-egl or swangle");
  }
  Config.setChromiumOpenGlRenderer(renderer);
}
