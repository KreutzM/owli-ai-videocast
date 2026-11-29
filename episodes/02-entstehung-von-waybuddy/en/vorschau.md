# Creation of Way-Buddy · English v3 moving preview

The English transcript, timing, storyboard and motifs were approved in chat. The moving preview was approved in chat for the [full export](export.md).

The local MP4 is `data/renders/waybuddy-en-v3/vorschau/WayBuddy-EN-v3-Preview.mp4`. It runs for 02:54.100. The separate review SRT is `data/captions/waybuddy-en-v3-preview-review.srt` (45 cues). The full-film SRT is `data/captions/waybuddy-en-v3-youtube.srt` (270 cues).

| Preview start | Full-film interval | Material |
| --- | --- | --- |
| 00:00.000 | 00:00.000–00:27.333 | Light branding, the sidewalk illustration and the question about training data. |
| 00:27.333 | 04:04.967–04:23.300 | Grounding DINO provides the box prompt. SAM traces the mask. |
| 00:45.667 | 04:42.933–05:02.000 | Human review and the 215/78 split of the 293 BGH images. |
| 01:04.733 | 09:49.167–10:20.667 | Mask overlap, evaluation of navigation and the binary segmentation results in Table 4. |
| 01:36.233 | 12:35.100–13:05.200 | The DeepLabV3+ inference time appears first. BiSeNetV2 joins it at 01:57.567 in the preview. |
| 02:06.333 | 16:35.467–17:23.233 | The podcast closes, the illustration holds during the pause, and the English Charon narration accompanies the funding card. |

## Verification

- `ffprobe` reports 5,223 frames in one H.264 video stream at 960 × 540 and 30 fps, and one English mono AAC stream at 48 kHz. The subtitle track count is zero. The manifest sets `burnCaptions` and `reserveSubtitleSpace` to `false`.
- Compared 135 decoded frames against their expected Remotion frames, covering 12 scene starts and both branding transitions. Inspected legibility in the encoded frames and checked the appearance of the second smartphone measurement on its intended frame. Verified the closing image holds during the pause.
- Matched 26 decoded audio windows to the original MP3 and the approved Charon WAV at 48 kHz. The maximum offset was zero samples and the minimum correlation 0.99973. The two-second pause in the preview runs from 02:14.100 to 02:16.100.
- Manifest validation, preparation, 19 Python tests, Ruff and TypeScript checking passed. The contact sheets, `ffprobe.json` and `Pruefung.txt` are alongside the MP4.
- Preview SHA-256 `15d916e9943e8fc410a7ff0507ae3b8876e8515c494c2377aba98451279eac42`.
