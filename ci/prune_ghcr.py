#!/usr/bin/env python3
"""
prune_ghcr.py - Deletes orphaned untagged container versions from GHCR
while preserving all tagged manifests and child manifests referenced by
tagged OCI Image Indexes / Docker Manifest Lists.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

from check_upstream import RegistryReader


def github_api_request(method: str, path: str, token: str) -> tuple[int, object]:
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(
        url,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "antigravity-sbx-patched-prune",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else None
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        return e.code, err_body


def collect_protected_digests(
    owner_lower: str,
    package: str,
    actor: str | None,
    token: str,
    excluded_tags: set[str] | None = None,
) -> set[str]:
    """Returns digests of all retained tagged manifests and any child manifests they reference."""
    client = RegistryReader("ghcr.io", f"{owner_lower}/{package}", username=actor, token=token)
    protected: set[str] = set()
    excluded = excluded_tags or set()
    try:
        raw, _ = client._get(f"{client.base_url}/tags/list?n=1000")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return protected
        raise
    tags = json.loads(raw.decode("utf-8")).get("tags") or []
    for tag in tags:
        if tag in excluded:
            continue
        manifest, digest = client.get_manifest(tag)
        protected.add(digest)
        for entry in manifest.get("manifests") or []:
            child_digest = entry.get("digest")
            if child_digest:
                protected.add(child_digest)
    return protected


def list_package_versions(owner: str, package: str, token: str) -> tuple[str | None, list[dict]]:
    """Lists all container versions for a user- or org-owned GHCR package."""
    encoded_pkg = urllib.parse.quote(package, safe="")
    for scope in ("users", "orgs"):
        versions: list[dict] = []
        page = 1
        while True:
            path = f"/{scope}/{owner}/packages/container/{encoded_pkg}/versions?per_page=100&page={page}"
            status, payload = github_api_request("GET", path, token)
            if status in (403, 404):
                versions = []
                if status == 403:
                    print(f"[{package}] warning: HTTP 403 reading {path} (missing package permission), skipping.", file=sys.stderr)
                break
            if status >= 400:
                raise RuntimeError(f"GET {path} failed (HTTP {status}): {payload}")
            if not isinstance(payload, list) or not payload:
                return scope, versions
            versions.extend(payload)
            if len(payload) < 100:
                return scope, versions
            page += 1
    return None, []


def prune_package(
    owner: str,
    package: str,
    actor: str | None,
    token: str,
    dry_run: bool = False,
    delete_tags: set[str] | None = None,
) -> tuple[int, int]:
    owner_lower = owner.lower()
    deprecated_tags = delete_tags or set()
    protected = collect_protected_digests(owner_lower, package, actor, token, excluded_tags=deprecated_tags)
    scope, versions = list_package_versions(owner, package, token)
    if scope is None:
        print(f"[{package}] package not found or inaccessible, skipping.")
        return 0, 0

    encoded_pkg = urllib.parse.quote(package, safe="")
    to_delete: list[tuple[int, str, str, list[str]]] = []
    skipped_referenced = 0

    for ver in versions:
        tags = ((ver.get("metadata") or {}).get("container") or {}).get("tags") or []
        digest = ver.get("name", "")
        if tags:
            if not deprecated_tags or not all(tag in deprecated_tags for tag in tags):
                continue
        if digest in protected:
            skipped_referenced += 1
            continue
        to_delete.append((ver["id"], digest, ver.get("created_at", ""), tags))

    print(
        f"[{package}] total={len(versions)}, protected_digests={len(protected)}, "
        f"referenced_untagged_kept={skipped_referenced}, to_delete={len(to_delete)}"
    )

    # Delete deprecated tagged index/manifest versions before orphaned child manifests
    to_delete.sort(key=lambda item: 0 if item[3] else 1)

    deleted = 0
    for vid, digest, created_at, tags in to_delete:
        tag_info = f" tags={tags}" if tags else ""
        if dry_run:
            print(f"  [dry-run] would delete id={vid} {digest[:19]}{tag_info} ({created_at})")
            deleted += 1
            continue
        path = f"/{scope}/{owner}/packages/container/{encoded_pkg}/versions/{vid}"
        status, payload = github_api_request("DELETE", path, token)
        if status in (200, 204):
            deleted += 1
            print(f"  deleted id={vid} {digest[:19]}{tag_info} ({created_at})")
        else:
            print(f"  warning: failed to delete id={vid} {digest[:19]}{tag_info} (HTTP {status}): {payload}", file=sys.stderr)
    return deleted, len(to_delete)


def main():
    parser = argparse.ArgumentParser(description="Prune orphaned untagged and deprecated GHCR container versions")
    parser.add_argument("--owner", required=True, help="GitHub owner (user or org)")
    parser.add_argument("--packages", nargs="+", required=True, help="GHCR package names")
    parser.add_argument("--delete-tags", nargs="*", default=[], help="Deprecated tags whose versions should be deleted")
    parser.add_argument("--dry-run", action="store_true", help="Report versions to delete without deleting")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("REGISTRY_TOKEN")
    if not token:
        sys.exit("Error: GITHUB_TOKEN or REGISTRY_TOKEN must be set")
    actor = os.environ.get("GITHUB_ACTOR")
    delete_tags = set(args.delete_tags)

    total_deleted = 0
    total_candidates = 0
    for pkg in args.packages:
        deleted, candidates = prune_package(
            args.owner,
            pkg,
            actor,
            token,
            dry_run=args.dry_run,
            delete_tags=delete_tags,
        )
        total_deleted += deleted
        total_candidates += candidates

    print(f"Summary: deleted {total_deleted}/{total_candidates} pruned/deprecated versions.")


if __name__ == "__main__":
    main()
