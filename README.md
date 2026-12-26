<div align="center">

# Antigravity SBX Patched

Образы Google Antigravity (`agy`) для Docker Sandboxes с патчем **antigravity-hakimi** и модульными v3-китами в GHCR.

[![Build and Publish](https://github.com/Retr0xCC/antigravity-sbx-patched/actions/workflows/build-and-publish.yml/badge.svg)](https://github.com/Retr0xCC/antigravity-sbx-patched/actions/workflows/build-and-publish.yml)
[![Docker Sandboxes](https://img.shields.io/badge/Docker%20Sandboxes-v3%20Kits-blue.svg)](https://docs.docker.com/ai/sandboxes/)
[![GHCR](https://img.shields.io/badge/Registry-GHCR-24292F?logo=github&logoColor=white)](docs/kits.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[English](docs/en/README.md) • [Быстрый старт](#быстрый-старт) • [Готовые команды](docs/commands.md) • [Документация](docs/README.md) • [Codeberg](https://codeberg.org/Retr0xCC/antigravity-sbx-patched) • [GitHub](https://github.com/Retr0xCC/antigravity-sbx-patched)

</div>

## Зачем

Официальный образ `sbx/antigravity:latest` не содержит region-unlock патча и базового набора переиспользуемых окружений. Этот репозиторий автоматически пересобирает актуальный downstream-образ и публикует совместимые v3-киты в GHCR.

- **Встроенный патч и защита от перезаписи:** `antigravity-hakimi` применяется и проверяется при сборке, бинарник зафиксирован (`chmod 0555`, `AGY_CLI_DISABLE_AUTO_UPDATE=true`).
- **Модульные киты v3:** комбинируйте базовый агент (`antigravity` или `antigravity-local`) с любыми миксинами (`antigravity-shared`, `deep-research`, `rpi-edge-node`, `math-labs`, `affine-mcp`, `media-operator`, `opencode-shared`, `deepseek`).
- **Сетевая изоляция:** по умолчанию открыт публичный интернет (`*`), а локальная сеть (RFC 1918), loopback и метаданные облака заблокированы.
- **Автоматическая публикация:** GitHub Actions проверяет промпты и спецификации китов, отслеживает обновления upstream `sbx/antigravity:latest` и патчера, пересобирает образы и очищает старые теги в GHCR.

## Быстрый старт

Один раз разрешите загрузку китов из GHCR:

```bash
sbx settings set kit.allowedSources '["docker.io/","dhi.io/","ghcr.io/retr0xcc/"]'
```

### Основные команды (без клонирования)

```bash
# 1. Базовый строгий агент (Internet-Only, без доступа к хосту и LAN)
sbx create --name my-project "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project
sbx exec -it my-project agy --dangerously-skip-permissions

# 2. Общая авторизация + локальные сервисы хоста (browse / SearXNG / Crawl4AI / CDP :9222)
sbx create --name research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/antigravity-shared-kit:latest \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest

# 3. Быстрый запуск в текущей папке
sbx run "ghcr.io/retr0xcc/antigravity-kit:latest"
```

### Локальная разработка и сборка

```bash
git clone https://github.com/Retr0xCC/antigravity-sbx-patched.git
cd antigravity-sbx-patched
./ci/build.sh
```

## Основные киты

| Кит (GHCR) | Тип | Назначение |
| :--- | :--- | :--- |
| `antigravity-kit:latest` | workload | Строгий агент `agy` (Internet-Only) |
| `antigravity-local-kit:latest` | workload | `agy` + доступ к `host.docker.internal` и Chromium CDP `:9222` |
| `antigravity-shared-kit:latest` | mixin | Общие Google OAuth, onboarding и `settings.json` |
| `deep-research-kit:latest` | mixin | `browse` MCP relay + SearXNG (`:3000`) + Crawl4AI (`:11235`) + правила `mcp-research.md` |
| `opencode-shared-kit:latest` | mixin | Общие `cli.json` / `usage-limits.jsonc` и секрет `opencode-go` |
| `rpi-edge-node-kit:latest` | mixin | `uv`, `ansible-core`, `ansible-lint`, `yamllint`, `community.general` |
| `math-labs-kit:latest` | mixin | `uv`, `~/.venv` с Jupyter, NumPy, SciPy, Matplotlib, SymPy, Pandas |
| `affine-mcp-kit:latest` | mixin | `affine-mcp-server` для Antigravity и OpenCode |
| `media-operator-kit:latest` | mixin | Контекст и allowlist метаданных для `antigravity-operator` (с образом `:media`) |
| `deepseek-kit:latest` | mixin | Провайдер DeepSeek для OpenCode |

## Документация

| Раздел | Описание |
| :--- | :--- |
| [docs/commands.md](docs/commands.md) | Готовые команды для копирования (`shared`, `deep-research`, `rpi-edge-node`, `math-labs`, OpenCode, Docker, локальные киты) |
| [docs/kits.md](docs/kits.md) | Полный каталог образов, китов и шаблонов `sbxenv.yaml` |
| [docs/network-and-secrets.md](docs/network-and-secrets.md) | Сетевые политики, `init-network.sh`, `sbx secret` (`browse`, `crawl4ai`, `deepseek`, `opencode-go`, `google`) |
| [docs/prompts-and-build.md](docs/prompts-and-build.md) | Markdown-промпты китов (`sync_prompts.py`), проверка `validate_kits.py`, локальная сборка и CI |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Логи запуска, диагностика MCP, `browse`/`crawl4ai` 401, Chromium CDP и DHI |

## Лицензия

[MIT](LICENSE) © 2026 Retr0xCC. Патчинг `agy` CLI основан на [cli117/antigravity-hakimi](https://github.com/cli117/antigravity-hakimi). Независимый проект сообщества, не аффилированный с Google LLC или Docker, Inc.
