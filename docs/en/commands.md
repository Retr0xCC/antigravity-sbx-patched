[Русский](../commands.md) | **English**

# Copy-Pasteable Command Recipes

Enable GHCR kit downloads once on the host:

```bash
sbx settings set kit.allowedSources '["docker.io/","dhi.io/","ghcr.io/retr0xcc/"]'
```

For proxy-managed local HTTP secrets (`browse`, `crawl4ai` on `localhost`/`host.docker.internal`):

```bash
sbx settings set secret.allowPlaintextHTTP localhost
```

---

## Antigravity (`agy`) — GHCR

### 1. Strict agent (Internet-Only)

```bash
sbx create --name my-project "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project
sbx exec -it my-project agy --dangerously-skip-permissions
```

### 2. Strict + shared auth (`shared`)

```bash
sbx create --name my-project "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest
```

### 3. `shared` + `deep-research` (`browse`, SearXNG, Crawl4AI, CDP `:9222`)

```bash
sbx create --name research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest
```

### 4. `shared` + `deep-research` + `rpi-edge-node` (Ansible, `uv`)

```bash
sbx create --name rpi-edge-node "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/rpi-edge-node \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/rpi-edge-node-kit:latest
```

### 5. `shared` + `math-labs` (Python `~/.venv`, Jupyter, SciPy)

```bash
sbx create --name math "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/math \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest
```

### 6. `shared` + `affine-mcp`

```bash
sbx create --name affine "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest
```

### 7. Combined: `local` + `shared` + `deep-research` + `affine-mcp` + `math-labs`

```bash
sbx create --name workspace "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest
```

### 8. Quick run in the current directory

```bash
sbx run "ghcr.io/retr0xcc/antigravity-kit:latest"
```

---

## OpenCode — GHCR

### 1. OpenCode + `opencode-shared` + `deepseek`

```bash
sbx create --name oc-project opencode /path/to/project \
  --kit ghcr.io/retr0xcc/opencode-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deepseek-kit:latest
```

### 2. OpenCode + `opencode-shared` + `deep-research` + `deepseek`

```bash
sbx create --name oc-research opencode /path/to/project \
  --kit ghcr.io/retr0xcc/opencode-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest \
  --kit ghcr.io/retr0xcc/deepseek-kit:latest
```

### 3. OpenCode + `affine-mcp` + `math-labs`

```bash
sbx run opencode . \
  --kit ghcr.io/retr0xcc/opencode-shared-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest
```

---

## Shell / Docker

```bash
# SBX shell sandbox with patched image and mixin
sbx run shell . --template ghcr.io/retr0xcc/antigravity-sbx-patched:latest \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest

# Plain Docker
docker run -it --rm \
  -v "$(pwd):/home/agent/workspace" \
  -w /home/agent/workspace \
  ghcr.io/retr0xcc/antigravity-sbx-patched:latest bash
```

---

## Managing SBX Sandboxes

```bash
sbx ls                                     # List sandboxes
sbx run --name research                    # Reattach to an existing sandbox
sbx exec -it research bash                 # Open shell (auto-starts if stopped)
sbx stop research                          # Stop without removing
sbx rm -f research                         # Remove
```

---

## Local Kits (when editing `spec.yaml`)

```bash
# Direct local paths
sbx create --name research ./kits/antigravity-local /path/to/project \
  --kit ./kits/antigravity-shared \
  --kit ./kits/deep-research

# Wrapper script ci/create-sandbox.sh (loads ./.env automatically)
./ci/create-sandbox.sh --local --name research \
  --kit antigravity-shared --kit deep-research /path/to/project --start
```
