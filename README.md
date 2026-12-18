# AudioPod plugins for coding agents

One repository for AudioPod's agent plugins: Claude Code, Codex, ChatGPT,
Cursor, Gemini CLI, and Kiro all install from here. Every plugin connects to
[AudioPod](https://go2.gg/ap-gh-home)'s audio tools through AudioPod's hosted MCP
server. Ask your agent to transcribe a recording, split a song into stems,
clean up a noisy interview, or separate a podcast by speaker, and it runs the
job on your AudioPod account and hands back the results.

## Plugins

| Plugin | What it includes | MCP endpoint |
|---|---|---|
| `audiopod` | Transcription and audio processing: transcription, stem separation, noise removal, speaker separation, format conversion, and audio-to-MIDI conversion | `https://mcp.audiopod.ai/core` |
| `audiopod-studio` | Everything in `audiopod`, plus music, text to speech, and voice features, and skills for podcasts, audiobooks, article narration, and voice design | `https://mcp.audiopod.ai` |

Install ONE of them, not both: both register an MCP server named `audiopod`, so
installing both would duplicate the tools.

Signing in: where the agent supports it, you connect with your AudioPod account
in the browser the first time a tool runs (OAuth). No API key to copy. You can
disconnect at any time from your AudioPod account page. For CI or headless use,
send an API key in the `X-API-Key` header instead; see
[Using an API key](#using-an-api-key-ci-or-headless). Create keys at
<https://go2.gg/ap-gh-keys>.

## Install

### Claude Code

```
/plugin marketplace add AudiopodAI/claude-plugin
/plugin install audiopod@audiopod
```

or, for the full plugin with music, text to speech, and voice features:

```
/plugin install audiopod-studio@audiopod
```

The first time Claude uses an AudioPod tool it asks you to connect: choose
Connect (or run /mcp, select AudioPod, then Authenticate), sign in to your
AudioPod account in the browser, review what the connection can do, and select
Allow access.

### Codex

```
codex plugin marketplace add AudiopodAI/claude-plugin
codex plugin add audiopod-studio@audiopod
codex mcp login audiopod
```

Use `audiopod@audiopod` instead for the core tool set. To connect only the MCP
server, without the skills:

```
codex mcp add audiopod --url https://mcp.audiopod.ai
codex mcp login audiopod
```

### ChatGPT

Install AudioPod from the ChatGPT plugin directory once it is listed. Until
then, go to <https://go2.gg/ap-cp-chatgpt-plugins>, select the plus button,
then **Add custom MCP server**, enter `https://mcp.audiopod.ai`, and sign in
with your AudioPod account.

### Cursor

The repository is a Cursor plugin marketplace (`.cursor-plugin/marketplace.json`)
listing both plugins. A team admin can add it with **Import from a repository**
and the URL `https://github.com/AudiopodAI/claude-plugin`; members then install
AudioPod from **Customize**.

To install one plugin on your own machine, copy it into Cursor's local plugin
folder and run **Developer: Reload Window**:

```bash
git clone https://github.com/AudiopodAI/claude-plugin.git /tmp/audiopod-plugins
mkdir -p ~/.cursor/plugins/local
cp -R /tmp/audiopod-plugins/plugins/audiopod-studio ~/.cursor/plugins/local/audiopod-studio
```

Copy `plugins/audiopod` instead for the core tool set.

### Gemini CLI

```bash
gemini extensions install https://github.com/AudiopodAI/claude-plugin
```

This installs the full tool set (`https://mcp.audiopod.ai`) with the
`audiopod-studio` skills. In a session, run `/mcp auth audiopod` to sign in
with your AudioPod account.

### Kiro

Open the Powers panel, choose **Add Custom Power**, then **Import power from a
repository URL**, enter the plugin folder URL, and select **Install**:

```
https://github.com/AudiopodAI/claude-plugin/tree/main/plugins/audiopod-studio
```

Use `.../tree/main/plugins/audiopod` for the core tool set. Kiro reads the
plugin's `plugin.json`, `mcp.json`, and `skills/`.

### Using an API key (CI or headless)

Create a key at <https://go2.gg/ap-gh-keys>, export it as
`AUDIOPOD_API_KEY`, and register the server with the `X-API-Key` header. Use
`https://mcp.audiopod.ai/core` instead for the core tool set. A server you add
this way is separate from the plugin; add it instead of the plugin's server,
not as well.

- **Claude Code**:
  ```
  claude mcp add --transport http audiopod https://mcp.audiopod.ai --header "X-API-Key: $AUDIOPOD_API_KEY"
  ```
- **Codex**, in `~/.codex/config.toml` (reads the key from the environment):
  ```toml
  [mcp_servers.audiopod]
  url = "https://mcp.audiopod.ai"
  env_http_headers = { "X-API-Key" = "AUDIOPOD_API_KEY" }
  ```
- **Gemini CLI** (stores the key in `~/.gemini/settings.json`; this entry
  takes precedence over the extension's server):
  ```
  gemini mcp add --scope user --transport http --header "X-API-Key: $AUDIOPOD_API_KEY" audiopod https://mcp.audiopod.ai
  ```
- **Cursor, Kiro, and any other MCP client**: add a streamable HTTP server
  named `audiopod` at `https://mcp.audiopod.ai` with the header
  `X-API-Key: <your key>`, using your client's own way of reading secrets
  from the environment.

## Skills

The skills teach the agent when and how to use each tool, how to follow a job
to the end, and never to invent results or quote prices.

Four `audiopod-studio` skills drive AudioPod's REST API instead of the MCP
tools: `audiopod-podcast`, `audiopod-audiobook`, `audiopod-article-reader`,
and `audiopod-voice-design`. They need a shell with `curl` and an API key in
`AUDIOPOD_API_KEY`. Without a shell, the agent points you to the matching page
in the AudioPod dashboard.

## What each agent reads

| Path | Read by |
|---|---|
| `.claude-plugin/marketplace.json`, `plugins/*/.claude-plugin/plugin.json`, `plugins/*/.mcp.json` | Claude Code; Codex reads the marketplace too |
| `plugins/audiopod-studio/.codex-plugin/plugin.json` | Codex and the OpenAI package |
| `.cursor-plugin/marketplace.json`, `plugins/*/.cursor-plugin/plugin.json` | Cursor |
| `plugins/*/plugin.json`, `plugins/*/mcp.json` | Agent Plugins format: Kiro, and other clients that read it |
| `gemini-extension.json`, `GEMINI.md`, `skills` (a link to `plugins/audiopod-studio/skills`) | Gemini CLI |
| `plugins/*/skills/` | every agent |
| `plugins/*/commands/` | Claude Code and Cursor |

The manifests are kept separate because the formats disagree on where the
manifest lives and how an MCP server is written. `scripts/check_claude_manifests.py`
fails if their names, versions, or endpoints drift apart.

### How the OpenAI package is laid out

`plugins/audiopod-studio` serves both Claude and OpenAI, so one set of skills
can't drift:

| File | Used by |
|---|---|
| `.claude-plugin/plugin.json` | Claude |
| `.codex-plugin/plugin.json` | OpenAI (listing metadata; points at `./.mcp.json` and `./skills/`). Named `audiopod-studio` here to match the marketplace entry; the ZIP build names it `audiopod` for the OpenAI listing |
| `.mcp.json` | Both |
| `skills/` | Both (kept host-neutral; CI fails on host-specific wording) |
| `commands/`, `evals/`, `README.md` | Claude only, left out of the OpenAI ZIP |

Build the upload for the OpenAI plugin portal with:

```
scripts/build-openai-zip.sh
```

It writes `dist/audiopod-openai.zip` (git-ignored). It refuses symlinks, hidden
files under `skills/`, and anything that resolves outside the plugin. It also
fails if a `SKILL.md` is over 256 KiB, a skill is over 5 MiB, or the archive is
over 8 MiB. These size limits are our own conservative ones, not OpenAI's.
OpenAI documents 100 MB compressed, 512 MiB extracted, and 100 MiB per archive
entry ([submission error reference](https://go2.gg/ap-cp-openai-limits)).

The checks in `.github/workflows/ci.yml` validate both Claude plugins, check the
OpenAI manifest's fields, limits, and URLs in the source tree and in the built
ZIP, keep the other agents' manifests in step, and run negative tests for those
checks (`tests/test_ci_checks.py`). Run them locally before opening a pull
request; see `AGENTS.md`.

## What gets sent where

Audio and text you send through these plugins go to AudioPod's servers
(`mcp.audiopod.ai` and `api.audiopod.ai`) for processing. Jobs use credits from
the AudioPod account you connected; see <https://go2.gg/ap-gh-pricing>. Outputs
are stored under AudioPod's retention policy: <https://go2.gg/ap-cp-privacy>.

## Docs and support

- Documentation: <https://go2.gg/ap-gh-docs>
- MCP setup: <https://go2.gg/ap-gh-mcp-docs>
- AudioPod for agents: <https://go2.gg/ap-gh-agents>
- Support: <https://go2.gg/ap-cp-help> or support@audiopod.ai

## License

MIT. See [LICENSE](LICENSE).
