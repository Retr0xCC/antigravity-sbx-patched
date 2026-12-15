# syntax=docker/dockerfile:1
ARG BASE_IMAGE=ghcr.io/retr0xcc/antigravity-sbx-patched:latest
FROM ${BASE_IMAGE}

USER root

# Pre-bake lightweight inspection and muxing tools (no GPU drivers needed in sandbox)
RUN set -eux; \
    export DEBIAN_FRONTEND=noninteractive; \
    apt-get -o Acquire::Retries=5 -o Acquire::http::Timeout=30 update; \
    apt-get -o Acquire::Retries=5 -o Acquire::http::Timeout=30 install -y --no-install-recommends \
        ffmpeg \
        mkvtoolnix \
        mediainfo \
        jq; \
    rm -rf /var/lib/apt/lists/*

USER agent
WORKDIR /home/agent/workspace
