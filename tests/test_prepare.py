from owli_pipeline.cli import prepare
from owli_pipeline.validation import ROOT


def test_prepare_demo_without_external_media():
    manifest = prepare(ROOT / "episodes/example/de/episode.json")
    assert manifest.name == "example-de.json"
    assert manifest.is_file()
    assert (ROOT / "data/captions/example-de.srt").is_file()
