# AudioPod

This extension connects you to AudioPod's audio tools through the `audiopod`
MCP server at `https://mcp.audiopod.ai`: transcription, stem separation, noise
removal, speaker separation, format conversion, audio to MIDI, music, text to
speech, and custom voices.

- The first time a tool is used, the user signs in to their AudioPod account
  with `/mcp auth audiopod`. No API key is needed for the MCP tools.
- Follow the matching `audiopod-*` skill for each task. Most tools start a job
  and return a job id; follow it with `check_job_status` until it finishes
  (see `audiopod-jobs`).
- Podcasts, audiobooks, article narration, and voice design use AudioPod's
  REST API and need an API key in the `AUDIOPOD_API_KEY` environment variable
  (see those skills).
- Never quote prices or credit amounts. Link https://audiopod.ai/pricing.
- Never invent transcripts, job results, or output links.
