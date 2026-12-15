# ========================================================
# Antigravity SBX Patched - Downstream Build
# Directly derives from official Docker SBX upstream image:
# docker.io/sbx/antigravity-image:latest (or pinned tag).
# In-place QNIX eligibility patch & lockdown.
# ========================================================

ARG BASE_IMAGE=docker.io/sbx/antigravity-image:latest

FROM ${BASE_IMAGE}

ARG PATCHER_REPO=https://github.com/QNIX-Dev/eligibility-antigravity-patcher.git
ARG PATCHER_REF=main
ARG PATCHER_SHA=""
ARG UPSTREAM_DIGEST=""
ARG MAX_AGY_VERSION=""

USER root

# Enforce CLI version cap and apply QNIX eligibility patch in-place
RUN set -eux; \
    echo "==> Verifying upstream agy CLI version (must be <= ${MAX_AGY_VERSION:-unbounded})..."; \
    AGY_VERSION="$(/home/agent/.local/bin/agy --version)"; \
    echo "Detected agy version: ${AGY_VERSION}"; \
    MAX_AGY_VERSION="${MAX_AGY_VERSION}" AGY_VERSION="${AGY_VERSION}" python3 -c 'import os, re, sys; max_raw = os.environ.get("MAX_AGY_VERSION", "").strip(); raw_ver = os.environ.get("AGY_VERSION", ""); sys.exit(0) if not max_raw else None; m_cur = re.search(r"(\d+)\.(\d+)\.(\d+)", raw_ver); m_max = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", max_raw); (sys.exit("FATAL: could not parse agy version: " + repr(raw_ver)) if not m_cur else None); (sys.exit("FATAL: invalid MAX_AGY_VERSION: " + repr(max_raw)) if not m_max else None); cur = tuple(int(x) for x in m_cur.groups()); lim = tuple(int(x) for x in m_max.groups()); sys.exit("FATAL: agy version " + m_cur.group(0) + " exceeds MAX_AGY_VERSION (" + max_raw + "); patcher gives false positives above " + max_raw) if cur > lim else None'; \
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
    echo "==> Applying QNIX eligibility patch to /home/agent/.local/bin/agy..."; \
    python3 /tmp/patcher/manager.py patch cli --path-cli /home/agent/.local/bin/agy; \
    \
    echo "==> Verifying patch status..."; \
    STATUS_OUT="$(python3 /tmp/patcher/manager.py status cli --path-cli /home/agent/.local/bin/agy)"; \
    echo "${STATUS_OUT}"; \
    if ! echo "${STATUS_OUT}" | grep -qi "status: patched"; then \
        echo "FATAL: QNIX patch failed! Binary signature is unknown or unsupported by patcher." >&2; \
        exit 1; \
    fi; \
    \
    echo "==> Verifying patched binary execution..."; \
    /home/agent/.local/bin/agy --version; \
    \
    echo "==> Locking binary permissions (immutable for non-root agent)..."; \
    chmod 0555 /home/agent/.local/bin/agy; \
    rm -f /home/agent/.local/bin/agy.agybak; \
    \
    echo "==> Cleaning up patcher..."; \
    rm -rf /tmp/patcher /root/.cache

# Enforce disabling automatic updates so Google background updater never overwrites the patch
ENV AGY_CLI_DISABLE_AUTO_UPDATE=true
ENV PATH="/home/agent/.local/bin:${PATH}"

LABEL org.opencontainers.image.source="https://github.com/Retr0xCC/antigravity-sbx-patched" \
      io.antigravity.upstream.digest="${UPSTREAM_DIGEST}" \
      io.antigravity.patcher.sha="${PATCHER_SHA}" \
      io.antigravity.cli.max_version="${MAX_AGY_VERSION}"

USER agent
WORKDIR /home/agent/workspace

ENTRYPOINT ["tini", "--"]
CMD ["agy", "--dangerously-skip-permissions"]
