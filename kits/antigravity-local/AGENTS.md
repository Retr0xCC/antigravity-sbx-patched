# Google Antigravity (Patched, Local Host Services)

Google's Antigravity agent is available in this sandbox as `agy` with the
antigravity-hakimi region-unlock patch pre-baked. Run it from the shell or use it directly as your
primary coding agent.

Authentication has two modes and the sandbox picks between them for you: with
a Google credential bound, `GEMINI_API_KEY` carries a sentinel the egress
proxy swaps for the real key at Google's endpoints, and a startup hook sets
`modelProvider: gemini` in `~/.gemini/antigravity-cli/settings.json`. With
nothing bound, that key is removed and `agy` falls back to its interactive
Google sign-in.

Egress is governed by Docker Sandboxes network policy: public Internet (`*`) and host
services via `host.docker.internal` (normalized to `localhost` by the SBX proxy) are
permitted, while local LAN subnets (RFC 1918) and cloud metadata remain blocked.
Chromium CDP on the host (`CHROMIUM_CDP_PORT`, default `9222`) is bridged to
`127.0.0.1:9222` inside the sandbox and registered as the `chrome_devtools` MCP server
in `~/.gemini/config/mcp_config.json` so `agy` `/browser` can attach to the host browser.
