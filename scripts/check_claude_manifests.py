#!/usr/bin/env python3
"""Check the Claude marketplace: marketplace.json parses, lists both plugins,
every entry's source directory exists with a .claude-plugin/plugin.json whose
name and version match the entry, and each plugin has an MCP config with an
https URL.

Also checks the other agents' manifests stay in step with it: each plugin's
Cursor manifest (.cursor-plugin/plugin.json) and Agent Plugins manifest
(plugin.json) carry the same name and version, its Agent Plugins mcp.json
points at the same URLs as .mcp.json, the Cursor marketplace lists both
plugins, and the Gemini CLI extension (gemini-extension.json) has the
marketplace version and the audiopod-studio URL.

Usage: python3 scripts/check_claude_manifests.py [--root DIR]
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED = {"audiopod": "./plugins/audiopod", "audiopod-studio": "./plugins/audiopod-studio"}

errors = []


def read_json(path, label):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError) as e:
        errors.append(f"{label}: cannot read ({e.__class__.__name__})")
        return None


def server_urls(cfg, key="url"):
    return {name: s.get(key) for name, s in (cfg or {}).get("mcpServers", {}).items()}


def check_entry(root, market, entry):
    name = entry.get("name")
    source = entry.get("source")
    if not isinstance(name, str) or not name:
        errors.append(f"marketplace.json: an entry has no name ({entry!r})")
        return
    if not isinstance(source, str) or not source:
        errors.append(f"marketplace.json: {name} has no source")
        return
    if name in EXPECTED and source != EXPECTED[name]:
        errors.append(f"marketplace.json: {name} source is {source!r}, expected {EXPECTED[name]!r}")
    src = os.path.normpath(os.path.join(root, source))
    if not os.path.isdir(src):
        errors.append(f"{name}: source directory {source} does not exist")
        return
    manifest_path = os.path.join(src, ".claude-plugin", "plugin.json")
    if not os.path.isfile(manifest_path):
        errors.append(f"{name}: missing .claude-plugin/plugin.json")
        return
    manifest = json.load(open(manifest_path))
    if manifest.get("name") != name:
        errors.append(f"{name}: plugin.json name is {manifest.get('name')!r}")
    for field in ("version", "description"):
        if not manifest.get(field):
            errors.append(f"{name}: plugin.json {field} is missing")
    if manifest.get("version") != entry.get("version"):
        errors.append(f"{name}: plugin.json version {manifest.get('version')} != marketplace {entry.get('version')}")
    if entry.get("version") != market.get("metadata", {}).get("version"):
        errors.append(f"{name}: marketplace entry version differs from metadata.version")
    mcp_path = os.path.join(src, ".mcp.json")
    if not os.path.isfile(mcp_path):
        errors.append(f"{name}: missing .mcp.json")
        return
    servers = json.load(open(mcp_path)).get("mcpServers", {})
    if not servers:
        errors.append(f"{name}: .mcp.json declares no servers")
    for server, cfg in servers.items():
        if not str(cfg.get("url", "")).startswith("https://"):
            errors.append(f"{name}: .mcp.json server {server} url is not https")
    for other in (os.path.join(".cursor-plugin", "plugin.json"), "plugin.json"):
        m = read_json(os.path.join(src, other), f"{name}: {other}")
        if m is None:
            continue
        if m.get("name") != name:
            errors.append(f"{name}: {other} name is {m.get('name')!r}")
        if m.get("version") != entry.get("version"):
            errors.append(f"{name}: {other} version {m.get('version')} != marketplace {entry.get('version')}")
    agent_mcp = read_json(os.path.join(src, "mcp.json"), f"{name}: mcp.json")
    if agent_mcp is not None and server_urls(agent_mcp) != server_urls({"mcpServers": servers}):
        errors.append(f"{name}: mcp.json servers {server_urls(agent_mcp)} != .mcp.json {server_urls({'mcpServers': servers})}")


def check_other_agents(root, market):
    version = market.get("metadata", {}).get("version")
    cursor = read_json(os.path.join(root, ".cursor-plugin", "marketplace.json"), ".cursor-plugin/marketplace.json")
    if cursor is not None:
        sources = {e.get("name"): e.get("source") for e in cursor.get("plugins", []) if isinstance(e, dict)}
        for name, source in EXPECTED.items():
            if sources.get(name) != source[2:]:
                errors.append(f".cursor-plugin/marketplace.json: {name} source is {sources.get(name)!r}, expected {source[2:]!r}")
        if cursor.get("metadata", {}).get("version") != version:
            errors.append(f".cursor-plugin/marketplace.json: version differs from marketplace {version}")
    gemini = read_json(os.path.join(root, "gemini-extension.json"), "gemini-extension.json")
    if gemini is not None:
        if gemini.get("version") != version:
            errors.append(f"gemini-extension.json: version {gemini.get('version')} != marketplace {version}")
        studio = read_json(os.path.join(root, "plugins", "audiopod-studio", ".mcp.json"), "audiopod-studio: .mcp.json")
        if studio is not None and server_urls(gemini, "httpUrl") != server_urls(studio):
            errors.append(f"gemini-extension.json: servers {server_urls(gemini, 'httpUrl')} != audiopod-studio .mcp.json {server_urls(studio)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=ROOT, help="repository root holding .claude-plugin/marketplace.json")
    args = parser.parse_args()

    market = json.load(open(os.path.join(args.root, ".claude-plugin", "marketplace.json")))
    entries = market.get("plugins", [])
    names = {e.get("name") for e in entries if isinstance(e, dict)}
    for name in EXPECTED:
        if name not in names:
            errors.append(f"marketplace.json: plugin {name} is not listed")
    for entry in entries:
        if not isinstance(entry, dict):
            errors.append(f"marketplace.json: entry {entry!r} is not an object")
            continue
        check_entry(args.root, market, entry)
    check_other_agents(args.root, market)

    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: marketplace lists {len(entries)} plugins and every source is a valid plugin")


if __name__ == "__main__":
    main()
