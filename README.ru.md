[English](README.en.md) | **Русский**

# Antigravity SBX Patched

> Готовый образ **Google Antigravity** с предварительно интегрированным eligibility-патчем **QNIX**, собранный на базе официального upstream-образа `sbx/antigravity-image:latest`.

[![Docker Sandboxes](https://img.shields.io/badge/Docker%20Sandboxes-Supported-blue.svg)](https://docs.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Codeberg](https://img.shields.io/badge/Codeberg-Main_Repo-2185D0?logo=codeberg&logoColor=white)](https://codeberg.org/Retr0xCC/antigravity-sbx-patched)
[![GitHub](https://img.shields.io/badge/GitHub-Mirror-181717?logo=github&logoColor=white)](https://github.com/Retr0xCC/antigravity-sbx-patched)

---

## ЧАСТЬ 1. Образ и сборка

### 1.1. Особенности сборки и образа

* **Встроенный QNIX Patch**: патч ([QNIX-Dev/eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher)) применен и валидирован на этапе сборки (`manager.py status cli -> status: patched`).
* **Блокировка автообновлений и стабильный тег `1.5.28`**: бинарник `/home/agent/.local/bin/agy` зафиксирован (`chmod 0555`), установлена переменная `AGY_CLI_DISABLE_AUTO_UPDATE=true`. Наряду с `:latest` публикуется закреплённый стабильный вариант `:1.5.28` (`MAX_AGY_VERSION=1.5.28`).

> [!IMPORTANT]
> ⚠️ **Сетевые политики и изоляция**: в песочницах используется модель **Internet-Only Isolation** — агенту разрешен полный исходящий доступ в публичный Интернет (установка пакетов, внешний трафик, git), но строго заблокирован доступ к хосту (`localhost`), локальной сети (LAN) и метаданным облачных платформ. Подробное описание стратегии и правил см. в [разделе 2.4. Сетевая политика: доступ в Интернет без локальной сети](#24-сетевая-политика-доступ-в-интернет-без-локальной-сети-internet-only-isolation).

---

### 1.2. Быстрый запуск

Артефакты автоматически публикуются в **GitHub Packages (GHCR)**:

* **Контейнерные образы**:
  - `ghcr.io/retr0xcc/antigravity-sbx-patched:latest` — актуальный базовый образ (на базе `sbx/antigravity-image:latest`)
  - `ghcr.io/retr0xcc/antigravity-sbx-patched:1.5.28` — закреплённый стабильный образ с CLI `1.5.28`
  - `ghcr.io/retr0xcc/antigravity-sbx-patched:media` / `:media-latest` — медиа-вариант актуального образа (`ffmpeg`, `mkvtoolnix`, `mediainfo`, `jq`)
  - `ghcr.io/retr0xcc/antigravity-sbx-patched:1.5.28-media` — медиа-вариант стабильного образа `1.5.28`
* **Sandbox Kits (OCI-артефакты)**:
  - `ghcr.io/retr0xcc/antigravity-kit:latest` (и `:1.5.28`) — базовый workload-кит (строгий Internet-Only)
  - `ghcr.io/retr0xcc/antigravity-local-kit:latest` (и `:1.5.28`) — workload-кит с доступом к локальным сервисам хоста (`host.docker.internal`, Chromium CDP `:9222` + `chrome_devtools` MCP для `/browser`)
  - `ghcr.io/retr0xcc/deep-research-kit:latest` — миксин локального веб-поиска и скрейпинга (SearXNG + Crawl4AI)
  - Также доступны миксины `math-labs-kit`, `rpi-edge-node-kit`, `affine-mcp-kit`, `media-operator-kit`, `deepseek-kit`.

#### В Docker Sandboxes (SBX)

##### Вариант А. Опубликованные команды (GHCR, без клонирования репозитория)
Downstream-киты опубликованы в GHCR и автоматически ссылаются на пропатченный образ `antigravity-sbx-patched`.

> **Важно**: По умолчанию Docker Sandboxes разрешает загрузку китов только из `docker.io/` и `dhi.io/`. Чтобы разрешить скачивание китов из GHCR, выполните на хосте один раз:
> ```bash
> sbx settings set kit.allowedSources '["docker.io/","dhi.io/","ghcr.io/retr0xcc/"]'
> ```

```bash
# Базовый строгий агент (без доступа к хосту и LAN)
sbx create --name my-sandbox "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/my-project
sbx start -a my-sandbox

# Быстрый запуск на лету в текущей папке
sbx run "ghcr.io/retr0xcc/antigravity-kit:latest"

# Агент с доступом к локальным сервисам хоста (Chromium /browser :9222 + deep-research)
sbx create --name deep-research "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/my-project \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest
sbx start -a deep-research
```

##### Вариант Б. Локальные команды (из клонированного репозитория)
Используйте этот вариант, если правите `spec.yaml` локально и хотите тестировать изменения без публикации в GHCR:
```bash
# Базовый строгий агент из локального каталога
sbx run ./kits/antigravity
sbx create --name my-sandbox ./kits/antigravity /path/to/my-project

# Локальный antigravity-local + deep-research (Chromium :9222 + SearXNG :3000 + Crawl4AI :11235)
sbx create --name deep-research ./kits/antigravity-local /path/to/my-project \
  --kit ./kits/deep-research

# То же через обёртку (автоматически подхватывает .env и выбирает antigravity-local)
./ci/create-sandbox.sh --local --name deep-research --kit deep-research /path/to/my-project --start
```

#### В обычном Docker
```bash
docker run -it --rm \
  -v "$(pwd):/home/agent/workspace" \
  -w /home/agent/workspace \
  ghcr.io/retr0xcc/antigravity-sbx-patched:latest bash
```

---

### 1.3. Самостоятельная сборка

Сборка происходит downstream из `sbx/antigravity-image:latest` (и отдельно для стабильного тега `:1.5.28` из `20261211-6ebceacf01903b57db212148dc476e460d6dccf0` с проверкой `MAX_AGY_VERSION=1.5.28`) со строгой проверкой статуса патча (сборка завершится с ошибкой, если патч не применился):

```bash
# Через сборочный скрипт (собирает базовый образ и media-версию)
./ci/build.sh

# Или напрямую через docker build
docker build -t antigravity-sbx-patched:latest -f ci/Dockerfile .
docker build -t antigravity-sbx-patched:media -f kits/media-operator/Dockerfile kits/media-operator
```

* **GitHub Actions**: [.github/workflows/build-and-publish.yml](.github/workflows/build-and-publish.yml) собирает образ и публикует его в GHCR.

---

## ЧАСТЬ 2. Шаблоны

Предусмотрено два варианта запуска:

1. **Kit** — запуск через `sbx run ./kits/antigravity` (или через опубликованный кит `ghcr.io/retr0xcc/antigravity-kit:latest`). Использует спецификацию `kits/antigravity/spec.yaml`, обеспечивая:
   * Нативную сетевую изоляцию: полный доступ в публичный Интернет (`*`) для инструментов/зависимостей при строгой блокировке локальной сети (RFC 1918, `169.254.0.0/16`, `localhost`, `*.local`).
   * Проброс учетных данных (`GEMINI_API_KEY`) через защищенный proxyManaged с инъекцией заголовка `x-goog-api-key`.
   * Startup-хуки (автоконфигурация `settings.json` и регистрация MCP Gateway).
   * Точку входа: запуск `agy --dangerously-skip-permissions`.

2. **Env** — запуск через `sbx env run` с использованием `sbxenv.yaml`. Использует встроенный агент `agent: shell` и образ контейнера. Подходит для интерактивной командной строки с ручным управлением сессией `agy`.

```text
antigravity-sbx-patched/
├── templates/                   # Декларативные шаблоны окружений (sbxenv)
│   ├── sbxenv.yaml              # Базовый шаблон (agent: shell)
│   ├── sbxenv-opencode.yaml     # OpenCode + AFFiNE MCP + Deep Research + DeepSeek (agent: opencode)
│   ├── sbxenv-math.yaml         # Python, Jupyter, NumPy, SymPy, Pandas
│   ├── sbxenv-edge.yaml         # Ansible, Go, линтеры
│   ├── sbxenv-affine.yaml       # Node.js 22 LTS, AFFiNE MCP Server
│   ├── sbxenv-media.yaml        # Мультимедиа-библиотеки, Jellyfin/Plex планировщик
│   ├── sbxenv-deep-research.yaml # Локальный SearXNG MCP (:3000) и Crawl4AI (:11235)
│   └── .env.example             # Переменные окружения (GEMINI_API_KEY, OPENAI_API_KEY и др.)
└── kits/                        # Модульные SBX Kits (spec.yaml)
    ├── antigravity/             # Базовый строгий агент Antigravity (kind: workload, v3)
    ├── antigravity-local/       # Агент Antigravity с доступом к сервисам хоста и /browser CDP :9222 (kind: workload, v3)
    ├── math-labs/               # Научные вычисления (kind: mixin, v3)
    ├── rpi-edge-node/           # Edge-автоматизация (kind: mixin, v3)
    ├── affine-mcp/              # MCP-сервер AFFiNE (kind: mixin, v3)
    ├── media-operator/          # Медиа-пайплайн и классификатор (kind: mixin, v3)
    ├── deep-research/           # Локальный веб-поиск SearXNG + скрейпинг Crawl4AI (kind: mixin, v3)
    └── deepseek/                # Провайдер DeepSeek для OpenCode (kind: mixin, v3)
```

### 2.1. Описание китов (Kits Catalog)

#### Workload-киты (основной агент и точка входа)
* **`antigravity`** ([kits/antigravity](kits/antigravity/spec.yaml)) — базовый агент `agy` с патчем QNIX и моделью **Internet-Only Isolation**: открыт весь публичный интернет (`*`), а `localhost`, `host.docker.internal`, RFC 1918 LAN и метаданные облака строго заблокированы. Автоматически настраивает `GEMINI_API_KEY` (proxy-managed) и `mcp-gateway`.
* **`antigravity-local`** ([kits/antigravity-local](kits/antigravity-local/spec.yaml)) — агент `agy` с доступом к локальным сервисам хоста: открыт публичный интернет (`*`) и `host.docker.internal`, при этом LAN (RFC 1918) и облачные метаданные остаются заблокированы. Дополнительно поднимает мост `127.0.0.1:9222 -> host.docker.internal:9222` и регистрирует MCP-сервер `chrome_devtools` (`chrome-devtools-mcp --browser-url=http://127.0.0.1:9222`) для встроенной команды `/browser` (порт настраивается через `CHROMIUM_CDP_PORT`).

#### Mixin-киты (подключаются через `--kit` или `sbxenv.yaml`)
* **`deep-research`** ([kits/deep-research](kits/deep-research/spec.yaml)) — подключает локальные контейнеры **SearXNG MCP** (`http://host.docker.internal:3000/mcp`) и **Crawl4AI** (`http://host.docker.internal:11235/mcp/sse` через stdio-мост `crawl4ai-mcp-bridge` с поддержкой `CRAWL4AI_API_TOKEN` и `sbx secret`), а также устанавливает инструкции `mcp-research.md` для Antigravity, OpenCode и Claude Code. Рекомендуется использовать в паре с `antigravity-local` (или `opencode` / `shell`).
* **`math-labs`** ([kits/math-labs](kits/math-labs/spec.yaml)) — разворачивает Python-окружение в `~/.venv` с `jupyterlab`, `notebook`, `numpy`, `scipy`, `matplotlib`, `pandas`, `sympy`, `ipykernel` и ядром Jupyter.
* **`rpi-edge-node`** ([kits/rpi-edge-node](kits/rpi-edge-node/spec.yaml)) — устанавливает стек edge-автоматизации (`ansible-core`, `ansible-lint`, `yamllint`, коллекцию `community.general`) и открывает доступ к `galaxy.ansible.com`, `pypi.org`, `proxy.golang.org`.
* **`affine-mcp`** ([kits/affine-mcp](kits/affine-mcp/spec.yaml)) — устанавливает `affine-mcp-server` и регистрирует MCP-сервер `affine` для Antigravity и OpenCode.
* **`media-operator`** ([kits/media-operator](kits/media-operator/spec.yaml)) — подключает контекст классификатора медиабиблиотек (Jellyfin/Plex) и открывает домены метаданных (IMDb, TMDb, TheTVDB, Wikipedia, OpenLibrary, MusicBrainz); работает в связке с вариантом образа `:media` (`ffmpeg`, `mkvtoolnix`, `mediainfo`, `jq`).
* **`deepseek`** ([kits/deepseek](kits/deepseek/spec.yaml)) — включает провайдер DeepSeek в OpenCode (`api.deepseek.com`) с передачей `DEEPSEEK_API_KEY` через `.env` или `sbx secret` (без сохранения ключа в JSON-конфигах).

### 2.2. Использование шаблонов (`sbxenv.yaml`)

> [!WARNING]
> **Не копируйте `sbxenv.yaml` в корень репозитория `antigravity-sbx-patched`!**
> Размещение `sbxenv.yaml` в корне репозитория засоряет рабочее дерево Git и привязывает состояние окружения SBX (`.sbx/`) к исходникам тулкита. Шаблоны предназначены для копирования в директории ваших целевых рабочих проектов.

Шаблоны используют `agent: shell`, поскольку `antigravity` является модульным китом, а не зарегистрированным системным агентом SBX. При запуске через `sbx env run` открывается интерактивная оболочка, в которой доступен пропатченный бинарник `agy`.

```bash
# 1. Скопируйте шаблон в корень вашего рабочего проекта
cp templates/sbxenv-math.yaml /path/to/my-project/sbxenv.yaml
cp templates/.env.example /path/to/my-project/.env
cd /path/to/my-project

# 2. Настройте GEMINI_API_KEY в файле .env (если требуется)

# 3. Запуск песочницы (все образы и киты автоматически подтягиваются из GHCR)
sbx env run
```

По умолчанию в шаблонах подключены опубликованные киты (`ghcr.io/retr0xcc/...-kit:latest`). При необходимости использовать локальную копию кита укажите путь:
```yaml
kits:
  - ./kits/math-labs
```

### 2.3. Подключение Kits на лету (Published vs Local)

Все киты в репозитории стандартизированы на **Docker Sandbox Kit Specification v3** (`# syntax=docker/sandbox-kit:3`), что гарантирует полную совместимость композиций в SBX без ошибок несовместимости версий (`cannot mix v3 kits with v1/v2 kits`).

#### А. Опубликованные команды (через GHCR, без локального репозитория)

```bash
# Antigravity (строгий) + AFFiNE MCP:
sbx create --name merge "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# Antigravity (локальные сервисы + /browser CDP :9222) + Deep Research (SearXNG/Crawl4AI):
sbx create --name deep-research \
  --env-file /path/to/project/.env \
  "ghcr.io/retr0xcc/antigravity-local-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/deep-research-kit:latest

# Подключение нескольких миксинов одновременно:
sbx create --name full-stack "ghcr.io/retr0xcc/antigravity-kit:latest" /path/to/project \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# Shell-агент с пропатченным образом и миксин-китом:
sbx run shell . --template ghcr.io/retr0xcc/antigravity-sbx-patched:latest \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest

# OpenCode + AFFiNE MCP / Math Labs:
sbx run opencode . \
  --kit ghcr.io/retr0xcc/math-labs-kit:latest \
  --kit ghcr.io/retr0xcc/affine-mcp-kit:latest

# OpenCode + Deep Research (SearXNG/Crawl4AI):
sbx run opencode . --kit ghcr.io/retr0xcc/deep-research-kit:latest --env-file .env

# OpenCode + DeepSeek provider (ключ из .env):
sbx run opencode . --kit ghcr.io/retr0xcc/deepseek-kit:latest --env-file .env
```

#### Б. Локальные команды (из клонированного репозитория)

```bash
# Через локальные пути ./kits/... без скачивания из GHCR:
sbx create --name deep-research \
  --env-file ./.env \
  ./kits/antigravity-local /path/to/project \
  --kit ./kits/deep-research

# Через обёртку ci/create-sandbox.sh с флагом --local (автоматически подхватывает ./.env
# и выбирает antigravity-local для deep-research или opencode для deepseek):
./ci/create-sandbox.sh --local --name deep-research --kit deep-research /path/to/project --start

# Локальный запуск OpenCode с несколькими миксинами:
./ci/create-sandbox.sh --local --agent opencode --kit deep-research --kit deepseek /path/to/project --start

# Одноразовая передача токена Crawl4AI через -e (не оставляйте токен в истории shell):
sbx run opencode . --kit ./kits/deep-research \
  -e CRAWL4AI_API_TOKEN=... \
  -e SEARXNG_MCP_URL=http://host.docker.internal:3000/mcp
```

> [!NOTE]
> Кит определяет схему OpenCode по `opencode --version`: для v2 пишется `mcp.servers.<name>` (`oauth:false` для `searxng`, `protocol:"legacy"` для `crawl4ai`, команда массивом и `{env:CRAWL4AI_API_TOKEN}` вместо литерального токена); для v1 сохраняется прямой `mcp.<name>`. Существующий `mcp-gateway` и прочие ключи не перезаписываются.

### 2.4. Сетевая политика: доступ в Интернет без локальной сети (Internet-Only Isolation)

Изолированным AI-агентам необходим доступ в публичный интернет (установка зависимостей `npm`, `pip`, `apt`, `cargo`, обращение к внешним API, git), при этом доступ к локальной сети хоста (`localhost`, LAN) и метаданным облака строго блокируется в целях безопасности.

В Docker Sandboxes реализована нативная модель сетевых политик с приоритетом запрета (**Deny-First Precedence**):
1. **При запуске через Kit (`kits/antigravity/spec.yaml`)**:
   Политика `com.docker.sandbox/network-policy@1` уже встроена в спецификацию:
   * `runtime.allow: ["*"]` — разрешает исходящий трафик во весь публичный интернет.
   * `runtime.deny` — блокирует доступ к локальному хосту, LAN и метаданным:
     - `localhost`, `host.docker.internal`, `*.local`, `*.internal`, `*.lan`, `*.home.arpa`
     - Приватные подсети IPv4 RFC 1918: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`
     - Loopback и облачные метаданные (AWS/GCP/Azure): `127.0.0.0/8`, `169.254.0.0/16`
     - Локальные адреса IPv6: `::1`, `fc00::/7`, `fe80::/10`

2. **При запуске через `sbx env` или отдельную песочницу (Host-level)**:
   Для настройки хостовой политики SBX воспользуйтесь скриптом инициализации [ci/init-network.sh](ci/init-network.sh):
   ```bash
   # Инициализация глобальной политики для всех песочниц на хосте:
   ./ci/init-network.sh

   # Или применение политики к конкретной песочнице:
   ./ci/init-network.sh --sandbox my-sandbox

   # Разрешить локальный доступ к host.docker.internal (:3000/:11235 для deep-research и :9222 для Chromium CDP), сохранив блокировку LAN/метаданных:
   ./ci/init-network.sh --allow-host-services

   # Проверка активных правил:
   ./ci/init-network.sh --status
   ```

   Либо напрямую через CLI `sbx`:
   ```bash
   sbx policy init allow-all
   sbx policy deny network localhost,*.local,*.internal,*.lan,*.home.arpa,host.docker.internal,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,127.0.0.0/8,169.254.0.0/16
   ```

> [!NOTE]
> Миксин `deep-research` (и `antigravity-local`) добавляет `"*"` в runtime allow, поэтому доступен весь публичный интернет, а не только отдельные AI/package-хосты. Одновременно он добавляет deny для `*.local`, `*.lan`, `*.home.arpa`, RFC1918 (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), `169.254.0.0/16`, `fc00::/7` и `fe80::/10`: LAN и cloud metadata остаются заблокированными. Из-за семантики SBX «deny wins» нельзя одновременно разрешить `"*"` и оставить `host.docker.internal` только на портах 3000/11235/9222, поэтому host gateway доступен на всех портах. Для строгой изоляции host-портов используйте MCP gateway или уберите `"*"` из политики. Install-фаза по-прежнему временно открывает зеркала Debian/DHI и npm для установки Node.js/npm и MCP-пакетов.

> [!IMPORTANT]
> Если вы уже применяли глобальную политику `./ci/init-network.sh` без `--allow-host-services`, она может содержать deny для `host.docker.internal`/`localhost` и перекрыть доступ к локальным MCP. В этом случае используйте `./ci/init-network.sh --allow-host-services` или удалите соответствующие deny-правила.

### 2.5. Кастомные Markdown-промпты китов (`kits/<kit>/prompts/*.md`)

Любой кит может содержать кастомные инструкции в формате `.md` внутри директории `kits/<kit>/prompts/*.md` (например, `kits/deep-research/prompts/mcp-research.md`).

При создании песочницы с таким китом они автоматически устанавливаются нативным образом для каждого поддерживаемого агента:
* **Google Antigravity (`agy`)**: плагин `~/.gemini/config/plugins/<kit>/` (`plugin.json` + `rules/AGENTS.md` для `always_on` без лишнего frontmatter; опциональный YAML frontmatter поддерживает `trigger: model_decision | glob | manual`, `description`, `globs`, а также `type: skill` -> `skills/<name>/SKILL.md`)
* **OpenCode (`opencode`)**: `~/.config/opencode/rules/<name>.md` с регистрацией пути в массиве `instructions` файла `~/.config/opencode/opencode.json` (и `~/.config/opencode/skills/<name>/SKILL.md` для `type: skill`)
* **Claude Code (`claude`)**: `~/.claude/rules/<name>.md` (поддерживает опциональный `paths:` frontmatter) и `~/.claude/skills/<name>/SKILL.md` для `type: skill`

После добавления или изменения `.md`-файла в `kits/<kit>/prompts/` синхронизируйте `spec.yaml` (и `setup.sh`):
```bash
python3 ./ci/sync_prompts.py
# Проверка без изменений (используется в CI и ci/build.sh):
python3 ./ci/sync_prompts.py --check
```

### 2.6. Диагностика китов и MCP

Startup-хуки выполняются при каждом старте контейнера, их вывод дописывается в лог:

```bash
sbx exec <sandbox> cat /var/log/sbx-kit-startup.log
# Если хук писал вне $HOME — от root:
sbx exec -u root <sandbox> cat /var/log/sbx-kit-startup.log
```

Хук `deep-research` идемпотентен и повторяется без `su`/sudo от пользователя песочницы. Диспетчер сам оборачивает команду в `su`, поэтому для повторного запуска готового хука удобнее root:

```bash
# Повторный запуск сгенерированного startup-хука:
sbx exec -u root <sandbox> /etc/durable-startup.d/002-startup-deep-research/000-cmd.sh

# Либо ручной helper от пользователя agent (без su):
sbx cp ./kits/deep-research/setup.sh <sandbox>:/tmp/setup.sh
sbx exec <sandbox> bash /tmp/setup.sh
```

Повторные запуски не дублируют записи: JSON-конфиги сливаются идемпотентно, `mcp-gateway` и посторонние ключи сохраняются.

Проверка MCP изнутри песочницы:

```bash
# OpenCode: после старта/рестарта сервису нужно несколько секунд
opencode mcp list
opencode debug config | jq '.mcp'   # resolved v2 config (токены редактируются)
# В TUI: /mcps

# Прямая проверка связи
curl -fsS http://127.0.0.1:9222/json/version   # Chromium CDP (через мост antigravity-local)
curl -fsS http://host.docker.internal:3000/health
curl -fsS http://host.docker.internal:11235/health
curl -fsS http://host.docker.internal:11235/mcp/schema \
  -H "Authorization: Bearer ${CRAWL4AI_API_TOKEN}"
```

> [!NOTE]
> В OpenCode 2.4.x команда `opencode mcp list` может показать `No MCP servers configured` сразу после `opencode service restart` или в первые секунды загрузки, пока фоновый сервис не загрузил конфиг. Подождите несколько секунд и повторите; также помогает `/mcps` в TUI. Если список остаётся пустым, проверьте, что `opencode debug config` содержит `mcp.servers.searxng` и `mcp.servers.crawl4ai`.

**Chromium CDP (`9222`) и `/browser` в `antigravity-local`.**
1. На хосте запустите Chromium с remote debugging (флаг `--user-data-dir` обязателен на современных версиях):
   ```bash
   chromium --remote-debugging-port=9222 --user-data-dir="$HOME/.gemini/antigravity-browser-profile"
   ```
2. Внутри песочницы `antigravity-local` автоматически поднимает мост `127.0.0.1:9222 -> host.docker.internal:9222` и регистрирует MCP-сервер `chrome_devtools` (`chrome-devtools-mcp --browser-url=http://127.0.0.1:9222`) в `~/.gemini/config/mcp_config.json`, чтобы работала встроенная команда `/browser`. Порт можно переопределить через `CHROMIUM_CDP_PORT` (или отключить значением `0`).

**Токен Crawl4AI.** Есть два варианта:
1. `CRAWL4AI_API_TOKEN` в `.env` (или `-e`/`--env-file`) — простой путь; для OpenCode v2 в конфиг пишется `{env:CRAWL4AI_API_TOKEN}`, литеральный токен остаётся только в окружении.
2. Host credential binding: кит объявляет опциональный `credential@1` для сервиса `crawl4ai` и инжектирует `Authorization: Bearer ...` на прокси для `host.docker.internal:11235` и `localhost:11235`. При неинтерактивном `sbx run --no-input` SBX печатает note, что binding не создан; запустите `sbx run` интерактивно один раз (или отредактируйте `~/.config/sbx/credentials.yaml`). При инъекции в песочнице виден sentinel `proxy-managed`; мост пересылает его, а небольшой undici-preload заставляет `mcp-remote` использовать HTTP-прокси SBX, который заменяет sentinel реальным токеном. Если не настроен ни один вариант, Crawl4AI отвечает `401`, `crawl4ai` показывается как failed, а `searxng` и `mcp-gateway` продолжают работать.

> [!IMPORTANT]
> Если `sbx secret ls` показывает сервис `crawl4ai`, сохранённый binding имеет приоритет над `CRAWL4AI_API_TOKEN` из `.env`: прокси подменяет заголовок `Authorization`. Startup-лог пишет источник токена: `proxy-managed by SBX credential binding`, `configured from environment` или `not configured`. Чтобы использовать ключ из env-файла, удалите binding командой `sbx secret rm crawl4ai -f` (необратимо) или обновите его. Значения из `.env` очищаются от CRLF, пробелов, кавычек, префикса `Bearer ` и inline-комментариев (`# ...`).

**DeepSeek provider.** Кит `kits/deepseek` включает встроенный провайдер OpenCode. Достаточно указать ключ в `.env`:

```bash
sbx run opencode . \
  --kit ghcr.io/retr0xcc/deepseek-kit:latest \
  --env-file .env
```

```dotenv
DEEPSEEK_API_KEY=...
# Опционально: модель OpenCode по умолчанию.
DEEPSEEK_MODEL=deepseek/deepseek-flash
```

Проверка после старта (фоновому сервису OpenCode нужно несколько секунд):

```bash
opencode auth list | grep -i deepseek
opencode models | grep '^deepseek/'
```

Кит пишет `providers.deepseek` (v2) или `provider.deepseek` (v1) без литерального ключа. Для интерактивного ввода ключа кит объявляет опциональный `credential@1` для сервиса `deepseek`; binding имеет приоритет над `.env` и удаляется через `sbx secret rm deepseek -f`. Сеть: `api.deepseek.com:443` и `*.deepseek.com:443`.

**Node.js и bridge.** Install-хук кита ставит Node.js/npm, `mcp-remote` и `undici`. Если глобальная установка не удалась, `crawl4ai-mcp-bridge` переходит на `npx -y mcp-remote` (домен `registry.npmjs.org` разрешён в runtime). Мост запускает `mcp-remote` с небольшим undici-preload: в Node 20 глобальный `fetch` не читает `HTTP_PROXY`, а preload через `EnvHttpProxyAgent` направляет его в прокси SBX — без этого `proxy-managed` credentials не подставляются.

> [!WARNING]
> Файлы в домашнем каталоге песочницы (`$HOME`) и в workspace сохраняются между перезапусками, а `/var/log/sbx-kit-startup.log` относится к контейнеру и может быть пересоздан. Не храните токены в workspace и в коммитах: используйте gitignored `.env` через `--env-file` или host credential binding. Повторный запуск hook безопасен.

---

## Лицензия и отказ от ответственности

* Исходный код этого тулкита распространяется под лицензией **[MIT](LICENSE)** (© 2026 Retr0xCC).
* Логика патчинга eligibility предоставлена проектом [QNIX-Dev/eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher) (MIT License, © 2026 QNIX-Dev).
* **Disclaimer**: это независимый проект сообщества. Он не связан, не спонсируется и не одобрен компаниями Google LLC или Docker, Inc. «Google Antigravity» является товарным знаком Google LLC. «Docker» и «Docker Sandboxes» являются товарными знаками Docker, Inc.
