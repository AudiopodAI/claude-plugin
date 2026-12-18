---
name: audiopod-audiobook
description: Use when the user wants AudioPod to narrate a book or other long manuscript into an audiobook - from a PDF, EPUB, DOCX or text file or pasted chapters - and get chapter audio or a retail-ready export package. Trigger phrases include "narrate my book", "make an audiobook", "audiobook from this manuscript", "ACX export", "narrate these chapters".
---

# Narrate an audiobook with AudioPod

AudioPod splits a manuscript into chapters, narrates it with a catalog voice or
the user's own custom voice, and packages it for audiobook retailers.

## Before you start

This workflow uses AudioPod's REST API, not the `audiopod` MCP tools. It needs:

- a shell that can run `curl`, and
- an AudioPod API key in the `AUDIOPOD_API_KEY` environment variable. Keys are
  created at https://audiopod.ai/dashboard/account/api-keys.

Send the key as the `X-API-Key` header. Never print the key, write it to a
file, or ask the user to paste it into the conversation. If the variable is not
set, ask the user to set it in their shell. If you have no shell, tell the user
to make the audiobook at https://audiopod.ai/dashboard/tools/audiobook-studio.

Base URL: `https://api.audiopod.ai/api/v1`. All bodies are JSON unless noted.

## Rights first

Only narrate a manuscript the user wrote or holds the audio rights to. Ask the
user to confirm that before you record the attestation in step 2. Never assume
or infer it; if they cannot confirm, stop.

## 1. Pick a voice and create the project

List voices with `GET /audiobook/voices/available` (optional query `language`,
for example `en-US`). It returns `available_voices`, `recommended_voices` and
`user_custom_voices`; each voice has an integer `id`. Use the voice the user
names, or offer two or three from `recommended_voices`.

`POST /audiobook/projects`

| Field | Required | Notes |
|---|---|---|
| `title` | yes | Book title, up to 200 characters |
| `author` | no | Author name |
| `language` | no | ISO 639-1 code of the spoken language, such as `en` or `it` |
| `selected_voice_id` | no | Narrator voice `id` from the list above |
| `narration_speed` | no | 0.5 to 2.0. Default 1.0 |

Note the project `id` in the response.

## 2. Record the rights attestation

After the user has confirmed they hold the audio rights:
`POST /audiobook/projects/{project_id}/rights-attestation` (no body). It is
required before narration and before export.

## 3. Add the manuscript

Pasted or plain text:
`POST /audiobook/projects/{project_id}/manuscript/paste` with `text` (the
manuscript or chapter text). It returns `total_chapters` and `total_words`
straight away.

A file (PDF, EPUB, DOCX, TXT):

1. `POST /audiobook/projects/{project_id}/manuscript/upload` as multipart with
   the file in the `file` field. Note `file_key` in the response.
2. `POST /audiobook/projects/{project_id}/manuscript/parse` with `file_key`
   and `filename` (the original file name, with its extension).
3. Poll `GET /audiobook/projects/{project_id}` until `parsing_completed_at` is
   set and `total_chapters` is above 0.

Tell the user how many chapters and words were found before you narrate.

## 4. Narrate

Narration uses credits. Confirm with the user before you start it, and link
https://audiopod.ai/pricing if they ask what it costs.

`POST /audiobook/projects/{project_id}/narration/batch` with body `{}`
narrates the whole book. To narrate part of it, send `chapter_ids` (a list
of chapter IDs); never send an empty list. `voice_id` overrides the narrator
for this run.

Poll `GET /audiobook/projects/{project_id}/narration/progress` every 20
seconds in the foreground (`sleep 20` between calls). It reports
`total_chapters`, `completed_chapters`, `failed_chapters` and one
`chapter_status` entry per chapter. A book can take a long time: after about
15 checks, give the user the project ID and stop; narration keeps going
without you. If a chapter shows `awaiting_approval`, tell the user some
passages need their review in the audiobook studio.

## 5. Get the audio

- One chapter:
  `GET /audiobook/projects/{project_id}/chapters/{chapter_id}/download`
  (optional `audio_format=wav`) returns a download link.
- The whole book as a retail package:
  1. `POST /audiobook/projects/{project_id}/export` with body `{}`. Note
     `job_id`.
  2. Poll `GET /audiobook/projects/{project_id}/export/{job_id}/status` until
     `status` is completed or failed.
  3. `GET /audiobook/projects/{project_id}/export/{job_id}/download` returns
     `download_url` (a ZIP, valid for 7 days).

Give every link exactly as returned.

## Errors

- **401**: the key is missing or wrong. Ask the user to check
  `AUDIOPOD_API_KEY`.
- **402, insufficient credits**: tell the user and link
  https://audiopod.ai/pricing. Do not retry.
- **409 `batch_already_running`**: narration is already running; follow that
  run's progress instead of starting another.
- **409 `export_outdated`**: the book changed after the export. Start a new
  export.
- A missing rights attestation blocks narration and export: confirm rights
  with the user, then do step 2.
- Never quote prices or credit amounts. Link https://audiopod.ai/pricing.
- Never invent chapters, progress, or download links.
