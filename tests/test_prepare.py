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
