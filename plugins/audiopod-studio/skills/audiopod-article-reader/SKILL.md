---
name: audiopod-article-reader
description: Use when the user wants AudioPod to turn a web article, blog post, newsletter, or long piece of text into narrated audio with an embeddable player. Trigger phrases include "read this article to me", "turn this blog post into audio", "audio version of this page", "listen to this article", "add a listen button to my post".
---

# Turn an article into audio with AudioPod

AudioPod's article reader fetches a web page (or takes text), narrates it, and
returns an audio file plus an embeddable player. For short text without a page
to fetch, `text_to_speech` (see `audiopod-voiceover`) is simpler.

## Before you start

This workflow uses AudioPod's REST API, not the `audiopod` MCP tools. It needs:

- a shell that can run `curl`, and
- an AudioPod API key in the `AUDIOPOD_API_KEY` environment variable. Keys are
  created at https://audiopod.ai/dashboard/account/api-keys.

Send the key as the `X-API-Key` header. Never print the key, write it to a
file, or ask the user to paste it into the conversation. If the variable is not
set, ask the user to set it in their shell. If you have no shell, tell the user
to use https://audiopod.ai/dashboard/tools/audio-reader.

Base URL: `https://api.audiopod.ai/api/v1`.

## 1. Start the job

`POST /reader/generate`

| Field | Required | Notes |
|---|---|---|
| `url` | one of `url` or `content` | The article link, exactly as the user gave it. Never construct or edit it |
| `content` | one of `url` or `content` | The text to read, when there is no page |
| `title` | no | Title for the player |
| `voice` | no | A voice slug. Leave it out for the default voice |
| `show_branding` | no | Default `true` |

```bash
curl -s -X POST https://api.audiopod.ai/api/v1/reader/generate \
  -H "X-API-Key: $AUDIOPOD_API_KEY" -H "Content-Type: application/json" \
  -d '{"url": "<the link the user gave>"}'
```

Note the job `id` in the response.

## 2. Poll until done

`GET /reader/{job_id}`, with the `id` from step 1, every 20 seconds in the foreground (`sleep 20` between
calls), until `status` is completed or failed. After about 15 checks, give the
user the job ID and stop; the job keeps going without you.

When completed, give the user, quoted exactly:

- `audio_url`: the narrated audio
- `embed_url` and `embed_html`: the player, to share or paste into a page

Also mention `audio_duration_seconds`. If `content_omitted` is `true`, tell the
user part of the page could not be read.

When failed, report `error` and suggest a fix: a page that needs a login or
blocks fetching will fail, so offer to send the text as `content` instead.

## Errors

- **401**: the key is missing or wrong. Ask the user to check
  `AUDIOPOD_API_KEY`.
- **402, insufficient credits**: tell the user and link
  https://audiopod.ai/pricing. Do not retry.
- Never quote prices or credit amounts. Link https://audiopod.ai/pricing.
- Never invent audio or player links.
