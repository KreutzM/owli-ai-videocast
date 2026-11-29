# Creation of Way-Buddy · English v3 full export

The English transcript and timing, the [storyboard](storyboard.md), and the [moving preview](vorschau.md) were approved in chat. The full export is ready for final review.

| Deliverable | Local path |
| --- | --- |
| Full MP4 | `data/renders/waybuddy-en-v3/folge/WayBuddy-EN-v3.mp4` |
| English SRT for YouTube | `data/captions/waybuddy-en-v3-youtube.srt` |
| Stream details and checks | `data/renders/waybuddy-en-v3/folge/ffprobe.json` and `Endkontrolle.txt` |
| Decoded frames for visual review | `data/renders/waybuddy-en-v3/folge/Szenenkontrolle-1.jpg` through `Szenenkontrolle-5.jpg`, plus `Wichtige-Schnitte-und-Branding.jpg` |

The film runs for 17:23.233 on the 30 fps timeline. The MP4 has 31,297 frames at 1920 × 1080 in one H.264 stream and one English AAC stream at 48 kHz in mono. The manifest sets `burnCaptions` and `reserveSubtitleSpace` to `false`. The MP4 has zero subtitle tracks. The separate SRT contains 270 cues for the podcast and funding narration. Eleven sub-700 ms cues were joined to their preceding phrases, with the approved words preserved.

The verified English source podcast (Git blob `68554a22d0893154183ff9c7846450c6cc56fc71`) starts at 00:05.000 and plays in full. The final illustration holds during the two-second pause from 16:43.233. The approved Google Charon narration starts at 16:45.233 with the English IncluLearn.ai, THM and EU funding card.

## Verification

- `ffprobe` confirms the dimensions, frame rate, codecs, stream durations and zero closed captions.
- Compared 346 decoded frames across the cuts of all 66 scenes and both branding transitions with their Full HD Remotion references. The maximum mean RGB difference was 2.887 out of 255. The contact sheets show the study charts, the prepared scene masks, and the appearance of BiSeNetV2 beside DeepLabV3+ at 12:56.433.
- Compared 36 frames with the approved preview. The maximum mean RGB difference was 1.790 out of 255.
- Matched 74 decoded audio windows to the source audio at 48 kHz, covering each scene, four reviewed cut points and the funding narration. The maximum offset was zero samples and the minimum correlation was 0.99973.
- Manifest validation, preparation, 19 Python tests, Ruff and TypeScript checking passed.

MP4 SHA-256 `5faea4c1c76a686173ff59e80f3f56d3b89588e97dd33afaad3ade48f2e27409`.
