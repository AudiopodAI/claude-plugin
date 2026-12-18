---
name: audiopod-podcast
description: Use when the user wants AudioPod to make a podcast episode - a two-host conversation, an interview-style show, or an audio briefing - from a topic or from source material such as an article, a report, pasted text, or a YouTube video, optionally with a public RSS feed. Trigger phrases include "make a podcast", "turn this article into a podcast", "two hosts discussing", "podcast episode about", "podcast RSS feed".
---

# Create a podcast episode with AudioPod

AudioPod writes an outline and a dialogue script for up to four speakers, voices
every line, and masters the episode. The episode can come from a topic alone or
be grounded in sources the user gives.

## Before you start

This workflow uses AudioPod's REST API, not the `audiopod` MCP tools. It needs:

- a shell that can run `curl`, and
- an AudioPod API key in the `AUDIOPOD_API_KEY` environment variable. Keys are
  created at https://audiopod.ai/dashboard/account/api-keys.

Send the key as the `X-API-Key` header. Never print the key, write it to a
file, or ask the user to paste it into the conversation. If the variable is not
set, ask the user to set it in their shell. If you have no shell, tell the user
to make the episode at https://audiopod.ai/dashboard/tools/podcast-studio.

Base URL: `https://api.audiopod.ai/api/v1`. All bodies are JSON unless noted.

## 1. Create the project

`POST /podcast/projects`

| Field | Required | Notes |
|---|---|---|
| `title` | yes | Episode title, up to 200 characters |
| `topic` | yes | What the episode is about, up to 500 characters |
| `speakers` | yes | 1 to 4 speakers, see below |
| `briefing` | no | Extra context or angle, up to 2,000 characters |
| `key_points` | no | List of points the episode must cover |
| `language` | no | Language code such as `en`, `es`, `ja`. Default `en` |
| `target_duration_minutes` | no | 5 to 60 |
| `quality_preset` | no | `quick`, `standard` or `premium` |

Each speaker needs `name` (up to 50 characters) and `role` (`Host`, `Expert`,
`Guest` or `Narrator`). Optional: `voice_ref_id` (an integer AudioPod voice ID,
for example from `GET /audiobook/voices/available`), `language`, `backstory`,
`personality`. Leave `voice_ref_id` out and AudioPod picks a voice.

```bash
curl -s -X POST https://api.audiopod.ai/api/v1/podcast/projects \
  -H "X-API-Key: $AUDIOPOD_API_KEY" -H "Content-Type: application/json" \
  -d '{"title": "...", "topic": "...", "speakers": [{"name": "Maya", "role": "Host"}, {"name": "Sam", "role": "Expert"}]}'
```

Note the project `id` and each speaker's `id` in the response.

## 2. Add sources (optional)

Skip this for a topic-only episode. To ground the episode in material the user
gave, add each source as a multipart form:

`POST /podcast/projects/{project_id}/sources`

| Form field | Use |
|---|---|
| `source_type` | `text`, `url`, `youtube` or `file` |
| `text` | The pasted text, for `text` |
| `url` | The page or video link, exactly as the user gave it, for `url` or `youtube` |
| `file` | A local document (PDF, DOCX, TXT, MD, EPUB), for `file` |

URL, YouTube and file sources are processed in the background. Poll
`GET /podcast/projects/{project_id}` until `status` is `sources_ready` before
the next step. Only use links the user gave you; never construct one.

## 3. Outline and script

1. `POST /podcast/projects/{project_id}/outline/generate`. Optional body:
   `num_segments` (2 to 20, default 5), `focus_areas` (list),
   `target_duration_minutes`. Returns the outline.
2. Show the user the outline. Apply their changes with
   `PUT /podcast/projects/{project_id}/outline` (body: `segments`).
3. `POST /podcast/projects/{project_id}/transcript/generate` with body `{}`.
   Returns the dialogue script.

To change a voice before rendering:
`PUT /podcast/projects/{project_id}/speakers/{speaker_id}` with any of `name`,
`role`, `voice_ref_id`, `backstory`, `personality`, `language`.

## 4. Render the episode

Rendering uses credits. Confirm with the user before you start it, and link
https://audiopod.ai/pricing if they ask what it costs.

1. `POST /podcast/projects/{project_id}/audio/generate` with body `{}`.
2. Poll `GET /podcast/projects/{project_id}/progress` every 20 seconds in the
   foreground (`sleep 20` between calls). It reports `status`,
   `progress_percentage`, `dialogues_completed` and `dialogues_total`. Keep
   going until `status` is `completed` or `failed`. If it is still running
   after about 15 checks, give the user the project ID and stop; the render
   keeps going without you.
3. When `completed`, read `GET /podcast/projects/{project_id}` and give the
   user `combined_audio_mp3_url` (MP3 with chapter markers) and
   `combined_audio_url` (WAV), quoted exactly.
4. When `failed`, report `error_message` and suggest a fix.

## 5. RSS feed (optional)

`POST /podcast/feed` returns `feed_url`, a public RSS feed of the user's
completed episodes that they can submit to podcast directories.

## Errors

- **401**: the key is missing or wrong. Ask the user to check
  `AUDIOPOD_API_KEY`.
- **402, insufficient credits**: tell the user and link
  https://audiopod.ai/pricing. Do not retry.
- **409**: another step is still running for this project. Wait the number of
  seconds in the `Retry-After` header, then try once more.
- Never quote prices or credit amounts. Link https://audiopod.ai/pricing.
- Never invent a script line, an episode, or an output URL.
