# Creation of Way-Buddy · English v3 visual record

The [German third edition](../de/storyboard.md) provides the illustrations, scene vocabulary and diagram style. The [approved English transcript](transkriptprotokoll.md) sets the sequence and the timing of the 66 English scenes. The [storyboard](storyboard.md) records each cut in podcast and film time.

## AI illustrations

Six previously approved fictional illustrations appear with the visible label “AI illustration”. The [German image record](../de/bildprotokoll.md) contains their provenance, original Codex prompts and approvals.

| Reused asset | Use in the English edition |
| --- | --- |
| `baustelle-v1.png` | The opening places the data problem on a sidewalk with a construction obstruction. |
| `fuehrhund-v1.png` | The guide dog and handler illustrate an existing orientation aid mentioned in the podcast. |
| `gehweg-v1.png` | The bicycle and low branch give the hosts' description of a changing sidewalk a concrete setting. |
| `blickwinkel-v1.png` | Two views of the same corner illustrate the difference between camera perspectives. |
| `tragekonzept-v1.png` | The chest mount illustrates one possible position for a phone camera. |
| `testplanung-v1.png` | The planning scene accompanies future evaluation and the closing source acknowledgement. |

The original PNG files are reused from `assets/approved/waybuddy/`. The existing editorial image layout crops them to fill the frame and places the English heading and illustration label over the image. The guide dog is shown as a still. The other images use the approved gentle zoom.

## Vector graphics

- The English SVGs under `assets/approved/waybuddy-en/v3/` translate the German diagrams for scene context, annotation, model inputs, IoU and on-device processing. The underlying drawings, hatching and color assignments are reused. The dataset stacks name BGH-A and BBGH, with Sidewalk Semantic identified as the additional source. The two existing route diagrams use geometry without text and are referenced directly.
- The numerical panels use the workshop paper for the 79.2% sidewalk IoU against the manually annotated subset, the 293 → 215 image selection, and the model comparisons reported in Tables 4 and 5. The selection bar represents the exact counts, with percentages rounded to whole numbers. The dataset averages are the descriptive figures stated in section 5.3. [ECCV workshop paper](https://owli-ai.com/papers/ECCV_Workshop_2026_Paper_web.pdf)
- The synthetic-image diagram follows the description in the podcast. The U-Net comparison on screen names the offline-augmentation condition from Table 5. The Fast-SCNN speed card attributes 232.5 fps to the benchmark cited in the podcast. The smartphone cards show separate inference times for DeepLabV3+ and BiSeNetV2, with the rate calculated from each per-frame time. The cards retain their relative positions as the second measurement is introduced.
- The road–sidewalk comparison, mask overlap, route planning and field-evaluation graphics clarify what the measured quantities describe. The visual treatment of the 70% passage explains the need for a separate navigation evaluation. [WayBuddy project page](https://owli-ai.com/en/apps/way-buddy/)

## Branding and review

- The title card uses the approved light IncluLearn.ai template and its title layer. The THM/EU outro and English Google Charon WAV are reused from the [approved English branding](../../04-projekt-vorstellung-inclulearn-ai/en/bildprotokoll.md). The original podcast measures −24.8 LUFS and the Charon recording −24.9 LUFS. The final sidewalk-research image holds through the two-second pause after the original podcast.
- The local gallery at `data/image-review/waybuddy-en-v3/WayBuddy-EN-Storyboard-Review.html` shows 68 checked Remotion stills, including both branding cards. A button on each podcast scene plays the corresponding passage of the English original. Chromium verified image loading and audio seeking. The storyboard and motifs were approved in chat for the [moving preview](vorschau.md).
