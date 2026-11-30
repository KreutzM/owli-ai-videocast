import subprocess

import pytest
from owli_pipeline.render_provenance import (
    StaleRenderError,
    render_artifact,
    render_inputs,
    verify_render,
)


def test_rejects_stale_render_after_dirty_source_changes(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = tmp_path / "model.tsx"
    source.write_text("frame A", encoding="utf-8")
    subprocess.run(["git", "add", source.name], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.name=Review", "-c", "user.email=review@example.test",
                    "commit", "-qm", "test"], cwd=tmp_path, check=True)

    def inputs():
        return render_inputs(tmp_path, [source], {"fps": 30})

    target, job = tmp_path / "preview.mp4", {"frames": [0, 149]}
    original = inputs()
    render_artifact(target, original, job, lambda f: f.write_bytes(b"old media"), inputs)
    render_artifact(target, original, job, lambda _: pytest.fail("Identical render should be reused"), inputs)
    source.write_text("frame B", encoding="utf-8")
    changed = inputs()
    assert changed["gitCommit"] == original["gitCommit"]
    assert changed["files"] != original["files"]
    with pytest.raises(StaleRenderError, match="Stale or unverifiable"):
        render_artifact(target, changed, job, lambda _: pytest.fail("Existing media must be protected"), inputs)
    assert target.read_bytes() == b"old media"
    with pytest.raises(StaleRenderError):
        verify_render(target, original, {"frames": [0, 150]})
    target.write_bytes(b"corrupted")
    with pytest.raises(StaleRenderError):
        verify_render(target, original, job)


def test_refuses_untracked_and_mid_render_changed_outputs(tmp_path):
    target = tmp_path / "approved.mp4"
    target.write_bytes(b"approved")
    with pytest.raises(StaleRenderError):
        render_artifact(target, {}, {}, lambda _: pytest.fail("Existing media must be protected"))
    candidate = tmp_path / "candidate.mp4"
    with pytest.raises(StaleRenderError, match="changed while"):
        render_artifact(candidate, {"scene": "before"}, {}, lambda f: f.write_bytes(b"candidate"),
                        lambda: {"scene": "after"})
    assert not candidate.exists()
