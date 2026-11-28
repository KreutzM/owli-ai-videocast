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
- The separate `IncluLearn-ai-EN-Preview.srt` in the same directory contains 27 timed cues including the English funding narration. The MP4 has `burnCaptions: false` and no subtitle stream.
- 65 decoded frames were compared with the Remotion images, including excerpt boundaries, key scene changes and the 3D motion. The maximum mean RGB difference was 2.767. The decoded contact sheet is `Bildkontrolle.jpg`.
- A comparison of 21 audio windows with the original MP3 and adjusted Charon WAV measured a maximum offset of 0.125 ms and a minimum correlation of 0.98527. Decoded silence was checked around 01:04.233–01:06.233 in the preview. The measured integrated loudness of both sources is −24.9 LUFS after the gain adjustment to the narration.
- The EN manifest validates. All 19 Python tests, Ruff and TypeScript checks passed locally.

The moving preview awaits approval for the full 1080p export.
