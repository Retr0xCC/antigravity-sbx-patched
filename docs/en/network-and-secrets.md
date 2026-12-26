[Русский](../network-and-secrets.md) | **English**

# Network & Secrets

## Network Isolation Model

Docker Sandboxes uses **Deny-First Precedence**:

- **`antigravity` (Internet-Only):** `runtime.allow: ["*"]`; `runtime.deny` blocks `localhost`, `host.docker.internal`, `*.local`, `*.internal`, `*.lan`, `*.home.arpa`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.0/8`, `169.254.0.0/16`, `::1`, `fc00::/7`, `fe80::/10`.
- **`antigravity-local` and `deep-research`:** public Internet (`*`) and `host.docker.internal` (`:9222`, `:3000`, `:11235`, `:19988`) are allowed; LAN (RFC 1918), `*.local`/`*.lan`/`*.home.arpa`, and cloud metadata remain blocked.

> Because of SBX "deny wins" semantics, `"*"` cannot be combined with per-port restriction on `host.docker.internal`. Use the MCP gateway or remove `"*"` for strict host-port isolation.

## Host Policy Script (`ci/init-network.sh`)

```bash
./ci/init-network.sh                        # Global Internet-Only policy
./ci/init-network.sh --allow-host-services  # Allow host.docker.internal (deep-research / /browser)
./ci/init-network.sh --sandbox my-sandbox   # Apply to one sandbox only
./ci/init-network.sh --status               # Show active rules
```

If `ci/init-network.sh` was previously run without `--allow-host-services`, its global deny for `host.docker.internal` will block local MCP servers — rerun it with `--allow-host-services`.

## Secrets (`sbx secret` and `~/.config/sbx/credentials.yaml`)

Allow plaintext HTTP credential injection on `localhost` once for local services (`browse`, `crawl4ai`):

```bash
sbx settings set secret.allowPlaintextHTTP localhost
```

`credential@1` services declared by kits:

| Service | Kit | Env Var | Injection Domains |
| :--- | :--- | :--- | :--- |
| `google` | `antigravity`, `antigravity-local` | `GEMINI_API_KEY` | `generativelanguage.googleapis.com` (`x-goog-api-key`) |
| `crawl4ai` | `deep-research` | `CRAWL4AI_API_TOKEN` | `host.docker.internal:11235`, `localhost:11235` (`Bearer`) |
| `browse` | `deep-research` | `BROWSE_RELAY_TOKEN` | `host.docker.internal:19988`, `localhost:19988` (`Bearer`) |
| `deepseek` | `deepseek` | `DEEPSEEK_API_KEY` | `api.deepseek.com`, `*.deepseek.com` |
| `opencode-go` | `opencode-shared` | `OPENCODE_API_KEY` | `opencode.ai`, `*.opencode.ai` (`Bearer`) |

Notes:
- A stored `sbx secret` binding takes precedence over `.env` values. Remove a binding with `sbx secret rm <service> -f`.
- Inside sandboxes, proxy-managed credentials appear as the `proxy-managed` sentinel; the SBX egress proxy injects the real value.
- When `google` is unbound, `agy` uses OAuth (pairs cleanly with `antigravity-shared-kit`).
- Never commit tokens into workspaces — use `sbx secret` or a git-ignored `.env` with `--env-file`.
