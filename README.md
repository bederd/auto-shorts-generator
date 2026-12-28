# AutoShorts Generator

Modular Python pipeline for automated trend ingestion, multi-agent script routing, TTS assembly, and short-form video rendering.

*Status: Work in progress. Modules are structured for modular experimentation across news and sports pipelines.*

## Architecture

Instead of one monolithic script, the workflow is split into focused Python packages:

- `ingestion/`: Trend fetchers, CSV parsers, and web scrapers.
- `agents/`: Specialized agents (`trend_classifier_agent.py`, `trend_event_agent.py`) for filtering noise and selecting topics.
- `intelligence/` and `llm_provider.py`: LLM provider abstraction and prompt logic.
- `routing/`: Pipeline routing between general news and sports tracks.
- `production/` and `video_functions/`: TTS voiceover, captioning, and FFmpeg-based video assembly.
- `sports/`: Dedicated pipeline for upcoming match previews and sports recaps.
- `analytics/` and `distribution/`: Tracking helpers and export utilities.
- `tools/` and `tests/`: Smoke tests and diagnostic runners.

## Running Smoke Tests

Requires Python 3.10+ and API credentials configured in your environment variables (Gemini / OpenAI / TTS keys depending on the chosen provider).

```bash
git clone https://github.com/bederd/auto-shorts-generator.git
cd auto-shorts-generator

# Run the trends export smoke test
python tools/run_trends_export_smoke_test.py

# Or run the live pipeline entry point
python tools/run_live_pipeline.py
```
