# ========================================================
# Antigravity SBX Patched - Downstream Build
# Directly derives from official Docker SBX upstream image:
# docker.io/sbx/antigravity:latest (or custom tag).
# In-place antigravity-hakimi region unlock & lockdown.
# ========================================================

ARG BASE_IMAGE=docker.io/sbx/antigravity:latest

FROM ${BASE_IMAGE}

ARG PATCHER_REPO=https://github.com/cli117/antigravity-hakimi.git
ARG PATCHER_REF=main
ARG PATCHER_SHA=""
ARG UPSTREAM_DIGEST=""

USER root

# Apply antigravity-hakimi adaptive region-unlock patch in-place
RUN set -eux; \
    if ! command -v python3 >/dev/null 2>&1; then \
        echo "==> Installing python3 (required by antigravity-hakimi patcher and CDP bridge)..."; \
        export DEBIAN_FRONTEND=noninteractive; \
        apt-get -o Acquire::Retries=5 -o Acquire::http::Timeout=30 update; \
        apt-get -o Acquire::Retries=5 -o Acquire::http::Timeout=30 install -y --no-install-recommends python3; \
        rm -rf /var/lib/apt/lists/*; \
    fi; \
    echo "==> Detecting upstream agy CLI version..."; \
    AGY_VERSION="$(/home/agent/.local/bin/agy --version)"; \
    echo "Detected agy version: ${AGY_VERSION}"; \
    rm -rf /tmp/patcher; \
    echo "==> Cloning patcher (${PATCHER_REF}, target sha: ${PATCHER_SHA:-HEAD})..."; \
    git clone --depth 1 --branch "${PATCHER_REF}" "${PATCHER_REPO}" /tmp/patcher; \
    if [ -n "${PATCHER_SHA}" ]; then \
        ACTUAL_SHA="$(git -C /tmp/patcher rev-parse HEAD)"; \
        if [ "${ACTUAL_SHA}" != "${PATCHER_SHA}" ]; then \
            git -C /tmp/patcher fetch --depth 1 origin "${PATCHER_SHA}"; \
            git -C /tmp/patcher checkout "${PATCHER_SHA}"; \
        fi; \
    fi; \
    \
    echo "==> Applying antigravity-hakimi region-unlock patch to /home/agent/.local/bin/agy..."; \
    python3 /tmp/patcher/unlock/agy-cli/agy-patch.py --binary /home/agent/.local/bin/agy --in-place; \
    \
    echo "==> Verifying patch status..."; \
    STATUS_OUT="$(python3 /tmp/patcher/linux/hakimi-linux.py status --no-hub --binary /home/agent/.local/bin/agy)"; \
    echo "${STATUS_OUT}"; \
    if ! echo "${STATUS_OUT}" | grep -qi "patched"; then \
        echo "FATAL: antigravity-hakimi patch verification failed! Binary signature is unknown or unsupported." >&2; \
        exit 1; \
    fi; \
    \
    echo "==> Verifying patched binary execution..."; \
    /home/agent/.local/bin/agy --version; \
    \
    echo "==> Locking binary permissions (immutable for non-root agent)..."; \
    chmod 0555 /home/agent/.local/bin/agy; \
    \
    echo "==> Cleaning up patcher..."; \
    rm -rf /tmp/patcher /root/.cache

# Enforce disabling automatic updates so Google background updater never overwrites the patch
ENV AGY_CLI_DISABLE_AUTO_UPDATE=true
ENV PATH="/home/agent/.local/bin:${PATH}"

LABEL org.opencontainers.image.source="https://github.com/Retr0xCC/antigravity-sbx-patched" \
      io.antigravity.upstream.digest="${UPSTREAM_DIGEST}" \
      io.antigravity.patcher.sha="${PATCHER_SHA}"

USER agent
WORKDIR /home/agent/workspace

ENTRYPOINT ["tini", "--"]
CMD ["agy", "--dangerously-skip-permissions"]
