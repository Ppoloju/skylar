"""A resident Piper program, so the voice model loads once instead of per reply.

ADR-013 keeps the GPL engine in its own program; this is that program, started by
`PiperTextToSpeech` rather than by a person. Loading the model costs about two
seconds on this machine, which is most of the latency budget, so one process
stays alive and answers requests one at a time.

Protocol, one request per line on stdin:

    {"text": "hello", "length_scale": 1.0}

Answer on stdout: one JSON header line, then exactly `bytes` bytes of a WAV file.

    {"bytes": 46124, "error": null}
"""

from __future__ import annotations

import io
import json
import sys
import wave
from typing import Any


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python -m voice.piper_worker <model.onnx>", file=sys.stderr)
        return 2

    from piper import PiperVoice, SynthesisConfig

    voice = PiperVoice.load(argv[1])
    input_stream = sys.stdin
    output = sys.stdout.buffer

    for line in input_stream:
        if not line.strip():
            continue
        data = b""
        error: str | None = None
        try:
            request: dict[str, Any] = json.loads(line)
            config = SynthesisConfig(length_scale=float(request.get("length_scale", 1.0)))
            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as wav:
                voice.synthesize_wav(str(request["text"]), wav, syn_config=config)
            data = buffer.getvalue()
        except Exception as problem:  # report it to the caller, keep serving
            error = f"{type(problem).__name__}: {problem}"
        output.write(json.dumps({"bytes": len(data), "error": error}).encode() + b"\n")
        output.write(data)
        output.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
