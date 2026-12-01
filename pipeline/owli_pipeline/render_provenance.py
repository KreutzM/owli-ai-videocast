"""Bind local renders to exact inputs and protect existing media."""

from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable, Iterable
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any


def sha256(path: Path) -> str:
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


class StaleRenderError(ValueError):
    """The existing file cannot be reused for these render inputs."""


def render_inputs(root: Path, paths: Iterable[Path], settings: dict) -> dict:
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    files = {path.relative_to(root).as_posix(): sha256(path) for path in sorted(set(paths))}
    return {"gitCommit": commit, "files": files, "settings": settings}


def provenance_path(target: Path) -> Path:
    return target.with_name(target.name + ".provenance.json")


def verify_render(target: Path, inputs: dict, job: dict) -> dict:
    provenance = provenance_path(target)
    message = f"Stale or unverifiable render {target}. Choose a new review directory."
    try:
        record = json.loads(provenance.read_text(encoding="utf-8"))
        digest = sha256(target)
    except (OSError, ValueError) as error:
        raise StaleRenderError(message) from error
    if record != {"inputs": inputs, "job": job, "outputSha256": digest}:
        raise StaleRenderError(message)
    return record


def render_artifact(target: Path, inputs: dict, job: dict, produce: Callable[[Path], Any],
                    confirm_inputs: Callable[[], dict] | None = None) -> dict:
    """Reuse a verified file or atomically publish a new file without replacement."""
    provenance = provenance_path(target)
    if os.path.lexists(target) or os.path.lexists(provenance):
        return verify_render(target, inputs, job)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".render-", dir=target.parent) as temp:
        output = Path(temp) / target.name
        produce(output)
        if confirm_inputs is not None and confirm_inputs() != inputs:
            raise StaleRenderError(f"Render inputs changed while writing {target}. Choose a new review directory.")
        record = {"inputs": inputs, "job": job, "outputSha256": sha256(output)}
        local_provenance = Path(temp) / provenance.name
        local_provenance.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # A concurrent run or orphaned record fails closed. Neither path is overwritten.
        os.link(output, target)
        os.link(local_provenance, provenance)
    return record
