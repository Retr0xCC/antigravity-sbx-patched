**Русский** | [English](en/kits.md)

# Каталог образов, китов и шаблонов

Все киты используют **Docker Sandbox Kit Specification v3** (`# syntax=docker/sandbox-kit:3`) и свободно комбинируются друг с другом.

## Контейнерные образы (GHCR)

- `ghcr.io/retr0xcc/antigravity-sbx-patched:latest` — базовый образ на основе `docker.io/sbx/antigravity:latest` (Debian 13 trixie DHI, установлен `python3`, применён `antigravity-hakimi`).
- `ghcr.io/retr0xcc/antigravity-sbx-patched:media` / `:media-latest` — расширенный образ с `ffmpeg`, `mkvtoolnix`, `mediainfo` и `jq`.

## Workload-киты (основной агент)

| Кит | GHCR | Описание |
| :--- | :--- | :--- |
| `antigravity` | `ghcr.io/retr0xcc/antigravity-kit:latest` | `agy` с моделью Internet-Only Isolation: открыт публичный интернет (`*`), заблокированы `localhost`, `host.docker.internal`, RFC 1918 LAN и метаданные облака. |
| `antigravity-local` | `ghcr.io/retr0xcc/antigravity-local-kit:latest` | `agy` с доступом к `host.docker.internal` (LAN и метаданные остаются закрыты), мостом `127.0.0.1:9222 -> host.docker.internal:9222` и MCP `chrome_devtools` для `/browser` (настройка через `CHROMIUM_CDP_PORT`). |

## Mixin-киты (`--kit`)

| Кит | GHCR | Описание |
| :--- | :--- | :--- |
| `antigravity-shared` | `ghcr.io/retr0xcc/antigravity-shared-kit:latest` | Общие Google OAuth, `onboarding.json`, `nux_state.json`, `jetski_state.pbtxt`, `settings.json` (кроме `modelProvider`) и `~/.config/antigravity` через `host-mount@1`. Диалоги (`conversations/`), `brain/`, `mcp_config.json` и `plugins/` изолированы. |
| `opencode-shared` | `ghcr.io/retr0xcc/opencode-shared-kit:latest` | Общие `cli.json` (включая плагин `@mynameistito/opencode-usage-limits`) и `usage-limits.jsonc` через `host-mount@1`, плюс опциональный секрет `opencode-go` (`OPENCODE_API_KEY`). |
| `deep-research` | `ghcr.io/retr0xcc/deep-research-kit:latest` | Регистрирует `browse` MCP (реальный браузер через relay `:19988`), SearXNG (`:3000/mcp`) и Crawl4AI (`:11235/mcp/sse` через `crawl4ai-mcp-bridge`) для Antigravity и OpenCode v1/v2, а также ставит правила `mcp-research.md`. |
| `rpi-edge-node` | `ghcr.io/retr0xcc/rpi-edge-node-kit:latest` | Ставит `uv` (в `/usr/local/bin` через `UV_UNMANAGED_INSTALL`), затем `ansible-core`, `ansible-lint`, `yamllint` и коллекцию `community.general`; задаёт fallback `SSL_CERT_FILE` для DHI. |
| `math-labs` | `ghcr.io/retr0xcc/math-labs-kit:latest` | Ставит `uv` и разворачивает `~/.venv` с `jupyterlab`, `notebook`, `numpy`, `scipy`, `matplotlib`, `pandas`, `sympy`, `ipykernel` и ядром Jupyter `math-labs`. |
| `affine-mcp` | `ghcr.io/retr0xcc/affine-mcp-kit:latest` | Ставит `affine-mcp-server` (и `nodejs`/`npm` на DHI) и регистрирует MCP `affine` для Antigravity и OpenCode v1/v2. |
| `media-operator` | `ghcr.io/retr0xcc/media-operator-kit:latest` | Контекст классификатора Jellyfin/Plex и allowlist доменов метаданных (IMDb, TMDb, TheTVDB, Wikipedia, OpenLibrary, MusicBrainz). Используется с образом `:media`. |
| `deepseek` | `ghcr.io/retr0xcc/deepseek-kit:latest` | Включает провайдер DeepSeek (`api.deepseek.com`) для OpenCode v1/v2 без записи ключа в JSON-конфиги. |

## Декларативные шаблоны (`templates/sbxenv-*.yaml`)

Не копируйте `sbxenv.yaml` в корень `antigravity-sbx-patched` — размещайте его в каталоге рабочего проекта:

```bash
cp templates/sbxenv-math.yaml /path/to/my-project/sbxenv.yaml
cp templates/.env.example /path/to/my-project/.env
cd /path/to/my-project
sbx env run
```

Доступные шаблоны: `sbxenv.yaml`, `sbxenv-opencode.yaml`, `sbxenv-deep-research.yaml`, `sbxenv-math.yaml`, `sbxenv-edge.yaml`, `sbxenv-affine.yaml`, `sbxenv-media.yaml`.
