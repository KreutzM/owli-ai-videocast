# Instructions for Codex — Owli-AI Videocast

## Goal and boundaries
- Build reusable, accessible, scientifically responsible podcast visualizations.
- Target Ubuntu 24.04, Ryzen 5 5600G, 32 GB RAM, no CUDA GPU.
- Keep a modular monorepo. Avoid introducing containers, databases, paid services or cloud dependencies by default.
- Prefer small, independently testable changes; preserve existing episode manifests.
- Never publish to YouTube, call paid APIs, or overwrite source audio without explicit approval.

## Contracts
- Episode inputs use schemas/episode.schema.json and integer millisecond timestamps.
- Treat validated JSON episode data as the single interface between Python and Remotion.
- All scene intervals are half-open [startMs, endMs), within durationMs; captions use the same clock.
- Never hardcode episode-specific content in React.
- Derived files live in data/ and video/public/generated/ (both ignored by Git).
- Do not put tokens or personal data in prompts, logs, screenshots, or commits.

## Implementation
- Python 3.12+ with uv for metadata, validation, WhisperX integration and SRT.
- TypeScript/React/Remotion for all layouts, motion and MP4 rendering.
- Pin Remotion and related packages to the same exact release.
- CPU/INT8 for WhisperX by default. Align corrected transcripts rather than assuming ASR is perfect.
- From the repository root, install the locked environments with `uv sync --locked --group dev` and `npm --prefix video ci`.
- Match CI locally with `uv run --locked pytest`, `uv run --locked ruff check pipeline tests`, and `npm --prefix video run typecheck`.
- When changing dependencies, update the corresponding lockfile and include it in the same PR.
- Render a short low-cost test before any full-length render.

## Production branding
- Start new videos from `templates/episode.json`. Use Owli-AI as the umbrella brand; select approved project- and language-specific branding explicitly. Do not automatically apply IncluLearn.ai funding to unrelated research. Preserve existing manifests and approved exports until a human approves any replacement.
- Distinguish funding of the research project from funding of the media production. Never infer funding or logo rights.
- Prepare publishing metadata separately (see `docs/PUBLISHING.md`). Require a final human review of AI disclosure, scientific accuracy, rights, accessibility and funding before any upload/publication.

## Visuals and science
- Image generation may use Codex's integrated image tool when available; do not silently switch to an API or invent tool availability.
- Store prompts, provenance and review decisions in versioned editorial files; save approved generated images under assets/approved/ with Git LFS.
- Use Remotion vector graphics for exact scientific diagrams, formulas and measurements. AI visuals are illustrative, never evidence.
- Use high contrast, legible captions, and gentle transitions; avoid rapid flashing.

## Human approval gates
1. Review corrected text and timing.
2. Approve factual storyboards and generated images.
3. Review preview render, captions and accessibility.
4. Approve final export and any publication.
