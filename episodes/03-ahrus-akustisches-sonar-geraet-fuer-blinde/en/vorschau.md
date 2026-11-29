# AHRUS 3D · English preview

The corrected English transcript and its timing were approved in chat. Visual approval of the storyboard and motifs followed. The moving preview was approved in chat for the [full export](export.md).

The local MP4 is `data/renders/ahrus-en-3d/vorschau/AHRUS-EN-3D-Preview.mp4`. It runs for 02:13.800 and uses the English original podcast in the selected passages. The review SRT is `data/captions/ahrus-en-3d-preview-review.srt` (37 cues). The full-film SRT is `data/captions/ahrus-en-3d-youtube.srt` (549 cues).

| Preview start | Full-film interval | Material |
| --- | --- | --- |
| 00:00.000 | 00:00.000–00:10.000 | Light introduction and the first animated corridor model. |
| 00:10.000 | 04:23.333–04:32.000 | The wall tilts and redirects the reflection. |
| 00:18.667 | 07:35.000–07:54.000 | Prototype detail, 19 emitters, 40 kHz carrier and the reported maximum ultrasonic pressure level. |
| 00:37.667 | 12:24.500–12:32.000 | Signal shapes and the beam sweeping from the wall towards the bush. |
| 00:45.167 | 20:05.600–20:18.500 | The second triangulation position extends away from the first. |
| 00:58.067 | 22:40.000–22:50.000 | The reflected beam turns away again at an unfavourable angle. |
| 01:08.067 | 26:23.333–26:40.667 | Initial evaluation, five tasks and the participant group. |
| 01:25.400 | 32:19.100–33:07.500 | Closing podcast lines, two seconds of silence, and the approved English Charon recording over the funding card. |

## Verification

- `ffprobe` reported one 960 × 540 H.264 video stream at 30 fps (4,014 frames) and one English mono AAC stream at 48 kHz. The MP4 has zero subtitle tracks. The manifest sets `burnCaptions` to `false`.
- Compared 185 decoded frames with their expected Remotion frames and inspected the contact sheets from the encoded video. Checked the introduction cut, figure labels and data, the visible change in each of the four retimed motions, and the cut to the funding card. The contact sheets and `ffprobe.json` are alongside the preview.
- Matched 24 original-podcast and four funding-narration windows against the source audio at 48 kHz. All offsets were zero samples at that resolution. The decoded movie has the planned two-second pause from 01:33.800 to 01:35.800.
- Manifest validation, preparation, all 19 Python tests, Ruff and TypeScript type checking passed.
- Preview SHA-256 `79ee59080bf14c6c7d57dbd1207779823af2b38accbc84018c43586a68ccf8a8`.
