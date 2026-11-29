# AHRUS 3D · English full export

The corrected transcript and timing, [storyboard](storyboard.md) and [moving preview](vorschau.md) were approved in chat. The preview approval authorised the full render. The full export is ready for final review.

| Deliverable | Local file |
| --- | --- |
| Full MP4 | `data/renders/ahrus-en-3d/folge/AHRUS-EN-3D.mp4` |
| English SRT for YouTube | `data/captions/ahrus-en-3d-youtube.srt` |
| Media diagnostics | `data/renders/ahrus-en-3d/folge/ffprobe.json` and `Endkontrolle.txt` |
| Frames decoded for visual review | `data/renders/ahrus-en-3d/folge/Szenenkontrolle-1.jpg` through `Szenenkontrolle-6.jpg`, plus `Uebergaenge-und-3D-Bewegung.jpg` |

The 33:07.500 export has 59,625 frames at 1920 × 1080 and 30 fps. The MP4 contains one H.264 video stream and one English AAC audio stream at 48 kHz in mono. The manifest sets `burnCaptions` and `reserveSubtitleSpace` to `false`. The subtitle stream count is zero. The separate SRT has 549 cues and follows the full-film clock, including the five-second intro and the outro offset.

The verified English podcast (Git blob `c9ffe24d8663081815094423ad6f76cdfd6614d0`) starts at 00:05.000. It plays in full. The two-second silent interval begins at 32:27.500. The approved English Google Charon narration starts at 32:29.500 over the IncluLearn.ai, THM and EU funding card.

## Verification

- Both media streams start at zero and run for 1,987.500 seconds. `ffprobe` reports zero closed captions.
- Inspected images decoded from the MP4 across all 91 scenes, including the 30 Three.js scenes, both branding transitions and the comparison and evaluation graphics. Checked the four movements timed to the English narration.
- Compared 468 decoded frames across all scene cuts and the branding transitions with Full HD Remotion reference images. Compared 48 positions with the approved preview. The largest mean RGB difference was 2.884 out of 255 against the references and 1.653 against the preview.
- Matched 99 decoded audio windows to the source audio at 48 kHz, covering all 91 scenes, the four cues for the retimed 3D motions and four funding narration windows. The maximum offset was zero samples. The minimum correlation was 0.99971.
- The local manifest validation, 19 Python tests, Ruff, TypeScript check and render smoke test all passed.

MP4 SHA-256 `e998e56977445a8e87978e4e7f307b4fb7fe39fc6e0cfc9d427dc40e9881d878`.

The German source episode was tracked in [issue #14](https://github.com/KreutzM/owli-ai-videocast/issues/14). The English adaptation is in [PR #22](https://github.com/KreutzM/owli-ai-videocast/pull/22).
