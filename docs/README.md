**Русский** | [English](en/README.md)

# Документация Antigravity SBX Patched

- [Готовые команды для копирования](commands.md) — основные комбинации китов для Antigravity, OpenCode, Docker и локальной разработки.
- [Каталог образов, китов и шаблонов](kits.md) — все опубликованные GHCR-артефакты и `templates/sbxenv-*.yaml`.
- [Сеть и секреты](network-and-secrets.md) — Internet-Only, `antigravity-local`, `ci/init-network.sh`, настройка `sbx secret` для `browse`, `crawl4ai`, `deepseek`, `opencode-go`, `google`.
- [Промпты китов и сборка](prompts-and-build.md) — `kits/<kit>/prompts/*.md`, `ci/sync_prompts.py`, `ci/build.sh` и GitHub Actions.
- [Диагностика и частые проблемы](troubleshooting.md) — логи startup-хуков, проверка MCP, ошибки 401, Chromium CDP `:9222`, `uv` и сертификаты на DHI.
