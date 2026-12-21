#!/usr/bin/env python3
"""Prepare screenshot commits and verify their publication for a pull request."""

import argparse
import binascii
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
from urllib.parse import quote
import zlib

MAX_IMAGE = 5 * 1024 * 1024
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
MARKER = ".pr-screenshots.json"
GIT_LOCATION_VARS = ("GIT_CONFIG", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX")


def run(*args, cwd=None, check=True):
    environment = {key: value for key, value in os.environ.items() if key not in GIT_LOCATION_VARS}
    environment["GIT_TERMINAL_PROMPT"] = "0"
    environment["GH_PROMPT_DISABLED"] = "1"
    try:
        result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, env=environment, timeout=120)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{' '.join(args[:2])} timed out after 120 seconds") from exc
    if check and result.returncode:
        operation = args[0] if args[0] == "git" else " ".join(args[:2])
        raise ValueError(f"{operation} failed with exit {result.returncode}; check repository access, network, and Git configuration")
    return result


def github(repo, pr):
    if not REPO.fullmatch(repo):
        raise ValueError("repository must be OWNER/REPO on github.com")
    info = json.loads(run("gh", "repo", "view", f"github.com/{repo}", "--json", "nameWithOwner,visibility,url").stdout)
    pull = json.loads(run("gh", "pr", "view", str(pr), "--repo", f"github.com/{repo}", "--json", "number,state,url").stdout)
    canonical = info["nameWithOwner"]
    if canonical.lower() != repo.lower() or info["url"].rstrip("/").lower() != f"https://github.com/{canonical}".lower():
        raise ValueError("GitHub returned a different repository")
    if pull["number"] != pr or pull["url"].rstrip("/").lower() != f"https://github.com/{canonical}/pull/{pr}".lower():
        raise ValueError("pull request belongs to a different repository")
    if info["visibility"] not in ("PUBLIC", "PRIVATE", "INTERNAL"):
        raise ValueError("unknown repository visibility")
    return canonical, info["visibility"], pull["state"]


def verify_checkout(repo, pr):
    pull = json.loads(run("gh", "pr", "view", str(pr), "--repo", f"github.com/{repo}", "--json", "headRefName,headRepository").stdout)
    head = pull.get("headRepository")
    if not isinstance(head, dict) or not isinstance(head.get("nameWithOwner"), str):
        raise ValueError("GitHub did not provide the PR source repository; it may have been deleted")
    head_repo = head["nameWithOwner"]
    branch = run("git", "branch", "--show-current").stdout.strip()
    if branch != pull["headRefName"]:
        raise ValueError("current branch does not match the pull request source branch")
    remotes = run("git", "remote").stdout.splitlines()
    identities = set()
    for remote in remotes:
        for flags in (("--all",), ("--all", "--push")):
            urls = run("git", "remote", "get-url", *flags, remote).stdout.splitlines()
            for url in urls:
                match = re.fullmatch(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?", url)
                if not match:
                    raise ValueError("checkout has an ambiguous or non-GitHub remote")
                identities.add(match.group(1).lower())
    if head_repo.lower() not in identities or not identities <= {repo.lower(), head_repo.lower()}:
        raise ValueError("checkout remotes do not identify the PR source and target repositories")


def png(path):
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"not a regular PNG file: {path}")
    data = path.read_bytes() if path.stat().st_size <= MAX_IMAGE else b""
    if not data or len(data) > MAX_IMAGE or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"empty, oversized or invalid PNG: {path}")
    pos, types, image_data = 8, [], bytearray()
    header = None
    while pos + 12 <= len(data):
        size = struct.unpack_from(">I", data, pos)[0]
        end = pos + 12 + size
        if end > len(data):
            raise ValueError(f"truncated PNG: {path}")
        kind = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + size]
        crc = struct.unpack_from(">I", data, pos + 8 + size)[0]
        if binascii.crc32(kind + chunk) & 0xffffffff != crc:
            raise ValueError(f"invalid PNG checksum: {path}")
        types.append(kind)
        if kind == b"IHDR":
            if size != 13:
                raise ValueError(f"invalid PNG header: {path}")
            header = struct.unpack(">IIBBBBB", chunk)
        if kind == b"IEND" and size:
            raise ValueError(f"invalid PNG end chunk: {path}")
        if kind == b"IDAT":
            image_data.extend(chunk)
        pos = end
        if kind == b"IEND":
            break
    if not types or types[0] != b"IHDR" or types.count(b"IHDR") != 1 or types[-1] != b"IEND" or types.count(b"IEND") != 1 or pos != len(data) or not image_data:
        raise ValueError(f"invalid PNG structure: {path}")
    first_idat = types.index(b"IDAT")
    last_idat = len(types) - 1 - types[::-1].index(b"IDAT")
    if any(kind != b"IDAT" for kind in types[first_idat:last_idat + 1]) or types.count(b"PLTE") > 1 or (b"PLTE" in types and types.index(b"PLTE") > first_idat):
        raise ValueError(f"invalid PNG chunk order: {path}")
    width, height, depth, color, compression, filtering, interlace = header
    depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    if not width or not height or color not in depths or depth not in depths[color] or compression or filtering or interlace not in (0, 1) or (color == 3 and b"PLTE" not in types):
        raise ValueError(f"invalid PNG header: {path}")
    passes = [(0, 0, 1, 1)] if not interlace else [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)]
    rows = []
    total = 0
    for x, y, dx, dy in passes:
        columns = max(0, (width - x + dx - 1) // dx)
        count = max(0, (height - y + dy - 1) // dy)
        if columns and count:
            length = (columns * channels[color] * depth + 7) // 8 + 1
            total += length * count
            rows.append((length, count))
    if total > 100 * 1024 * 1024:
        raise ValueError(f"PNG dimensions exceed the decoding limit: {path}")
    try:
        decoder = zlib.decompressobj()
        pixels = decoder.decompress(image_data, total + 1)
        if not decoder.eof or decoder.unused_data or len(pixels) != total:
            raise ValueError(f"invalid PNG scanline data: {path}")
        offset = 0
        for length, count in rows:
            for _ in range(count):
                if pixels[offset] > 4:
                    raise ValueError(f"invalid PNG filter: {path}")
                offset += length
    except zlib.error as exc:
        raise ValueError(f"invalid PNG data: {path}") from exc
    return data


def selection(manifest):
    entries = json.loads(Path(manifest).read_text())
    if not isinstance(entries, list) or not entries:
        raise ValueError("manifest must be a nonempty array")
    screens, files = [], {}
    for i, entry in enumerate(entries, 1):
        if not isinstance(entry, dict) or set(entry) - {"caption", "after", "before"} or not isinstance(entry.get("caption"), str) or not entry["caption"].strip() or not isinstance(entry.get("after"), str):
            raise ValueError("each screen needs a caption and after path, with an optional before path")
        if any(c in entry["caption"] for c in "\r\n|<>"):
            raise ValueError("captions must be a single line without table or HTML markup")
        row = {"caption": entry["caption"]}
        for side in ("before", "after"):
            if side in entry:
                if not isinstance(entry[side], str):
                    raise ValueError(f"{side} must be a path")
                name = f"screen-{i}-{side}.png"
                files[name] = png(entry[side])
                row[side] = name
        screens.append(row)
    return screens, files


def git(directory, *args, check=True):
    return run("git", "-C", str(directory), *args, check=check)


def remote_tip(directory, ref):
    output = git(directory, "ls-remote", "--refs", "origin", ref).stdout.strip()
    if not output:
        return ""
    fields = output.split()
    if len(fields) != 2 or not SHA.fullmatch(fields[0]) or fields[1] != ref:
        raise ValueError("unexpected remote ref response")
    return fields[0]


def fetch_owned(directory, ref, tip, marker):
    git(directory, "fetch", "--no-tags", "origin", ref)
    fetched = git(directory, "rev-parse", "FETCH_HEAD").stdout.strip()
    if fetched != tip:
        raise ValueError("screenshot branch changed during fetch; start again")
    content = git(directory, "show", f"{tip}:{MARKER}", check=False)
    try:
        owner = json.loads(content.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("existing screenshot branch is not owned by this helper") from exc
    if content.returncode or owner != marker:
        raise ValueError("existing screenshot branch belongs to another writer")


def workspace(repo):
    directory = Path(tempfile.mkdtemp(prefix="pr-screenshots-"))
    git(directory, "init", "--quiet")
    url = f"https://github.com/{repo}.git"
    git(directory, "remote", "add", "origin", url)
    fetch_urls = git(directory, "remote", "get-url", "--all", "origin").stdout.strip().splitlines()
    push_urls = git(directory, "remote", "get-url", "--all", "--push", "origin").stdout.strip().splitlines()
    allowed_push = {url, f"git@github.com:{repo}.git", f"ssh://git@github.com/{repo}.git"}
    if fetch_urls != [url] or len(push_urls) != 1 or push_urls[0] not in allowed_push:
        raise ValueError("Git rewrites the destination; check your Git URL configuration")
    return directory


def push_command(ref, old, target):
    args = ["git", "push", f"--force-with-lease={ref}:{old}", "origin", f"{target}:{ref}"]
    return shlex.join(args)


def prepare(args):
    screens, files = selection(args.manifest)
    repo, visibility, state = github(args.repo, args.pr)
    if state != "OPEN":
        raise ValueError("the pull request is not open")
    verify_checkout(repo, args.pr)
    directory = workspace(repo)
    ref = f"refs/heads/screenshots/pr-{args.pr}"
    old = remote_tip(directory, ref)
    if old:
        if not args.previous:
            raise ValueError("screenshot branch already exists; supply your prior publication state")
        previous = json.loads(Path(args.previous).read_text())
        marker = previous["marker"]
        if previous["repo"] != repo or previous["pr"] != args.pr or previous["ref"] != ref or marker.get("repository") != repo or marker.get("pr") != args.pr or marker.get("version") != 1 or not re.fullmatch(r"[0-9a-f]{32}", marker.get("owner", "")):
            raise ValueError("prior state does not belong to this pull request")
        fetch_owned(directory, ref, old, marker)
        if not SHA.fullmatch(previous["commit"]) or git(directory, "merge-base", "--is-ancestor", previous["commit"], old, check=False).returncode:
            raise ValueError("prior screenshot commit is not reachable from the branch")
    else:
        if args.previous:
            raise ValueError("prior screenshot branch is missing")
        marker = {"version": 1, "repository": repo, "pr": args.pr, "owner": secrets.token_hex(16)}
    (directory / MARKER).write_text(json.dumps(marker, sort_keys=True) + "\n")
    for name, data in files.items():
        (directory / name).write_bytes(data)
    for name in (MARKER, *files):
        blob = git(directory, "hash-object", "-w", "--no-filters", "--", name).stdout.strip()
        git(directory, "update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
    tree = git(directory, "write-tree").stdout.strip()
    signing = git(directory, "config", "--type=bool", "--get", "commit.gpgsign", check=False)
    if signing.returncode not in (0, 1) or (signing.returncode == 0 and signing.stdout.strip() not in ("true", "false")):
        raise ValueError("could not read Git commit signing configuration")
    command = ["commit-tree", tree]
    if signing.returncode == 0 and signing.stdout.strip() == "true":
        command.append("-S")
    if old:
        command.extend(["-p", old])
    command.extend(["-m", f"Screenshots for PR {args.pr}"])
    commit = git(directory, *command).stdout.strip()
    state_file = directory / "publication.json"
    state_file.write_text(json.dumps({"repo": repo, "pr": args.pr, "visibility": visibility, "ref": ref, "commit": commit, "marker": marker, "screens": screens}, indent=2) + "\n")
    print(f"Working directory: {directory}")
    print("Clear Git repository location overrides, then run this command in that directory using your normal push policy:")
    print(push_command(ref, old, commit))
    print("After it succeeds, verify publication and print Markdown:")
    print(shlex.join(["python3", str(Path(__file__).resolve()), "finalize", str(state_file)]))


def finalize(args):
    path = Path(args.state).resolve()
    data = json.loads(path.read_text())
    repo, visibility, state = github(data["repo"], data["pr"])
    ref = f"refs/heads/screenshots/pr-{data['pr']}"
    if state != "OPEN" or visibility != data["visibility"] or data["ref"] != ref or not SHA.fullmatch(data["commit"]):
        raise ValueError("publication state no longer matches the open pull request")
    directory = path.parent
    expected_url = f"https://github.com/{repo}.git"
    if git(directory, "remote", "get-url", "--all", "origin").stdout.strip().splitlines() != [expected_url]:
        raise ValueError("publication remote does not match the repository")
    tip = remote_tip(directory, ref)
    if not tip:
        raise ValueError("screenshot branch is missing; push did not succeed")
    marker = data["marker"]
    if marker.get("repository") != repo or marker.get("pr") != data["pr"] or marker.get("version") != 1 or not re.fullmatch(r"[0-9a-f]{32}", marker.get("owner", "")):
        raise ValueError("invalid publication ownership state")
    fetch_owned(directory, ref, tip, marker)
    if git(directory, "merge-base", "--is-ancestor", data["commit"], tip, check=False).returncode:
        raise ValueError("prepared commit is not reachable from the screenshot branch")
    for screen in data["screens"]:
        for side in ("before", "after"):
            if side in screen and git(directory, "cat-file", "-e", f"{data['commit']}:{screen[side]}", check=False).returncode:
                raise ValueError("prepared image is missing from published commit")
    print("### Screenshots\n")
    for screen in data["screens"]:
        caption = re.sub(r"([\\`*{}\[\]()#+.!_>~|-])", r"\\\1", screen["caption"]).replace("@", "&#64;")
        print(caption + "\n")
        images = []
        for side in ("before", "after"):
            if side not in screen:
                continue
            name = quote(screen[side], safe="")
            blob = f"https://github.com/{repo}/blob/{data['commit']}/{name}"
            url = f"https://raw.githubusercontent.com/{repo}/{data['commit']}/{name}" if visibility == "PUBLIC" else blob + "?raw=true"
            image = f"![{side.title()}]({url})"
            images.append(image if visibility == "PUBLIC" else f"[{image}]({blob})")
        if len(images) == 2:
            print("| Before | After |\n| --- | --- |\n| " + " | ".join(images) + " |\n")
        else:
            print(images[0] + "\n")


def cleanup(args):
    data = json.loads(Path(args.state).read_text())
    repo, _, state = github(data["repo"], data["pr"])
    if state not in ("CLOSED", "MERGED"):
        raise ValueError("cleanup requires a closed or merged pull request")
    directory = workspace(repo)
    ref = f"refs/heads/screenshots/pr-{data['pr']}"
    if data["ref"] != ref:
        raise ValueError("invalid publication ref")
    tip = remote_tip(directory, ref)
    if not tip:
        shutil.rmtree(directory)
        print("Screenshot branch is already absent.")
        return
    marker = data["marker"]
    if marker.get("repository") != repo or marker.get("pr") != data["pr"] or marker.get("version") != 1 or not re.fullmatch(r"[0-9a-f]{32}", marker.get("owner", "")):
        raise ValueError("invalid publication ownership state")
    fetch_owned(directory, ref, tip, marker)
    if not SHA.fullmatch(data["commit"]) or git(directory, "merge-base", "--is-ancestor", data["commit"], tip, check=False).returncode:
        raise ValueError("prior screenshot commit is not reachable from the branch")
    checked_repo, _, checked_state = github(repo, data["pr"])
    if checked_repo != repo or checked_state not in ("CLOSED", "MERGED"):
        raise ValueError("pull request reopened during cleanup; do not delete the branch")
    print(f"Working directory: {directory}")
    print("Clear Git repository location overrides, then run this deletion command in that directory using your normal push policy:")
    print(push_command(ref, tip, ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--repo", required=True, help="GitHub OWNER/REPO containing the PR")
    p.add_argument("--pr", required=True, type=int)
    p.add_argument("manifest", help="JSON list of captions and selected image paths")
    p.add_argument("--previous", help="state file from your previous publication")
    p = sub.add_parser("cleanup")
    p.add_argument("state", help="state file from your publication")
    p = sub.add_parser("finalize")
    p.add_argument("state")
    args = parser.parse_args()
    if hasattr(args, "pr") and args.pr < 1:
        parser.error("PR number must be positive")
    try:
        {"prepare": prepare, "finalize": finalize, "cleanup": cleanup}[args.action](args)
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"pr-screenshots: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
