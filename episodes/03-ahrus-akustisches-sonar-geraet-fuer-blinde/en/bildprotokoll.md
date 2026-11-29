# AHRUS 3D · English visual and branding record

The [storyboard](storyboard.md) places 91 scenes on the approved English podcast timeline. It uses the prototype photographs, diagrams and models from the [German edition](../de/varianten/3d/bildprotokoll.md). The original study defines the device specifications, the reported comparison cases and the scope of the four-participant evaluation. [HCII paper](https://owli-ai.com/papers/AHRUS_HCII_final.pdf)

## Visuals

- Four scenes use the existing fictional corridor photographs and their versions with wall or opening highlights. The on-screen label is “AI illustration”. The source files and original prompts are documented in the [German image record](../de/bildprotokoll.md).
- The original English research graphics provide the prototype photograph, the transducer close-up, the azimuth and elevation examples, the demodulation figure and the system diagram. The existing approved crops are used with English headings and explanatory text.
- Localised SVGs in `assets/approved/ahrus-en/` preserve the German drawings and replace the German labels. The English vectors for the two chirp directions, burst and pause, delayed pulses and the IMU and vibration motor explain the relevant relationships with fewer labels. The noise trace is a schematic irregular sequence.
- The specifications, wavelength, aperture and range cards use the paper’s units. The mast and car examples identify Table 1 as their source. The study cards identify the separate test conditions and the small sample. Comments about safety, all-angle detection and improvement through training are framed according to the evidence recorded in the [transcript notes](transkriptprotokoll.md).

## Three.js motion

Thirty scenes use the geometry from the German 3D edition. Four clips use the same geometry and a revised schedule in [animation-timing.json](animation-timing.json). Times below are on the original podcast clock. The spoken cue times come from the approved word alignment.

| Shot | Spoken cue | Movement |
| --- | --- | --- |
| Tilted wall | 04:20.799 · “tilted” | The wall rotates and the dashed reflected path changes direction. |
| Localisation sweep | 12:21.326 · “sweep” | The beam rotates from the wall toward the bush. |
| Triangulation | 20:02.496 · “stretches” | The marker begins moving to the second origin and arrives during the reference to the arm. |
| Reflection recap | 22:39.445 · “unfavorable” | The wall rotates and the dashed path moves away from the listener. |

From the repository root with locked video dependencies installed:

~~~bash
node episodes/03-ahrus-akustisches-sonar-geraet-fuer-blinde/de/varianten/3d/modelle.mjs
node episodes/03-ahrus-akustisches-sonar-geraet-fuer-blinde/de/varianten/3d/modelle.mjs episodes/03-ahrus-akustisches-sonar-geraet-fuer-blinde/en/animation-timing.json
uv run --locked owli prepare episodes/03-ahrus-akustisches-sonar-geraet-fuer-blinde/en/episode.json
~~~

The two generator invocations stage the base and retimed GLBs under `data/scene-assets/`. The default invocation reproduced all ten German GLB files byte for byte in a separate verification run.

## Branding and review

- The light title card adapts the approved series layout with the English AHRUS title, the horizontal IncluLearn.ai logo and the THM logo. It is a lossless Full HD PNG.
- The English funding card and Google-/Charon recording come from the [approved English branding](../../04-projekt-vorstellung-inclulearn-ai/en/bildprotokoll.md). The funding acknowledgement refers to IncluLearn.ai. The original English AHRUS podcast measures −24.8 LUFS. The reused narration measures −24.9 LUFS. The last corridor image holds for the two-second pause before the narration.
- The local review at `data/image-review/ahrus-en-3d/AHRUS-EN-Storyboard-Review.html` includes all scenes, both branding cards and an extra frame for each of the four timed movements. The storyboard and motifs were approved in chat for the [moving preview](vorschau.md).
