[Русский](../prompts-and-build.md) | **English**

# Kit Prompts & Build

## Custom Markdown Prompts (`kits/<kit>/prompts/*.md`)

Any kit may ship `.md` prompt files inside `kits/<kit>/prompts/` (for example, `kits/deep-research/prompts/mcp-research.md`).

On sandbox startup they are installed natively:
- **Antigravity (`agy`):** `~/.gemini/config/plugins/<kit>/` (`plugin.json` + `rules/AGENTS.md` for `always_on`; `skills/<name>/SKILL.md` for `type: skill`).
- **OpenCode:** `~/.config/opencode/rules/<name>.md` (registered in `instructions` inside `opencode.json`; `skills/<name>/SKILL.md` for `type: skill`).

After editing any file under `kits/<kit>/prompts/`, regenerate `spec.yaml`:

```bash
python3 ./ci/sync_prompts.py
python3 ./ci/sync_prompts.py --check   # Verify without modifying (used in CI)
```

## Local Build

```bash
# Build base and :media images
./ci/build.sh

# Or directly
docker build -t antigravity-sbx-patched:latest -f ci/Dockerfile .
docker build -t antigravity-sbx-patched:media -f kits/media-operator/Dockerfile kits/media-operator
```

The build starts from `docker.io/sbx/antigravity:latest`, installs `python3` if absent, applies `antigravity-hakimi`, verifies `patched` status, locks the binary (`chmod 0555`), and sets `AGY_CLI_DISABLE_AUTO_UPDATE=true`.

## Automated Build (GitHub Actions)

`.github/workflows/build-and-publish.yml`:
- triggers on push to `main`, `v*` tags, manual `workflow_dispatch`, and daily schedule;
- checks prompt sync (`sync_prompts.py --check`);
- validates all `kits/*/spec.yaml` and `install`/`startup` shell syntax (`ci/validate_kits.py`);
- detects upstream image and `antigravity-hakimi` updates;
- builds and pushes the base image, `:media`, workload kits (`antigravity`, `antigravity-local`), and all mixin kits to GHCR (fails if any mixin fails);
- prunes orphaned untagged GHCR versions via `ci/prune_ghcr.py`.
