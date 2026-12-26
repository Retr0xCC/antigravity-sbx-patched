[Русский](../kits.md) | **English**

# Images, Kits & Templates Catalog

All kits conform to **Docker Sandbox Kit Specification v3** (`# syntax=docker/sandbox-kit:3`) and compose cleanly.

## Container Images (GHCR)

- `ghcr.io/retr0xcc/antigravity-sbx-patched:latest` — base image derived from `docker.io/sbx/antigravity:latest` (Debian 13 trixie DHI, `python3` installed, `antigravity-hakimi` applied).
- `ghcr.io/retr0xcc/antigravity-sbx-patched:media` / `:media-latest` — media variant with `ffmpeg`, `mkvtoolnix`, `mediainfo`, and `jq`.

## Workload Kits (primary agent)

| Kit | GHCR | Description |
| :--- | :--- | :--- |
| `antigravity` | `ghcr.io/retr0xcc/antigravity-kit:latest` | `agy` with Internet-Only Isolation: public Internet (`*`) allowed; `localhost`, `host.docker.internal`, RFC 1918 LAN, and cloud metadata blocked. |
| `antigravity-local` | `ghcr.io/retr0xcc/antigravity-local-kit:latest` | `agy` with `host.docker.internal` access (LAN and metadata stay blocked), `127.0.0.1:9222 -> host.docker.internal:9222` bridge, and `chrome_devtools` MCP for `/browser` (`CHROMIUM_CDP_PORT`). |

## Mixin Kits (`--kit`)

| Kit | GHCR | Description |
| :--- | :--- | :--- |
| `antigravity-shared` | `ghcr.io/retr0xcc/antigravity-shared-kit:latest` | Shares Google OAuth, `onboarding.json`, `nux_state.json`, `jetski_state.pbtxt`, `settings.json` (except `modelProvider`), and `~/.config/antigravity` via `host-mount@1`. Keeps `conversations/`, `brain/`, `mcp_config.json`, and `plugins/` isolated. |
| `opencode-shared` | `ghcr.io/retr0xcc/opencode-shared-kit:latest` | Shares `cli.json` (including `@mynameistito/opencode-usage-limits`) and `usage-limits.jsonc` via `host-mount@1`, plus optional `opencode-go` secret (`OPENCODE_API_KEY`). |
| `deep-research` | `ghcr.io/retr0xcc/deep-research-kit:latest` | Registers `browse` MCP (host relay `:19988`), SearXNG (`:3000/mcp`), and Crawl4AI (`:11235/mcp/sse` via `crawl4ai-mcp-bridge`) for Antigravity and OpenCode v1/v2, and installs `mcp-research.md` rules. |
| `rpi-edge-node` | `ghcr.io/retr0xcc/rpi-edge-node-kit:latest` | Installs `uv` (to `/usr/local/bin` via `UV_UNMANAGED_INSTALL`), then `ansible-core`, `ansible-lint`, `yamllint`, and `community.general`; sets DHI `SSL_CERT_FILE` fallback. |
| `math-labs` | `ghcr.io/retr0xcc/math-labs-kit:latest` | Installs `uv` and seeds `~/.venv` with `jupyterlab`, `notebook`, `numpy`, `scipy`, `matplotlib`, `pandas`, `sympy`, `ipykernel`, and Jupyter kernel `math-labs`. |
| `affine-mcp` | `ghcr.io/retr0xcc/affine-mcp-kit:latest` | Installs `affine-mcp-server` (and `nodejs`/`npm` on DHI) and registers `affine` MCP for Antigravity and OpenCode v1/v2. |
| `media-operator` | `ghcr.io/retr0xcc/media-operator-kit:latest` | Jellyfin/Plex planner context and metadata domain allowlist (IMDb, TMDb, TheTVDB, Wikipedia, OpenLibrary, MusicBrainz). Paired with `:media` image. |
| `deepseek` | `ghcr.io/retr0xcc/deepseek-kit:latest` | Enables DeepSeek provider (`api.deepseek.com`) in OpenCode v1/v2 without writing literal keys to JSON. |

## Declarative Templates (`templates/sbxenv-*.yaml`)

Do not copy `sbxenv.yaml` into the `antigravity-sbx-patched` repo root — copy it into your target project directory:

```bash
cp templates/sbxenv-math.yaml /path/to/my-project/sbxenv.yaml
cp templates/.env.example /path/to/my-project/.env
cd /path/to/my-project
sbx env run
```

Available templates: `sbxenv.yaml`, `sbxenv-opencode.yaml`, `sbxenv-deep-research.yaml`, `sbxenv-math.yaml`, `sbxenv-edge.yaml`, `sbxenv-affine.yaml`, `sbxenv-media.yaml`.
