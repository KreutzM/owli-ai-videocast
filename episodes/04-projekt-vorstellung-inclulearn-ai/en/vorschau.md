# IncluLearn.ai · English moving preview

The English transcript, timings, storyboard and visual motifs received approval in chat. The preview contains six excerpts from the final timeline. Cuts between excerpts serve the review. The two-second pause between the last podcast shot and the Charon narration is part of the episode.

| Preview start | Film interval | Review focus |
| --- | --- | --- |
| 00:00.000 | 00:00.000–00:10.000 | Light title card, handover to English original audio |
| 00:10.000 | 01:22.000–01:34.000 | Circuit and pixel-scan analogy |
| 00:22.000 | 07:00.000–07:21.000 | Tactile textures, Three.js camera, finger following the raised line and draft error |
| 00:43.000 | 08:00.000–08:08.000 | Reviewed description appears at “correct” |
| 00:51.000 | 08:24.000–08:32.000 | Chart4Blind and the line-chart clarification |
| 00:59.000 | 12:52.000–13:37.233 | Podcast ending, 60 frames of silence and English funding acknowledgement |

## Local files and checks

- `data/renders/inclulearn-bildgeschichte-en/vorschau/IncluLearn-ai-EN-Preview.mp4` has 3,127 frames at 960 × 540 and 30 fps, one H.264 video stream and one 48 kHz mono AAC audio stream. Runtime 1:44.233. SHA-256 `1c9c2c54320a60ece53926215d083c16db83537c61bf69ea4797611bc1ab420f`.
- The review SRT at `data/captions/inclulearn-bildgeschichte-en-preview-review.srt` contains 27 timed cues including the English funding narration. The MP4 has `burnCaptions: false` and no subtitle stream.
- 65 decoded frames were compared with the Remotion images, including excerpt boundaries, key scene changes and the 3D motion. The maximum mean RGB difference was 2.767. The decoded contact sheet is `Bildkontrolle.jpg`.
- A comparison of 21 audio windows with the original MP3 and adjusted Charon WAV measured a maximum offset of 0.125 ms and a minimum correlation of 0.98527. Decoded silence was checked around 01:04.233–01:06.233 in the preview. The measured integrated loudness of both sources is −24.9 LUFS after the gain adjustment to the narration.
- The EN manifest validates. All 19 Python tests, Ruff and TypeScript checks passed locally.

## Full export

The moving preview was approved in chat for the complete 1080p export.

- The final MP4 is `data/renders/inclulearn-bildgeschichte-en/folge/IncluLearn-ai-EN.mp4`. Runtime 13:37.233, 24,517 frames at 1920 × 1080 and 30 fps. ffprobe confirms one H.264 video stream, one English AAC audio stream at 48 kHz in mono and no subtitle stream. `burnCaptions` is false.
- The YouTube SRT at `data/captions/inclulearn-bildgeschichte-en-youtube.srt` contains 216 cues for the podcast and funding narration. The cue windows leave the intro, the two-second pause and the final reading time clear. The review and YouTube SRTs have distinct filenames and are stored outside the MP4 directories to avoid automatic loading by local players.
- 363 decoded frames cover all 45 scene starts, the title card and the transition to the funding card. The largest mean RGB difference against the Remotion references was 2.875 channel values on a 0–255 scale. The 36 comparisons with the approved preview reached a maximum of 1.569.
- The original MP3 was compared with the final AAC audio in all 45 podcast scenes. Four more windows covered the Charon narration. Maximum absolute timing offset 0.125 ms, minimum correlation 0.98383. The inserted pause was checked in the decoded AAC. Charon starts at 12:59.233.
- `ffprobe.json`, `Bildkontrolle.jpg` and `Endkontrolle.txt` are in the export directory. MP4 SHA-256 `e9cb2f282b3e331669756c4a0fdfbd948c8fda4d6b7dd7d060abfeb48413c2b7`.
- Manifest validation, 19 Python tests, Ruff, TypeScript and the Remotion smoke test for audio and caption timing passed locally. GitHub Actions declined to start its jobs because of an account billing or spending limit. [Preview-stage CI run](https://github.com/KreutzM/owli-ai-videocast/actions/runs/46179185422)

To stage the episode locally, regenerate the tactile GLB with the [generator documented in the image record](bildprotokoll.md), then run `uv run --locked owli prepare episodes/04-projekt-vorstellung-inclulearn-ai/en/episode.json`. The `OwliPodcast` Remotion composition reads `data/manifests/04-projekt-vorstellung-inclulearn-ai-en.bildgeschichte.json`.
