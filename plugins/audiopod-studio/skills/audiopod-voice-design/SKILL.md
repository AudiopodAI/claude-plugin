---
name: audiopod-voice-design
description: Use when the user wants AudioPod to invent a brand-new voice from a written description, with no recording to clone - a character voice, a brand voice, a narrator with a particular tone or accent - then audition options and save one. Trigger phrases include "design a voice", "create a voice from a description", "make a new character voice", "I need a voice that sounds like".
---

# Design a new voice with AudioPod

Voice design creates a voice that does not exist yet from a description such as
"a warm, gravelly late-night radio host with a slow cadence". AudioPod returns
up to three short previews; the user picks one and it is saved as a custom
voice for text to speech. To copy a real person's voice from a recording, use
`audiopod-voice` instead.

Never describe a real, identifiable person ("sounds exactly like" a named
actor, singer, or public figure). Describe qualities instead.

## Before you start

This workflow uses AudioPod's REST API, not the `audiopod` MCP tools. It needs:

- a shell that can run `curl`, and
- an AudioPod API key in the `AUDIOPOD_API_KEY` environment variable. Keys are
  created at https://audiopod.ai/dashboard/account/api-keys.

Send the key as the `X-API-Key` header. Never print the key, write it to a
file, or ask the user to paste it into the conversation. If the variable is not
set, ask the user to set it in their shell. If you have no shell, tell the user
to design the voice at https://audiopod.ai/dashboard/tools/voices.

Base URL: `https://api.audiopod.ai/api/v1`. Bodies are JSON.

## 1. Generate previews

Each preview uses credits. Voice design may need a paid plan; see
https://audiopod.ai/pricing.

`POST /voice/design`

| Field | Required | Notes |
|---|---|---|
| `design_prompt` | yes | The description, 30 to 250 characters: age, tone, pace, accent, character |
| `preview_text` | no | The line the previews speak, 20 to 300 characters |
| `num_samples` | no | 1 to 3. Default 3 |
| `language` | no | Language of the preview, such as `en` |

The response lists `previews`; each has `preview_id`, `audio_url` and
`expires_at`. Give the user every `audio_url`, quoted exactly, and ask which
one to keep. Previews expire, so publish soon.

## 2. Save the chosen voice

`POST /voice/design/publish`

| Field | Required | Notes |
|---|---|---|
| `preview_id` | yes | From the preview the user picked |
| `name` | yes | A name the user will recognize, 1 to 100 characters |
| `description` | no | Notes on the voice |

The response is the new voice. Report its `display_name` and `id`. The voice
can then be used with `text_to_speech` (see `audiopod-voiceover`) as `voice_id`.

## Errors

- **401**: the key is missing or wrong. Ask the user to check
  `AUDIOPOD_API_KEY`.
- **402**: not enough credits, or the plan does not include voice design. Tell
  the user and link https://audiopod.ai/pricing. Do not retry.
- **422**: a field is out of range, usually `design_prompt` shorter than 30
  characters. Lengthen it and try again.
- Never quote prices or credit amounts. Link https://audiopod.ai/pricing.
- Never invent preview or voice links.
