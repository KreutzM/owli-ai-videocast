"""Entry point for the separately installed WhisperX environment."""

import contextlib
import json
import sys


def main():
    with contextlib.redirect_stdout(sys.stderr):
        import whisperx

        audio, language = sys.argv[1:]
        model, metadata = whisperx.load_align_model(language_code=language, device="cpu")
        result = whisperx.align(
            json.load(sys.stdin),
            model,
            metadata,
            audio,
            "cpu",
            return_char_alignments=False,
            print_progress=False,
        )
    json.dump(result["segments"], sys.stdout)


if __name__ == "__main__":
    main()
