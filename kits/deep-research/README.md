# Deep Research Kit (Browse, SearXNG & Crawl4AI MCP)

[English](#english) | [Русский](#русский)

---

<a name="english"></a>
## English

### Overview
This mixin Kit connects coding agents (**Antigravity**, **OpenCode**) inside an SBX sandbox to host browser & web-research services via `host.docker.internal`:

* **Browse (`browse`, PRIMARY)**: Uses `credential@1` (`service: browse`, `proxyManaged: true`) and a local HTTP relay proxy (`~/.local/bin/browse-relay-proxy`) forwarding `127.0.0.1:${BROWSE_RELAY_PORT:-19988}` to `host.docker.internal:${BROWSE_RELAY_PORT:-19988}` via `HTTP_PROXY` so SBX injects the real host `~/.local/share/browse/relay-token` outbound. Preferred over `/browser` (`chrome_devtools`) for live pages, logged-in sessions, UI actions, screenshots, and login/2FA handoffs.
* **SearXNG MCP (`searxng`)**: Streamable HTTP MCP server at `http://host.docker.internal:3000/mcp`; OpenCode v2 registers it with `oauth: false`. Used for search discovery, `web_url_read`, and `reverse_image_search`.
* **Crawl4AI (`crawl4ai`)**: Registered via `~/.local/bin/crawl4ai-mcp-bridge` pointing to `http://host.docker.internal:11235/mcp/sse` with optional `Authorization: Bearer <CRAWL4AI_API_TOKEN>` authentication. Used for heavy/deep clean-Markdown extraction (`md`, `pdf`, `screenshot`). The bridge uses `mcp-remote` and falls back to `npx -y mcp-remote`.
* **Runtimes**: The kit's lifecycle `install` hook ensures Debian `nodejs`/`npm`, `socat`, `curl`, and the `browse` CLI (best effort). `mcp-remote` and `undici` installation is best-effort. The Crawl4AI bridge runs `mcp-remote` with a small undici preload so Node 20's `fetch` honors the SBX HTTP proxy; this is required for proxy-managed credentials.
* **OpenCode v1/v2**: Detected with `opencode --version`. v2 writes `mcp.servers.*` (`oauth:false` for SearXNG, `protocol:"legacy"` for Crawl4AI and Browse, command array, `{env:CRAWL4AI_API_TOKEN}`, `--tools execute` for Browse); v1 keeps the direct `mcp.*` form. Both merges preserve `mcp-gateway`.
* **Network**: runtime allows `"*"` (public Internet) plus the local MCP ports (`3000`, `11235`, `19988`), and denies `*.local`, `*.lan`, `*.home.arpa`, RFC1918, `169.254.0.0/16`, `fc00::/7`, and `fe80::/10` (omitting `*.internal` so `host.docker.internal` works cleanly). SBX deny-wins cannot limit `host.docker.internal` to only 3000/11235/19988 together with `"*"`, so the host gateway is reachable on all ports. Use the MCP gateway or remove `"*"` for strict host-port isolation.

### 1. Expose Host Ports (Localhost-Only)
In your host `docker-compose.yml`, bind the container ports to `127.0.0.1` so the SBX host egress proxy (`host.docker.internal`) can reach them without exposing services to your LAN:

```yaml
  searxng-mcp:
    image: isokoliuk/mcp-searxng:latest
    ports:
      - "127.0.0.1:3000:3000"
    # ...

  crawl4ai:
    image: unclecode/crawl4ai:${CRAWL4AI_VERSION:-latest}
    ports:
      - "127.0.0.1:11235:11235"
    # ...
```

### 2. Launch with `antigravity-local` (or `sbxenv` / `opencode`)
> [!IMPORTANT]
> Docker Sandboxes enforces **Deny-First Precedence**. The default `antigravity` workload kit (`kits/antigravity`) explicitly denies `host.docker.internal` and `*.internal`, which blocks local host services.
> Use **`antigravity-local`** (`ghcr.io/retr0xcc/antigravity-local-kit:latest` or `./kits/antigravity-local`) instead: it allows `"*"` (public Internet) and `host.docker.internal` (including a `127.0.0.1:9222 -> host.docker.internal:9222` bridge and `chrome_devtools` MCP for Chromium CDP `/browser`) while keeping RFC 1918 LAN subnets and cloud metadata blocked.

```bash
# Option A (Recommended for Antigravity): Workload kit with local host service support
sbx run --name deep-research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/my-project \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest

# Or with local repository kits:
sbx run --name deep-research ./kits/antigravity-local /path/to/my-project --kit ./kits/deep-research

# Option B: Declarative workspace (Antigravity patched shell + Deep Research kit)
# (If you previously ran ./ci/init-network.sh without flags, re-run with --allow-host-services)
cp templates/sbxenv-deep-research.yaml /path/to/my-project/sbxenv.yaml
cp templates/.env.example /path/to/my-project/.env
# Set CRAWL4AI_API_TOKEN (if enabled on your Crawl4AI container) in .env
cd /path/to/my-project && sbx env run

# Option C: Direct shell or OpenCode launch
sbx run shell . --template ghcr.io/retr0xcc/antigravity-sbx-patched:latest --kit ./kits/deep-research
sbx run opencode . --kit ./kits/deep-research

# OpenCode with a token from .env (recommended; OpenCode v2 stores {env:CRAWL4AI_API_TOKEN}):
sbx run opencode . --kit ./kits/deep-research --env-file .env

# One-off inline token (avoid leaving it in shell history on shared hosts):
sbx run opencode . --kit ./kits/deep-research -e CRAWL4AI_API_TOKEN=...
```

### 3. Environment Variables & Verification
| Variable | Default | Description |
| :--- | :--- | :--- |
| `SEARXNG_MCP_URL` | `http://host.docker.internal:3000/mcp` | Streamable HTTP endpoint for `mcp-searxng` |
| `CRAWL4AI_URL` | `http://host.docker.internal:11235` | Base URL for Crawl4AI (`/mcp/sse`, `/crawl`, `/md`) |
| `CRAWL4AI_API_TOKEN` | `""` | Bearer token (`CRAWL4AI_SECRET_TOKEN` is also accepted as fallback) |
| `BROWSE_RELAY_PORT` | `19988` | Host `browse` relay port bridged via `browse-relay-proxy` (`0`/`off` disables bridge) |
| `BROWSE_RELAY_TOKEN` | `""` | Prompted & stored in `sbx secret` (`service: browse`, `proxyManaged: true`), or pass host `~/.local/share/browse/relay-token` via `.env`/mount |

> [!NOTE]
> **Token injection.** The kit declares an optional `credential@1` for service `crawl4ai`. If you create a host credential binding (interactive `sbx run`, or `~/.config/sbx/credentials.yaml`), SBX injects `Authorization: Bearer ...` at the proxy for `host.docker.internal:11235` and `localhost:11235`; the sandbox environment then contains the `proxy-managed` sentinel; the bridge forwards it, and a small undici preload forces `mcp-remote` through the SBX HTTP proxy, which replaces the sentinel with the real token. Without a binding, pass `CRAWL4AI_API_TOKEN` via `.env`/`-e` and the bridge forwards it. OpenCode v2 stores `{env:CRAWL4AI_API_TOKEN}` instead of the literal token. If neither is configured, Crawl4AI answers `401` and `crawl4ai` shows as failed, while `searxng` and `mcp-gateway` keep working.

> [!IMPORTANT]
> A stored `crawl4ai` binding (visible in `sbx secret ls`) takes precedence over `CRAWL4AI_API_TOKEN` from `.env`: the proxy replaces the `Authorization` header. The startup log reports `proxy-managed by SBX credential binding`, `configured from environment`, or `not configured`. Remove the binding with `sbx secret rm crawl4ai -f` to use the env-file key. Env values are sanitized for CRLF, whitespace, quotes, a `Bearer ` prefix, and inline comments.

Verify connectivity from inside the sandbox:
```bash
curl -fsS http://host.docker.internal:3000/health
curl -fsS http://host.docker.internal:11235/health
curl -fsS http://host.docker.internal:11235/mcp/schema -H "Authorization: Bearer ${CRAWL4AI_API_TOKEN}"
```

### 4. Built-in Markdown Prompts (`prompts/*.md`)
Custom `.md` guidelines in `kits/deep-research/prompts/` (starting with `prompts/mcp-research.md`) are embedded into `spec.yaml` via `python3 ./ci/sync_prompts.py` and automatically installed at sandbox startup as native agent customizations:
* **Google Antigravity**: `~/.gemini/config/plugins/deep-research/` (`plugin.json` + `rules/AGENTS.md` for always-on prompts, `rules/<name>.md` for conditional rules, `skills/<name>/SKILL.md` for `type: skill`)
* **OpenCode**: `~/.config/opencode/rules/<name>.md` (added to `instructions` in `~/.config/opencode/opencode.json`) and `~/.config/opencode/skills/<name>/SKILL.md`

---

<a name="русский"></a>
## Русский

### Обзор
Данный mixin-кит подключает агентов (**Antigravity**, **OpenCode**) внутри песочницы SBX к хостовым сервисам браузера и веб-исследования через `host.docker.internal`:

* **Browse (`browse`, ПРИОРИТЕТ)**: Использует `credential@1` (`service: browse`, `proxyManaged: true`) и локальный HTTP-прокси `~/.local/bin/browse-relay-proxy`, который пересылает `127.0.0.1:${BROWSE_RELAY_PORT:-19988}` на `host.docker.internal:${BROWSE_RELAY_PORT:-19988}` через `HTTP_PROXY`, чтобы SBX подставлял реальный токен из хостового `~/.local/share/browse/relay-token` наружу. Используется вместо `/browser` (`chrome_devtools`) для живых страниц, залогиненных сессий, UI-действий, скриншотов и handoff на логин/2FA.
* **SearXNG MCP (`searxng`)**: Streamable HTTP MCP-сервер по адресу `http://host.docker.internal:3000/mcp`; OpenCode v2 регистрирует его с `oauth: false`. Поиск, `web_url_read` и `reverse_image_search`.
* **Crawl4AI (`crawl4ai`)**: Регистрируется через локальный stdio-мост `~/.local/bin/crawl4ai-mcp-bridge` к SSE-эндпоинту `http://host.docker.internal:11235/mcp/sse` с передачей `Authorization: Bearer <CRAWL4AI_API_TOKEN>` (если задан токен). Для тяжёлого/глубокого извлечения чистого Markdown (`md`, `pdf`, `screenshot`). Мост использует `mcp-remote` и переходит на `npx -y mcp-remote`, если глобальный бинарник недоступен.
* **Рантаймы**: Lifecycle-хук `install` гарантирует наличие Debian `nodejs`/`npm`, `socat`, `curl` и бинарника `browse` (best-effort). Установка `mcp-remote` и `undici` выполняется best-effort и не роняет startup. Мост Crawl4AI запускает `mcp-remote` с undici-preload для прокси SBX.
* **OpenCode v1/v2**: Определяется через `opencode --version`. v2 пишет `mcp.servers.*` (`oauth:false` для SearXNG, `protocol:"legacy"` для Crawl4AI и Browse, команда массивом, `{env:CRAWL4AI_API_TOKEN}`, `--tools execute` для Browse); v1 сохраняет прямой `mcp.*`. Оба варианта сохраняют `mcp-gateway`.
* **Сеть**: runtime разрешает `"*"` (публичный интернет) и локальные MCP-порты (`3000`, `11235`, `19988`), а также добавляет deny для `*.local`, `*.lan`, `*.home.arpa`, RFC1918, `169.254.0.0/16`, `fc00::/7` и `fe80::/10` (без `*.internal`, чтобы `host.docker.internal` оставался доступен). Из-за deny-wins в SBX нельзя ограничить `host.docker.internal` только портами 3000/11235/19988 вместе с `"*"`, поэтому host gateway доступен на всех портах. Для строгой изоляции используйте MCP gateway или уберите `"*"`.

### 1. Публикация портов в `docker-compose.yml` (только localhost)
В вашем `docker-compose.yml` на хосте пробросьте порты строго на `127.0.0.1` — так прокси песочницы (`host.docker.internal`) сможет к ним обращаться, но сервисы останутся закрытыми для локальной сети:

```yaml
  searxng-mcp:
    image: isokoliuk/mcp-searxng:latest
    ports:
      - "127.0.0.1:3000:3000"
    # ...

  crawl4ai:
    image: unclecode/crawl4ai:${CRAWL4AI_VERSION:-latest}
    ports:
      - "127.0.0.1:11235:11235"
    # ...
```

### 2. Запуск с `antigravity-local` (или `sbxenv` / `opencode`)
> [!IMPORTANT]
> В Docker Sandboxes действует модель **Deny-First Precedence** (запрет имеет приоритет над разрешением). Базовый workload-кит `antigravity` (`kits/antigravity`) жёстко блокирует `host.docker.internal` и `*.internal`.
> Для работы с локальными контейнерами используйте **`antigravity-local`** (`ghcr.io/retr0xcc/antigravity-local-kit:latest` или `./kits/antigravity-local`): он открывает публичный интернет (`"*"`) и доступ к сервисам хоста через `host.docker.internal` (включая мост `127.0.0.1:9222 -> host.docker.internal:9222` и MCP `chrome_devtools` для Chromium CDP `/browser`), сохраняя блокировку LAN-подсетей (RFC 1918) и метаданных облака.

```bash
# Вариант А (рекомендуется для Antigravity): Workload-кит с поддержкой локальных сервисов
sbx run --name deep-research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/my-project \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest

# Или через локальные киты из репозитория:
sbx run --name deep-research ./kits/antigravity-local /path/to/my-project --kit ./kits/deep-research

# Вариант Б: Декларативный шаблон (пропатченный agy + Deep Research кит)
# (Если ранее запускали ./ci/init-network.sh без флагов — выполните ./ci/init-network.sh --allow-host-services)
cp templates/sbxenv-deep-research.yaml /path/to/my-project/sbxenv.yaml
cp templates/.env.example /path/to/my-project/.env
# Укажите CRAWL4AI_API_TOKEN (если включен на контейнере Crawl4AI) в .env
cd /path/to/my-project && sbx env run

# Вариант В: Быстрый запуск через shell или OpenCode
sbx run shell . --template ghcr.io/retr0xcc/antigravity-sbx-patched:latest --kit ./kits/deep-research
sbx run opencode . --kit ./kits/deep-research

# OpenCode с токеном из .env (рекомендуется; OpenCode v2 пишет {env:CRAWL4AI_API_TOKEN}):
sbx run opencode . --kit ./kits/deep-research --env-file .env

# Одноразовый токен в командной строке (не оставляйте его в истории shell на общих хостах):
sbx run opencode . --kit ./kits/deep-research -e CRAWL4AI_API_TOKEN=...
```

### 3. Переменные окружения и проверка
| Переменная | По умолчанию | Описание |
| :--- | :--- | :--- |
| `SEARXNG_MCP_URL` | `http://host.docker.internal:3000/mcp` | Streamable HTTP эндпоинт `mcp-searxng` |
| `CRAWL4AI_URL` | `http://host.docker.internal:11235` | Базовый URL Crawl4AI (`/mcp/sse`, `/crawl`, `/md`) |
| `CRAWL4AI_API_TOKEN` | `""` | Bearer-токен (также поддерживается `CRAWL4AI_SECRET_TOKEN`) |
| `BROWSE_RELAY_PORT` | `19988` | Порт хостового relay `browse` для `browse-relay-proxy` (`0`/`off` выключает мост) |
| `BROWSE_RELAY_TOKEN` | `""` | Запрашивается и сохраняется в `sbx secret` (`service: browse`, `proxyManaged: true`), либо передаётся через `.env`/mount из `~/.local/share/browse/relay-token` |

> [!NOTE]
> **Инъекция токена.** Кит объявляет опциональный `credential@1` для сервиса `crawl4ai`. Если создать host credential binding (интерактивный `sbx run` или `~/.config/sbx/credentials.yaml`), SBX инжектирует `Authorization: Bearer ...` на прокси для `host.docker.internal:11235` и `localhost:11235`; в окружении песочницы появляется sentinel `proxy-managed`; мост пересылает его, а небольшой undici-preload заставляет `mcp-remote` использовать HTTP-прокси SBX, который заменяет sentinel реальным токеном. Без binding передайте `CRAWL4AI_API_TOKEN` через `.env`/`-e` — мост перешлёт его сам. OpenCode v2 хранит `{env:CRAWL4AI_API_TOKEN}` вместо литерального токена. Если не настроен ни один вариант, Crawl4AI отвечает `401`, `crawl4ai` показывается как failed, а `searxng` и `mcp-gateway` продолжают работать.

> [!IMPORTANT]
> Сохранённый binding `crawl4ai` (виден в `sbx secret ls`) имеет приоритет над `CRAWL4AI_API_TOKEN` из `.env`: прокси подменяет `Authorization`. Startup-лог пишет `proxy-managed by SBX credential binding`, `configured from environment` или `not configured`. Удалите binding через `sbx secret rm crawl4ai -f`, чтобы использовать ключ из env-файла. Значения из `.env` очищаются от CRLF, пробелов, кавычек, префикса `Bearer ` и inline-комментариев.

Проверка связи изнутри песочницы:
```bash
curl -fsS http://host.docker.internal:3000/health
curl -fsS http://host.docker.internal:11235/health
curl -fsS http://host.docker.internal:11235/mcp/schema -H "Authorization: Bearer ${CRAWL4AI_API_TOKEN}"
```

### 4. Встроенные Markdown-промпты (`prompts/*.md`)
Кастомные `.md`-инструкции в `kits/deep-research/prompts/` (первая — `prompts/mcp-research.md`) синхронизируются в `spec.yaml` через `python3 ./ci/sync_prompts.py` и при старте песочницы автоматически устанавливаются нативно для каждого агента:
* **Google Antigravity**: плагин `~/.gemini/config/plugins/deep-research/` (`plugin.json` + `rules/AGENTS.md` для постоянных промптов, `rules/<name>.md` для условных правил, `skills/<name>/SKILL.md` для `type: skill`)
* **OpenCode**: `~/.config/opencode/rules/<name>.md` (подключается в `instructions` в `~/.config/opencode/opencode.json`) и `~/.config/opencode/skills/<name>/SKILL.md`
