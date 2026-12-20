# Offline bundle

To run SKYLAR with no network:

1. Install Python dependencies with `uv sync --frozen`.
2. Pull the Ollama model: `ollama pull llama3.2:1b`.
3. Download Piper voice files into `voices/`.
4. Set `SKYLAR_PROVIDER=fake` for a fully offline start, or `ollama` for local model use.
5. Run `uv run python scripts/doctor.py` to confirm readiness.
"""