<div align="center">

# Antigravity SBX Patched

Google Antigravity (`agy`) images for Docker Sandboxes with **antigravity-hakimi** pre-applied and modular v3 kits published to GHCR.

[![Docker Sandboxes](https://img.shields.io/badge/Docker%20Sandboxes-v3%20Kits-blue.svg)](https://docs.docker.com/ai/sandboxes/)
[![GHCR](https://img.shields.io/badge/Registry-GHCR-24292F?logo=github&logoColor=white)](docs/en/kits.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[Русский](README.ru.md) • [Quick Start](#quick-start) • [Command Recipes](docs/en/commands.md) • [Docs](docs/en/README.md) • [Codeberg](https://codeberg.org/Retr0xCC/antigravity-sbx-patched) • [GitHub](https://github.com/Retr0xCC/antigravity-sbx-patched)

</div>

## Why

The upstream `sbx/antigravity:latest` image ships without the region-unlock patch or reusable domain toolchains. This repository builds a verified downstream image and publishes composable v3 SBX kits to GHCR.

- **Pre-patched and locked:** `antigravity-hakimi` is applied and verified during build; the binary is immutable (`chmod 0555`, `AGY_CLI_DISABLE_AUTO_UPDATE=true`).
- **Composable v3 kits:** pair `antigravity` or `antigravity-local` with any mixin (`antigravity-shared`, `deep-research`, `rpi-edge-node`, `math-labs`, `affine-mcp`, `media-operator`, `opencode-shared`, `deepseek`).
- **Network isolation:** public Internet (`*`) is allowed while LAN (RFC 1918), loopback, and cloud metadata endpoints remain blocked.
- **Automated publishing:** GitHub Actions tracks upstream `sbx/antigravity:latest` and patcher updates, rebuilds images, and prunes stale GHCR tags.

## Quick Start

Allow GHCR kit downloads once on the host:

```bash
sbx settings set kit.allowedSources '["docker.io/","dhi.io/","ghcr.io/retr0xcc/"]'
```

### Common Commands (no clone required)

```bash
# 1. Strict Internet-Only agent (no host or LAN access)
sbx create --name my-project "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project
sbx exec -it my-project agy --dangerously-skip-permissions

# 2. Shared auth + host research services (browse / SearXNG / Crawl4AI / CDP :9222)
sbx create --name research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest

# 3. Quick run in the current directory
sbx run "ghcr.io/retr0xcc/antigravity-kit:latest"
```

### Local Development & Build

```bash
git clone https://github.com/Retr0xCC/antigravity-sbx-patched.git
cd antigravity-sbx-patched
./ci/build.sh
```

## Main Kits

| Kit (GHCR) | Kind | Purpose |
| :--- | :--- | :--- |
| `antigravity-kit:latest` | workload | Strict `agy` agent (Internet-Only) |
| `antigravity-local-kit:latest` | workload | `agy` + `host.docker.internal` and Chromium CDP `:9222` |
| `antigravity-shared-kit:latest` | mixin | Shared Google OAuth, onboarding, and `settings.json` |
| `deep-research-kit:latest` | mixin | `browse` MCP relay + SearXNG (`:3000`) + Crawl4AI (`:11235`) + `mcp-research.md` rules |
| `opencode-shared-kit:latest` | mixin | Shared `cli.json` / `usage-limits.jsonc` and `opencode-go` secret |
| `rpi-edge-node-kit:latest` | mixin | `uv`, `ansible-core`, `ansible-lint`, `yamllint`, `community.general` |
| `math-labs-kit:latest` | mixin | `uv`, `~/.venv` with Jupyter, NumPy, SciPy, Matplotlib, SymPy, Pandas |
| `affine-mcp-kit:latest` | mixin | `affine-mcp-server` for Antigravity and OpenCode |
| `media-operator-kit:latest` | mixin | Metadata allowlist and context for `antigravity-operator` (with `:media` image) |
| `deepseek-kit:latest` | mixin | DeepSeek provider for OpenCode |

## Documentation

| Page | Description |
| :--- | :--- |
| [docs/en/commands.md](docs/en/commands.md) | Copy-pasteable command recipes (`shared`, `deep-research`, `rpi-edge-node`, `math-labs`, OpenCode, Docker, local kits) |
| [docs/en/kits.md](docs/en/kits.md) | Full catalog of images, kits, and `sbxenv.yaml` templates |
| [docs/en/network-and-secrets.md](docs/en/network-and-secrets.md) | Network policy, `init-network.sh`, `sbx secret` (`browse`, `crawl4ai`, `deepseek`, `opencode-go`, `google`) |
| [docs/en/prompts-and-build.md](docs/en/prompts-and-build.md) | Kit markdown prompts (`sync_prompts.py`), local build, and CI workflow |
| [docs/en/troubleshooting.md](docs/en/troubleshooting.md) | Startup logs, MCP checks, `browse`/`crawl4ai` 401 fixes, Chromium CDP, DHI notes |

## License

[MIT](LICENSE) © 2026 Retr0xCC. `agy` CLI patching logic comes from [cli117/antigravity-hakimi](https://github.com/cli117/antigravity-hakimi). Independent community project, not affiliated with Google LLC or Docker, Inc.
