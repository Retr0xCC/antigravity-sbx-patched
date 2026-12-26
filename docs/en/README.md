[Русский](../../README.md) | **English**

<div align="center">

# Antigravity SBX Patched

Google Antigravity (`agy`) images for Docker Sandboxes with **antigravity-hakimi** pre-applied and modular v3 kits published to GHCR.

[![Build and Publish](https://github.com/Retr0xCC/antigravity-sbx-patched/actions/workflows/build-and-publish.yml/badge.svg)](https://github.com/Retr0xCC/antigravity-sbx-patched/actions/workflows/build-and-publish.yml)
[![Docker Sandboxes](https://img.shields.io/badge/Docker%20Sandboxes-v3%20Kits-blue.svg)](https://docs.docker.com/ai/sandboxes/)
[![GHCR](https://img.shields.io/badge/Registry-GHCR-24292F?logo=github&logoColor=white)](kits.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](../../LICENSE)

</div>

## Why

The upstream `sbx/antigravity:latest` image ships without the region-unlock patch or reusable domain toolchains. This repository builds a verified downstream image and publishes composable v3 SBX kits to GHCR.

- **Pre-patched and locked:** `antigravity-hakimi` is applied and verified during build; the binary is immutable (`chmod 0555`, `AGY_CLI_DISABLE_AUTO_UPDATE=true`).
- **Composable v3 kits:** pair `antigravity` or `antigravity-local` with any mixin (`antigravity-shared`, `deep-research`, `rpi-edge-node`, `math-labs`, `affine-mcp`, `media-operator`, `opencode-shared`, `deepseek`).
- **Network isolation:** public Internet (`*`) is allowed while LAN (RFC 1918), loopback, and cloud metadata endpoints remain blocked.
- **Automated publishing:** GitHub Actions validates prompts and kit specs, tracks upstream `sbx/antigravity:latest` and patcher updates, rebuilds images, and prunes stale GHCR tags.

## Quick Start

```bash
sbx settings set kit.allowedSources '["docker.io/","dhi.io/","ghcr.io/retr0xcc/"]'

# Strict Internet-Only agent
sbx create --name my-project "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project
sbx exec -it my-project agy --dangerously-skip-permissions

# Shared auth + host research services (browse / SearXNG / Crawl4AI / CDP :9222)
sbx create --name research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest
```

## Documentation

- [Copy-Pasteable Command Recipes](commands.md) — ready-to-run kit combinations for Antigravity, OpenCode, Docker, and local development.
- [Images, Kits & Templates Catalog](kits.md) — all published GHCR artifacts and `templates/sbxenv-*.yaml`.
- [Network & Secrets](network-and-secrets.md) — Internet-Only, `antigravity-local`, `ci/init-network.sh`, and `sbx secret` bindings (`browse`, `crawl4ai`, `deepseek`, `opencode-go`, `google`).
- [Kit Prompts & Build](prompts-and-build.md) — `kits/<kit>/prompts/*.md`, `ci/sync_prompts.py`, `ci/validate_kits.py`, `ci/build.sh`, and GitHub Actions.
- [Troubleshooting](troubleshooting.md) — startup logs, MCP checks, HTTP 401 fixes, Chromium CDP `:9222`, `uv`, and CA certificates on DHI.
