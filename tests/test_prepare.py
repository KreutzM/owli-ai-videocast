import hashlib
import json

from owli_pipeline.cli import prepare
from owli_pipeline.validation import ROOT


def test_prepare_demo_without_external_media():
    manifest = prepare(ROOT / "episodes/example/de/episode.json")
    assert manifest.name == "example-de.json"
    assert manifest.is_file()
    assert (ROOT / "data/captions/example-de.srt").is_file()


def test_variant_uses_shared_alignment_and_separate_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr("owli_pipeline.cli.ROOT", tmp_path)
    episode = json.loads((ROOT / "episodes/example/de/episode.json").read_text())
    episode.pop("captions", None)
    segment = {"text": "Hallo", "words": [{"word": "Hallo", "start": 0, "end": 1}]}
    alignment = tmp_path / "data/alignment/example-de/example.json"
    alignment.parent.mkdir(parents=True)
    alignment.write_text(json.dumps({"segments": [segment]}))
    episode["alignmentSha256"] = hashlib.sha256(alignment.read_bytes()).hexdigest()

    path = tmp_path / "episode.json"
    path.write_text(json.dumps(episode))
    original = prepare(path)
    original_bytes = original.read_bytes()

    episode.update(variant="zweite-fassung", title="Zweite Fassung")
    path.write_text(json.dumps(episode))
    variant = prepare(path)
    assert variant.name == "example-de.zweite-fassung.json"
    assert json.loads(variant.read_bytes())["title"] == "Zweite Fassung"
    assert original.read_bytes() == original_bytes
    for slug in ("example-de", "example-de.zweite-fassung"):
        assert (tmp_path / "video/public/generated" / slug).is_dir()
        assert "Hallo" in (tmp_path / "data/captions" / f"{slug}.srt").read_text()


def test_branding_keeps_episode_clock_and_offsets_external_captions(tmp_path, monkeypatch):
    monkeypatch.setattr("owli_pipeline.cli.ROOT", tmp_path)
    episode = json.loads((ROOT / "episodes/example/de/episode.json").read_text())
    card = tmp_path / "card.svg"
    card.write_text("<svg/>")
    monkeypatch.setattr("owli_pipeline.cli.resolve_asset", lambda relative: card)
    episode.update(
        audio=None,
        branding={"intro": "intro.svg", "introMs": 5000, "outro": "outro.svg", "outroMs": 38000},
        captions=[{"startMs": 200, "endMs": 1000, "text": "Hallo"}],
    )
    path = tmp_path / "episode.json"
    path.write_text(json.dumps(episode))
    prepared = json.loads(prepare(path).read_text())
    assert prepared["captions"] == episode["captions"]
    assert prepared["scenes"] == episode["scenes"]
    assert (tmp_path / "video/public" / prepared["branding"]["intro"]).is_file()
    assert "00:00:05,200 --> 00:00:06,000" in (tmp_path / "data/captions/example-de.srt").read_text()
