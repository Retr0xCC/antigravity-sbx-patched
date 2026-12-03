**English** | [Русский](README.ru.md)

# Antigravity SBX Patched

> Pre-built hardened **Google Antigravity** container with pre-integrated **QNIX** eligibility patch, built downstream from official `sbx/antigravity-image:latest`.

[![Docker Sandboxes](https://img.shields.io/badge/Docker%20Sandboxes-Supported-blue.svg)](https://docs.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Codeberg](https://img.shields.io/badge/Codeberg-Main_Repo-2185D0?logo=codeberg&logoColor=white)](https://codeberg.org/Retr0xCC/antigravity-sbx-patched)
[![GitHub](https://img.shields.io/badge/GitHub-Mirror-181717?logo=github&logoColor=white)](https://github.com/Retr0xCC/antigravity-sbx-patched)

---

## PART 1. Image and Build Guide

### 1.1. Key Highlights & Build Features

* **Pre-Baked QNIX Patch**: Eligibility patch ([QNIX-Dev/eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher)) is applied and verified at build time (`manager.py status cli -> status: patched`).
* **Auto-Update Lockdown**: The executable `/home/agent/.local/bin/agy` is made read-only (`chmod 0555`), and `AGY_CLI_DISABLE_AUTO_UPDATE=true` is enforced.

> [!IMPORTANT]
> ⚠️ **Network Policies & Isolation**: Sandboxes enforce an **Internet-Only Isolation** model — outbound public Internet is fully permitted (package managers, APIs, git), while access to host services (`localhost`), local networks (LAN), and cloud metadata is strictly denied. See [Section 2.3. Network Policy: Internet-Only Isolation](#23-network-policy-internet-only-isolation-local-network-blocked) for detailed strategy and rules.

---

### 1.2. Quick Start

Artifacts are automatically published to **GitHub Packages (GHCR)**:

* **Container Images**:
  - `ghcr.io/retr0xcc/antigravity-sbx-patched:latest` — minimal base image (agy + patch)
  - `ghcr.io/retr0xcc/antigravity-sbx-patched:media` — specialized media pipeline image (`ffmpeg`, `mkvtoolnix`, `mediainfo`, `jq`)
* **Sandbox Kit (OCI Artifact)**: `ghcr.io/retr0xcc/antigravity-kit:latest`

#### Running in Docker Sandboxes (SBX)

##### Option A. Via Published Kit (No Git clone needed)
The downstream kit is published to GHCR and references the patched `antigravity-sbx-patched` container image.

> **Important**: By default, Docker Sandboxes only permits installing kits from `docker.io/` and `dhi.io/`. To allow pulling kits from GHCR, run this once on your host:
> ```bash
> sbx settings set kit.allowedSources '["docker.io/","dhi.io/","ghcr.io/retr0xcc/"]'
> ```

```bash
# Create sandbox for project
sbx create --name my-sandbox "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/my-project

# Start and attach to the created sandbox
sbx start -a my-sandbox

# Or launch on the fly in the current directory:
sbx run "ghcr.io/retr0xcc/antigravity-kit:latest"
```

##### Option B. Via Local Kit from Repository
```bash
# Launch using defaults declared in spec.yaml
sbx run ./kits/antigravity

# Or create with custom workspace
sbx create --name my-sandbox "./kits/antigravity" /path/to/my-project
```

#### Running in Standard Docker
```bash
docker run -it --rm \
  -v "$(pwd):/home/agent/workspace" \
  -w /home/agent/workspace \
  ghcr.io/retr0xcc/antigravity-sbx-patched:latest bash
```

---

### 1.3. Building the Image Yourself

Downstream build directly from `sbx/antigravity-image:latest` with strict patch validation (build halts if the patch fails):

```bash
# Via build helper (builds base image and media variant)
./ci/build.sh

# Or direct docker build
docker build -t antigravity-sbx-patched:latest -f ci/Dockerfile .
docker build -t antigravity-sbx-patched:media -f kits/media-operator/Dockerfile kits/media-operator
```

* **GitHub Actions**: [.github/workflows/build-and-publish.yml](.github/workflows/build-and-publish.yml) builds and publishes the image to GHCR.

---

## PART 2. Templates

Two launch options are available:

1. **Kit** — Launch via `sbx run ./kits/antigravity` (or via published kit `ghcr.io/retr0xcc/antigravity-kit:latest`). Loads `kits/antigravity/spec.yaml`, providing:
   * Native network isolation: full public Internet egress (`*`) for developer tools/dependencies with strict blocking of local LAN (RFC 1918, `169.254.0.0/16`, `localhost`, `*.local`).
   * Credentials injection (`GEMINI_API_KEY`) via secure proxyManaged with `x-goog-api-key` header injection.
   * Startup hooks (automatically generates `settings.json` and configures MCP Gateway).
   * Entrypoint: auto-launches `agy --dangerously-skip-permissions`.

2. **Env** — Launch via `sbx env run` using `sbxenv.yaml`. Uses built-in `agent: shell` with the container image. Ideal for an interactive shell with manual session management.

```text
antigravity-sbx-patched/
├── templates/                   # Declarative workspace templates (sbxenv)
│   ├── sbxenv.yaml              # Base template (agent: shell)
│   ├── sbxenv-opencode.yaml     # OpenCode + AFFiNE MCP + Crawl4AI/SearXNG + DeepSeek (agent: opencode)
│   ├── sbxenv-math.yaml         # Python, Jupyter, NumPy, SymPy, Pandas
│   ├── sbxenv-edge.yaml         # Ansible, Go, linters
│   ├── sbxenv-affine.yaml       # Node.js 22 LTS, AFFiNE MCP Server
│   ├── sbxenv-media.yaml        # Media pipeline, Jellyfin/Plex planner
│   ├── sbxenv-crawl4ai-searxng.yaml # Local SearXNG MCP (:3000) & Crawl4AI (:11235)
│   └── .env.example             # Environment variables (GEMINI_API_KEY, OPENAI_API_KEY, etc.)
└── kits/                        # Modular SBX Kits (spec.yaml)
    ├── antigravity/             # Base Antigravity agent definition (kind: workload, v3)
    ├── antigravity-local/       # Antigravity workload permitting selective host services (kind: workload, v3)
    ├── math-labs/               # Scientific computing mixin (kind: mixin, v3)
    ├── rpi-edge-node/           # Edge automation mixin (kind: mixin, v3)
    ├── affine-mcp/              # AFFiNE MCP server mixin (kind: mixin, v3)
    ├── media-operator/          # Media pipeline & classifier mixin (kind: mixin, v3)
    ├── crawl4ai-searxng/        # Local SearXNG search + Crawl4AI scraping mixin (kind: mixin, v3)
    └── deepseek/                # DeepSeek provider for OpenCode (kind: mixin, v3)
```

### 2.1. Declarative Workspace Setup (`sbxenv.yaml`)

> [!WARNING]
> **Do not copy `sbxenv.yaml` into the root of `antigravity-sbx-patched`!**
> Placing `sbxenv.yaml` in the repository root litters the Git working tree and binds the SBX local state cache (`.sbx/`) to the toolkit source directory. Templates are meant to be copied to your separate project folders.

Templates declare `agent: shell` because `antigravity` is a modular kit rather than a built-in SBX system agent. Running `sbx env run` starts an interactive shell with the pre-installed and patched `agy` executable available.

```bash
# 1. Copy the template to your target project root
cp templates/sbxenv-math.yaml /path/to/my-project/sbxenv.yaml
cp templates/.env.example /path/to/my-project/.env
cd /path/to/my-project

# 2. Configure GEMINI_API_KEY in .env if needed

# 3. Launch sandbox (all container images and kits are pulled automatically from GHCR)
sbx env run
```

By default, templates reference published kits (`ghcr.io/retr0xcc/...-kit:latest`). If you want to use a local kit copy, specify the path:
```yaml
kits:
  - ./kits/math-labs
```

### 2.2. Attaching Kits Dynamically

All kits in this repository are standardized on **Docker Sandbox Kit Specification v3** (`# syntax=docker/sandbox-kit:3`), ensuring full composition compatibility in SBX without schema mixing errors (`cannot mix v3 kits with v1/v2 kits`).

When creating or launching a sandbox, you can attach any mixin kits using `--kit`:

```bash
# Create a sandbox with base Antigravity workload kit and AFFiNE MCP mixin (v3):
sbx create --name merge "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# Or via ci/create-sandbox.sh (automatically passes ./.env via --env-file
# and selects opencode for deepseek or antigravity-local for crawl4ai-searxng):
./ci/create-sandbox.sh --name deep-research --kit crawl4ai-searxng /path/to/project --start

# Stack multiple kits simultaneously:
sbx create --name full-stack "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# Launch shell agent with patched template and mixin kit:
sbx run shell . --template ghcr.io/retr0xcc/antigravity-sbx-patched:latest \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest

# Launch OpenCode with AFFiNE MCP mixin (auto-configured in ~/.config/opencode/opencode.json):
sbx run opencode . --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# Launch OpenCode with multiple mixin kits simultaneously (Math Labs + AFFiNE MCP):
sbx run opencode . \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# OpenCode + local SearXNG/Crawl4AI (the kit installs Node.js/npm and writes mcp.servers for v2):
sbx run opencode . --kit ghcr.io/retr0xcc/crawl4ai-searxng-kit:latest \
  --env-file .env

# Same launch with an inline token (one-off checks; avoid leaving tokens in shell history):
sbx run opencode . --kit ghcr.io/retr0xcc/crawl4ai-searxng-kit:latest \
  -e CRAWL4AI_API_TOKEN=... \
  -e SEARXNG_MCP_URL=http://host.docker.internal:3000/mcp

# OpenCode + DeepSeek provider (key from .env, provider enabled automatically):
sbx run opencode . --kit ghcr.io/retr0xcc/deepseek-kit:latest \
  --env-file .env

# Via the wrapper: selects the opencode agent and picks up ./.env:
./ci/create-sandbox.sh --agent opencode --kit crawl4ai-searxng /path/to/project --start
```

> [!NOTE]
> The kit detects the OpenCode schema with `opencode --version`: v2 uses `mcp.servers.<name>` (`oauth:false` for `searxng`, `protocol:"legacy"` for `crawl4ai`, the command as an array, and `{env:CRAWL4AI_API_TOKEN}` instead of a literal token); v1 keeps the direct `mcp.<name>` form. Existing `mcp-gateway` entries and unrelated keys are preserved.

### 2.3. Network Policy: Internet-Only Isolation (Local Network Blocked)

AI coding agents require outbound public Internet access (installing packages via `npm`, `pip`, `apt`, `cargo`, querying external APIs, cloning git repositories), while access to the host's local network (`localhost`, LAN) and cloud provider metadata is strictly blocked for security.

Docker Sandboxes implements a native **Deny-First Precedence** network model:
1. **When running as a Kit (`kits/antigravity/spec.yaml`)**:
   Capability `com.docker.sandbox/network-policy@1` is built directly into the descriptor:
   * `runtime.allow: ["*"]` — Grants egress to any public Internet destination.
   * `runtime.deny` — Strictly denies local network, host ports, and metadata:
     - `localhost`, `host.docker.internal`, `*.local`, `*.internal`, `*.lan`, `*.home.arpa`
     - IPv4 private subnets (RFC 1918): `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`
     - Loopback and cloud instance metadata (AWS/GCP/Azure): `127.0.0.0/8`, `169.254.0.0/16`
     - IPv6 local unicast/loopback: `::1`, `fc00::/7`, `fe80::/10`

2. **When running via `sbx env` or standalone sandboxes (Host-level)**:
   Use the provided helper script [ci/init-network.sh](ci/init-network.sh) to initialize host-level policies:
   ```bash
   # Initialize global Internet-only policy for all local sandboxes:
   ./ci/init-network.sh

   # Or scope the policy to an individual sandbox:
   ./ci/init-network.sh --sandbox my-sandbox

   # Allow host.docker.internal (:3000/:11235 for crawl4ai-searxng) while keeping LAN/metadata blocked:
   ./ci/init-network.sh --allow-host-services

   # Check active policy rules:
   ./ci/init-network.sh --status
   ```

   Or execute native `sbx policy` CLI commands directly:
   ```bash
   sbx policy init allow-all
   sbx policy deny network localhost,*.local,*.internal,*.lan,*.home.arpa,host.docker.internal,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,127.0.0.0/8,169.254.0.0/16
   ```

> [!NOTE]
> The `crawl4ai-searxng` mixin adds `"*"` to the runtime allow list, so the whole public Internet is reachable, not just a few AI/package hosts. At the same time it adds deny rules for `*.local`, `*.internal`, `*.lan`, `*.home.arpa`, RFC1918 (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), `169.254.0.0/16`, `fc00::/7`, and `fe80::/10`, so the LAN and cloud metadata stay blocked. Because SBX is deny-wins, `"*"` cannot be combined with a host.docker.internal rule limited to ports 3000/11235; the host gateway is therefore reachable on all ports. Use the MCP gateway or omit `"*"` if strict host-port isolation is required. The install phase still temporarily allows Debian/DHI mirrors and npm to install Node.js/npm and `mcp-remote`.

> [!IMPORTANT]
> If you previously ran `./ci/init-network.sh` without `--allow-host-services`, its global deny rules may cover `host.docker.internal`/`localhost` and override access to the local MCP servers. Re-run with `./ci/init-network.sh --allow-host-services` or remove those deny rules.

### 2.4. Custom Kit Markdown Prompts (`kits/<kit>/prompts/*.md`)

Any kit can include custom `.md` guidelines under `kits/<kit>/prompts/*.md` (for example, `kits/crawl4ai-searxng/prompts/mcp-research.md`).

When creating a sandbox with that kit, prompts are automatically installed using each agent's native customization mechanism:
* **Google Antigravity (`agy`)**: native plugin at `~/.gemini/config/plugins/<kit>/` (`plugin.json` + `rules/AGENTS.md` for `always_on` prompts; optional YAML frontmatter supports `trigger: model_decision | glob | manual`, `description`, `globs`, and `type: skill` -> `skills/<name>/SKILL.md`)
* **OpenCode (`opencode`)**: `~/.config/opencode/rules/<name>.md` registered in the `instructions` array of `~/.config/opencode/opencode.json` (plus `~/.config/opencode/skills/<name>/SKILL.md` for `type: skill`)
* **Claude Code (`claude`)**: `~/.claude/rules/<name>.md` (preserves optional `paths:` frontmatter) and `~/.claude/skills/<name>/SKILL.md` for `type: skill`

After adding or editing `.md` files in `kits/<kit>/prompts/`, synchronize `spec.yaml` (and `setup.sh`):
```bash
python3 ./ci/sync_prompts.py
# Check-only mode (enforced in CI and ci/build.sh):
python3 ./ci/sync_prompts.py --check
```

### 2.5. Debugging Kits and MCP

Startup hooks run on every container start and append their output to the log:

```bash
sbx exec <sandbox> cat /var/log/sbx-kit-startup.log
# If a hook wrote outside $HOME, read it as root:
sbx exec -u root <sandbox> cat /var/log/sbx-kit-startup.log
```

The `crawl4ai-searxng` hook is idempotent and can be re-run without `su`/sudo as the sandbox user. The dispatcher itself wraps the command in `su`, so re-running the generated hook is easier as root:

```bash
# Re-run the generated startup hook:
sbx exec -u root <sandbox> /etc/durable-startup.d/002-startup-crawl4ai-searxng/000-cmd.sh

# Or run the manual helper as the agent user (no su):
sbx cp ./kits/crawl4ai-searxng/setup.sh <sandbox>:/tmp/setup.sh
sbx exec <sandbox> bash /tmp/setup.sh
```

Repeated runs do not duplicate entries: JSON configs are merged idempotently, and `mcp-gateway` plus unrelated keys are preserved.

Check MCP from inside the sandbox:

```bash
# OpenCode: give the background service a few seconds after start/restart
opencode mcp list
opencode debug config | jq '.mcp'   # resolved v2 config (tokens redacted)
# In the TUI: /mcps

# Direct connectivity
curl -fsS http://host.docker.internal:3000/health
curl -fsS http://host.docker.internal:11235/health
curl -fsS http://host.docker.internal:11235/mcp/schema \
  -H "Authorization: Bearer ${CRAWL4AI_API_TOKEN}"
```

> [!NOTE]
> In OpenCode 2.4.x, `opencode mcp list` may print `No MCP servers configured` immediately after `opencode service restart` or during the first seconds of boot, before the background service finishes loading the config. Wait a few seconds and retry; `/mcps` in the TUI is also useful. If the list stays empty, verify that `opencode debug config` contains `mcp.servers.searxng` and `mcp.servers.crawl4ai`.

**Crawl4AI token.** Two options:
1. `CRAWL4AI_API_TOKEN` in `.env` (or `-e`/`--env-file`) — the simple path; for OpenCode v2 the config stores `{env:CRAWL4AI_API_TOKEN}`, so the literal token stays only in the environment.
2. Host credential binding: the kit declares an optional `credential@1` for service `crawl4ai` and injects `Authorization: Bearer ...` at the proxy for `host.docker.internal:11235` and `localhost:11235`. With non-interactive `sbx run --no-input`, SBX prints a note that no binding authorizes `crawl4ai`; run `sbx run` interactively once (or edit `~/.config/sbx/credentials.yaml`). When injected, the sandbox sees the `proxy-managed` sentinel; the bridge forwards it, and a small undici preload makes `mcp-remote` use the SBX HTTP proxy, which replaces the sentinel with the real token. If neither option is configured, Crawl4AI answers `401` and `crawl4ai` shows as failed, while `searxng` and `mcp-gateway` keep working.

> [!IMPORTANT]
> If `sbx secret ls` lists a `crawl4ai` service, the stored binding takes precedence over `CRAWL4AI_API_TOKEN` from `.env`: the proxy replaces the `Authorization` header. The startup log reports the token source as `proxy-managed by SBX credential binding`, `configured from environment`, or `not configured`. To use the env-file key, remove the binding with `sbx secret rm crawl4ai -f` (irreversible) or update it. `.env` values are sanitized for CRLF, whitespace, quotes, a `Bearer ` prefix, and inline comments (`# ...`).

**DeepSeek provider.** The `kits/deepseek` mixin enables OpenCode's built-in provider. Set the key in `.env`:

```bash
sbx run opencode . \
  --kit ghcr.io/retr0xcc/deepseek-kit:latest \
  --env-file .env
```

```dotenv
DEEPSEEK_API_KEY=...
# Optional: default OpenCode model.
DEEPSEEK_MODEL=deepseek/deepseek-flash
```

Verify after startup (the OpenCode background service needs a few seconds):

```bash
opencode auth list | grep -i deepseek
opencode models | grep '^deepseek/'
```

The kit writes `providers.deepseek` (v2) or `provider.deepseek` (v1) without a literal key. For interactive key entry it declares an optional `credential@1` for service `deepseek`; a binding takes precedence over `.env` and is removed with `sbx secret rm deepseek -f`. Network: `api.deepseek.com:443` and `*.deepseek.com:443`.

**Node.js and the bridge.** The kit's install hook provides Node.js/npm, `mcp-remote`, and `undici`. If the global install fails, `crawl4ai-mcp-bridge` falls back to `npx -y mcp-remote` (`registry.npmjs.org` is allowed at runtime). The bridge runs `mcp-remote` with a small undici preload: Node 20's global `fetch` ignores `HTTP_PROXY`, so the preload routes it through `EnvHttpProxyAgent` to the SBX proxy — without this, proxy-managed credentials are not injected.

> [!WARNING]
> Files under the sandbox home (`$HOME`) and the workspace persist across restarts, while `/var/log/sbx-kit-startup.log` belongs to the container and may be recreated. Do not store tokens in the workspace or in commits: use a gitignored `.env` via `--env-file`, or a host credential binding. Re-running the hook is safe.

---

## License & Disclaimer

* This toolkit is open-sourced under the **[MIT License](LICENSE)** (© 2026 Retr0xCC).
* Eligibility patch logic is powered by [QNIX-Dev/eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher) (MIT License, © 2026 QNIX-Dev).
* **Disclaimer**: This is an independent community project. It is not affiliated with, endorsed by, or sponsored by Google LLC or Docker, Inc. "Google Antigravity" is a trademark of Google LLC. "Docker" and "Docker Sandboxes" are trademarks of Docker, Inc.
