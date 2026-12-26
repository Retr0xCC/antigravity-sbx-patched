[Русский](../troubleshooting.md) | **English**

# Troubleshooting

## Startup Hook Logs

```bash
sbx exec <sandbox> cat /var/log/sbx-kit-startup.log
# Or as root:
sbx exec -u root <sandbox> cat /var/log/sbx-kit-startup.log
```

## Check MCP Servers Inside the Sandbox

```bash
# OpenCode (allow a few seconds after restart)
opencode mcp list
opencode debug config | jq '.mcp'

# Direct host reachability checks
curl -fsS http://127.0.0.1:9222/json/version
curl -fsS http://host.docker.internal:3000/health
curl -fsS http://host.docker.internal:11235/health
```

If `opencode mcp list` is empty immediately after startup, wait a few seconds and retry (or open `/mcps` in the TUI).

## `browse` or `crawl4ai` Returns HTTP `401`

1. Allow plaintext HTTP credential injection on `localhost`:
   ```bash
   sbx settings set secret.allowPlaintextHTTP localhost
   ```
2. Verify secrets and bindings:
   ```bash
   sbx secret ls
   ```
   `~/.config/sbx/credentials.yaml` must bind `crawl4ai` (`host.docker.internal:11235`, `localhost:11235`) and `browse` (`host.docker.internal:19988`, `localhost:19988`).
3. Confirm the startup log prints `proxy-managed by SBX credential binding`.

## Chromium CDP (`:9222`) for `/browser`

Start Chromium on the host with remote debugging:

```bash
chromium --remote-debugging-port=9222 --user-data-dir="$HOME/.gemini/antigravity-browser-profile"
```

Override the port with `CHROMIUM_CDP_PORT` (or disable with `0`).

## `uv: not found` or `PermissionError` on `/home/agent/.config`

`sbx/antigravity:latest` (Debian 13 DHI) does not preinstall `uv`. Starting with `rpi-edge-node-kit:1.1.1` and `math-labs-kit:1.1.1`:
- `uv` installs to `/usr/local/bin` with `HOME=/root XDG_CONFIG_HOME=/root/.config UV_UNMANAGED_INSTALL=/usr/local/bin` (leaving `/home/agent/.config` untouched);
- managed Python falls back to `SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt` when unset.

For an existing sandbox affected by older kits:

```bash
sbx exec <sandbox> sudo chown -R agent:agent /home/agent/.config
```
