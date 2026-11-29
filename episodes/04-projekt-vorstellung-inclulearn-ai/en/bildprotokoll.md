# IncluLearn.ai · English image and branding record

The [English storyboard](storyboard.md) follows the approved English transcript. Its 45 podcast scenes use the timing and examples in the English recording. The title card and funding card use the light layout from the approved German cut.

## Illustrations

The English cut reuses the approved fictional learning and teaching photographs from the German production. Remotion applies the same cover crop and a slow zoom. The photographs are labelled “AI illustration”.

| Motif | Approved source |
| --- | --- |
| Lecture hall | `assets/approved/inclulearn-ai/hoersaal-v1.png` |
| Study desk and braille display | `assets/approved/inclulearn-ai/skript-braillezeile-v1.png` |
| Reading at a braille display | `assets/approved/inclulearn-ai/braillezeile-bedienen-v1.png` |
| Lecturer comparing a sheet with the screen | `assets/approved/inclulearn-bildgeschichte/lehrkraft.png` |
| 3D printer | `assets/approved/inclulearn-ai/druckvorlage-v1.png` |
| Finger following a raised line | `assets/approved/inclulearn-ai/tastvorlage-v1.png` |
| Colleagues discussing tactile material | `assets/approved/inclulearn-ai/zusammenarbeit-v2.png` |
| Lecturer preparing existing materials | `assets/approved/inclulearn-ai/vorlesungsmaterial-v1.png` |
| Learners using paper and tactile forms | `assets/approved/inclulearn-ai/mint-teilhabe-v2.png` |
| Seminar group | `assets/approved/inclulearn-ai/lerngruppe-v1.png` |

The [original photo record and prompts](../de/bildprotokoll.md) and the [lecturer photo prompt](../de/varianten/bildgeschichte/bildprotokoll.md) apply. The English cut uses these existing files and requires no new image generation.

## Vectors and 3D

- The drawings for the pixel scan, musical analogy, castle and assembly instructions, tactile textures, project roles, work packages and closing question were drawn as SVGs. The closing question is identified as hypothetical. The early circuit example places R1 between terminals A and B and C1 between B and ground. Further scenes follow the A–R1–B connection.
- The figures for the screen reader, UML, SPICE, single source of truth, accessible formats, teacher review, Chart4Blind, STEM examples, consistent outputs and open source adapt the existing German vectors with English labels. In the review example, the draft’s C changes to B at “correct” in the original audio. The Chart4Blind figure depicts a line chart.
- The tactile scene reuses the A–R1–B geometry and camera movement from the German release. Run `node episodes/04-projekt-vorstellung-inclulearn-ai/de/varianten/bildgeschichte/tastrelief.mjs` from the repository root to reproduce the GLB. The camera travels from 84° to 29°. The neighbouring texture diagram is a conceptual example. The model shows an example route on a single material.

## Title and funding cards

- Both cards use the approved light V7 IncluLearn.ai logo, THM logo and `#F0E8D9` background. Text was translated within the German layout. Both cards were rasterized losslessly at 1920 × 1080 to preserve the logo artwork during the WebGL render.
- The English co-funding mark is the official positive RGB PNG imported in PES. Its SHA-256 is `669c3da5060c1bea2e07e3d9c461954ac25ba7f5471a41967145a39e5d99004d`. It was inserted with its original proportions and full text. At the chosen width the flag is about 162 px high. The other logo boxes are at most 120 px high. [European Commission download centre](https://ec.europa.eu/regional_policy/information-sources/logo-download-center_en)
- The English funding narration is the existing PES recording from commit `da59ff38d8a24c27c2cbc688d040b9f839b3978e`, file `public/assets/audio/timer-pwm-01-en/foerderhinweis.wav`. The PES audio manifest identifies Google TTS `google/gemini-3.8-flash-tts`, voice Charon, 24 kHz mono and 28.56 seconds. The source SHA-256 is `0eaeffcef163b1ccb62653d047cfbbd8f2a07e970f705172e42824d794582797`. The copy used in this edition applies a constant −6.9 dB gain adjustment to match the podcast at −24.9 LUFS. Its SHA-256 is `82b9ec45364f40ae9ac0ea6e882cee121ebb4e469ea7c5a8509d1fb7c6b6b082`. The funding card has 9.44 seconds of reading time after the narration. [Spoken text](foerdertext.txt)
- The last seminar image holds through the two silent seconds between the podcast and the narration. The funding card fades in across the final eight frames of the pause.

## Review

The storyboard and the motifs in their English layout were approved in chat for the moving preview. The local still review is `data/image-review/inclulearn-bildgeschichte-en/English-Storyboard-Review.html`.
