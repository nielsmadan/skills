import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zlib
import struct
import binascii

spec = importlib.util.spec_from_file_location("pr_screenshots", Path(__file__).with_name("pr-screenshots.py"))
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", binascii.crc32(kind + data) & 0xffffffff)


def image():
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0\xff\0\0")) + chunk(b"IEND", b"")


class PublicationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.remote = self.root / "remote.git"
        self.environment = patch.dict(os.environ, {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.test", "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.test"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        subprocess.run(["git", "init", "--bare", "--quiet", str(self.remote)], check=True)
        self.visibility = "PUBLIC"
        self.pr_state = "OPEN"
        self.metadata = patch.object(app, "github", side_effect=lambda repo, pr: (repo, self.visibility, self.pr_state))
        self.metadata.start()
        self.addCleanup(self.metadata.stop)
        self.checkout_fn = app.verify_checkout
        self.checkout_patch = patch.object(app, "verify_checkout")
        self.checkout_patch.start()
        self.addCleanup(self.checkout_patch.stop)
        self.workspaces = patch.object(app, "workspace", side_effect=self.workspace)
        self.workspaces.start()
        self.addCleanup(self.workspaces.stop)
        self.png = self.root / "after.png"
        self.png.write_bytes(image())
        self.before = self.root / "before.png"
        self.before.write_bytes(image())
        self.manifest = self.root / "screens.json"
        self.manifest.write_text(json.dumps([{"caption": "Profile saved", "before": str(self.before), "after": str(self.png)}]))

    def workspace(self, repo):
        d = Path(tempfile.mkdtemp(dir=self.root))
        app.git(d, "init", "--quiet")
        app.git(d, "remote", "add", "origin", str(self.remote))
        return d

    def invoke(self, function, **args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            function(type("Args", (), args)())
        return out.getvalue()

    def prepare(self, previous=None):
        result = self.invoke(app.prepare, repo="example/project", pr=42, manifest=str(self.manifest), previous=previous)
        lines = result.splitlines()
        directory = Path(lines[0].removeprefix("Working directory: "))
        return (shlex.split(lines[2]), directory), Path(shlex.split(lines[4])[-1])

    def push(self, command, success=True):
        args, directory = command
        result = subprocess.run(args, cwd=directory, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def finalize(self, state):
        data = json.loads(state.read_text())
        with patch.object(app, "git", wraps=app.git) as git:
            # The fixture uses a local transport; production checks the canonical HTTPS URL.
            def fixture_git(directory, *args, **kwargs):
                if args == ("remote", "get-url", "--all", "origin"):
                    return subprocess.CompletedProcess(args, 0, "https://github.com/example/project.git\n", "")
                return git_original(directory, *args, **kwargs)
            git_original = git._mock_wraps
            git.side_effect = fixture_git
            return self.invoke(app.finalize, state=str(state))

    def test_create_refresh_finalize_and_cleanup(self):
        command, state = self.prepare()
        with self.assertRaisesRegex(ValueError, "missing"):
            self.finalize(state)
        self.assertEqual(command[0][:2], ["git", "push"])
        self.push(command)
        first = json.loads(state.read_text())["commit"]
        blob = subprocess.check_output(["git", "--git-dir", str(self.remote), "show", f"{first}:screen-1-after.png"])
        self.assertEqual(blob, self.png.read_bytes())
        output = self.finalize(state)
        self.assertIn(f"https://raw.githubusercontent.com/example/project/{first}/screen-1-after.png", output)
        self.assertIn("| Before | After |", output)
        second_command, second_state = self.prepare(previous=str(state))
        self.push(second_command)
        second = json.loads(second_state.read_text())["commit"]
        parent = subprocess.check_output(["git", "--git-dir", str(self.remote), "rev-parse", f"{second}^"], text=True).strip()
        self.assertEqual(parent, first)
        self.assertIn(first, self.finalize(state))
        self.visibility = "PRIVATE"
        data = json.loads(second_state.read_text())
        data["visibility"] = "PRIVATE"
        second_state.write_text(json.dumps(data))
        private = self.finalize(second_state)
        self.assertIn(f"[![After](https://github.com/example/project/blob/{second}/screen-1-after.png?raw=true)](https://github.com/example/project/blob/{second}/screen-1-after.png)", private)
        with self.assertRaisesRegex(ValueError, "closed"):
            self.invoke(app.cleanup, state=str(state))
        self.pr_state = "MERGED"
        lines = self.invoke(app.cleanup, state=str(state)).splitlines()
        deletion = (shlex.split(lines[2]), Path(lines[0].removeprefix("Working directory: ")))
        self.push(deletion)
        self.assertIn("already absent", self.invoke(app.cleanup, state=str(state)))

    def test_races_and_unowned_ref(self):
        first, state = self.prepare()
        self.manifest.write_text(json.dumps([{"caption": "Other", "after": str(self.png)}]))
        competing, _ = self.prepare()
        self.push(first)
        self.push(competing, success=False)
        old_delete = None
        self.pr_state = "CLOSED"
        lines = self.invoke(app.cleanup, state=str(state)).splitlines()
        old_delete = (shlex.split(lines[2]), Path(lines[0].removeprefix("Working directory: ")))
        self.pr_state = "OPEN"
        update, _ = self.prepare(previous=str(state))
        self.push(update)
        self.push(old_delete, success=False)
        subprocess.run(["git", "--git-dir", str(self.remote), "update-ref", "-d", "refs/heads/screenshots/pr-42"], check=True)
        directory = self.workspace("example/project")
        (directory / "other").write_text("unrelated")
        app.git(directory, "add", "other")
        tree = app.git(directory, "write-tree").stdout.strip()
        commit = app.git(directory, "commit-tree", tree, "-m", "other").stdout.strip()
        app.git(directory, "push", "origin", f"{commit}:refs/heads/screenshots/pr-42")
        with self.assertRaisesRegex(ValueError, "not owned"):
            self.prepare(previous=str(state))

    def test_github_destination_and_visibility(self):
        self.metadata.stop()
        repo_result = {"nameWithOwner": "example/project", "visibility": "PUBLIC", "url": "https://github.com/example/project"}
        pull_result = {"number": 42, "state": "OPEN", "url": "https://github.com/example/project/pull/42"}
        def output(*args, **kwargs):
            value = repo_result if args[1:3] == ("repo", "view") else pull_result
            return subprocess.CompletedProcess(args, 0, json.dumps(value), "")
        with patch.object(app, "run", side_effect=output):
            self.assertEqual(app.github("example/project", 42), ("example/project", "PUBLIC", "OPEN"))
            pull_result["url"] = "https://github.com/other/project/pull/42"
            with self.assertRaisesRegex(ValueError, "different repository"):
                app.github("example/project", 42)
            pull_result["url"] = "https://github.com/example/project/pull/42"
            repo_result["visibility"] = "UNKNOWN"
            with self.assertRaisesRegex(ValueError, "visibility"):
                app.github("example/project", 42)
        self.metadata.start()

    def test_checkout_and_index_unchanged(self):
        checkout = self.root / "checkout"
        checkout.mkdir()
        app.git(checkout, "init", "--quiet")
        (checkout / "tracked").write_text("staged")
        app.git(checkout, "add", "tracked")
        index_before = (checkout / ".git/index").read_bytes()
        status_before = app.git(checkout, "status", "--porcelain=v1").stdout
        old_cwd = os.getcwd()
        try:
            os.chdir(checkout)
            command, state = self.prepare()
            self.push(command)
            self.finalize(state)
        finally:
            os.chdir(old_cwd)
        self.assertEqual((checkout / ".git/index").read_bytes(), index_before)
        self.assertEqual(app.git(checkout, "status", "--porcelain=v1").stdout, status_before)
        self.assertEqual((checkout / "tracked").read_text(), "staged")

    def test_fork_checkout_identity_and_unrelated_remote(self):
        checkout = self.root / "fork"
        checkout.mkdir()
        app.git(checkout, "init", "--quiet")
        app.git(checkout, "switch", "-c", "feature")
        app.git(checkout, "remote", "add", "origin", "https://github.com/contributor/project.git")
        app.git(checkout, "remote", "add", "upstream", "https://github.com/example/project.git")
        original_run = app.run
        def fake_gh(*args, **kwargs):
            if args[0] == "gh":
                return subprocess.CompletedProcess(args, 0, json.dumps({"headRefName": "feature", "headRepository": {"nameWithOwner": "contributor/project"}}), "")
            return original_run(*args, **kwargs)
        old_cwd = os.getcwd()
        try:
            os.chdir(checkout)
            with patch.object(app, "run", side_effect=fake_gh):
                self.checkout_fn("example/project", 42)
                app.git(checkout, "remote", "add", "other", "https://github.com/unrelated/project.git")
                with self.assertRaisesRegex(ValueError, "remotes"):
                    self.checkout_fn("example/project", 42)
        finally:
            os.chdir(old_cwd)

    def test_git_location_override_is_ignored(self):
        target = self.root / "victim-index"
        target.write_bytes(b"unchanged")
        directory = self.root / "isolated"
        directory.mkdir()
        with patch.dict(os.environ, {"GIT_CONFIG": str(target), "GIT_INDEX_FILE": str(target), "GIT_DIR": str(self.remote)}):
            app.git(directory, "init", "--quiet")
            result = app.git(directory, "config", "--type=bool", "--get", "commit.gpgsign", check=False)
            self.assertEqual(result.returncode, 1)
            (directory / "item").write_text("item")
            app.git(directory, "add", "item")
        self.assertEqual(target.read_bytes(), b"unchanged")
        self.assertTrue((directory / ".git/index").is_file())

    def test_global_attributes_and_ignores_do_not_change_images(self):
        attributes = self.root / "global-attributes"
        attributes.write_text("* text eol=lf\n")
        ignores = self.root / "global-ignore"
        ignores.write_text("*.png\n.pr-screenshots.json\n")
        config = self.root / "global-gitconfig"
        config.write_text(f"[core]\n    attributesFile = {attributes}\n    excludesFile = {ignores}\n")
        with patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(config)}):
            command, state = self.prepare()
            self.push(command)
        commit = json.loads(state.read_text())["commit"]
        for side, source in (("before", self.before), ("after", self.png)):
            blob = subprocess.check_output(["git", "--git-dir", str(self.remote), "show", f"{commit}:screen-1-{side}.png"])
            self.assertEqual(blob, source.read_bytes())

    def test_enabled_commit_signing_uses_configured_signer(self):
        signer = self.root / "dummy-signer"
        signer.write_text("#!/bin/sh\ncat >/dev/null\nprintf '%s\\n' '[GNUPG:] SIG_CREATED D 1 10 00 0 FAKE' >&2\nprintf '%s\\n' '-----BEGIN PGP SIGNATURE-----' 'fixture-signature' '-----END PGP SIGNATURE-----'\n")
        signer.chmod(0o755)
        config = self.root / "signing-config"
        config.write_text(f"[commit]\n    gpgsign = true\n[gpg]\n    program = {signer}\n[user]\n    signingkey = fixture\n")
        with patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(config)}):
            command, state = self.prepare()
            self.push(command)
        commit = json.loads(state.read_text())["commit"]
        contents = subprocess.check_output(["git", "--git-dir", str(self.remote), "cat-file", "-p", commit], text=True)
        self.assertIn("gpgsig -----BEGIN PGP SIGNATURE-----", contents)
        self.assertIn("fixture-signature", contents)

    def test_cleanup_rechecks_closed_state_before_command(self):
        command, state = self.prepare()
        self.push(command)
        with patch.object(app, "github", side_effect=[("example/project", "PUBLIC", "CLOSED"), ("example/project", "PUBLIC", "OPEN")]):
            with self.assertRaisesRegex(ValueError, "reopened"):
                self.invoke(app.cleanup, state=str(state))
        self.assertIn("refs/heads/screenshots/pr-42", subprocess.check_output(["git", "--git-dir", str(self.remote), "show-ref"], text=True))

    def test_subprocess_failure_redacts_urls_and_times_out(self):
        failed = subprocess.CompletedProcess(["git"], 1, "", "remote error https://example.test/path?token=fake-secret")
        with patch.object(app.subprocess, "run", return_value=failed):
            with self.assertRaisesRegex(ValueError, "exit 1") as raised:
                app.run("git", "fetch")
            self.assertNotIn("fake-secret", str(raised.exception))
        with patch.object(app.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 120)):
            with self.assertRaisesRegex(ValueError, "timed out"):
                app.run("git", "fetch")

    def test_bad_inputs_do_not_write(self):
        malformed = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 500, 1, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0\xff\0\0")) + chunk(b"IEND", b"")
        no_palette = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 3, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0\0")) + chunk(b"IEND", b"")
        for content in (b"", b"not an image", image()[:-1], malformed, no_palette, b"x" * (app.MAX_IMAGE + 1)):
            self.png.write_bytes(content)
            with self.assertRaises(ValueError):
                self.prepare()
        self.png.unlink()
        with self.assertRaises(ValueError):
            self.prepare()
        refs = subprocess.check_output(["git", "--git-dir", str(self.remote), "show-ref"], text=True, stderr=subprocess.DEVNULL) if subprocess.run(["git", "--git-dir", str(self.remote), "show-ref"], capture_output=True).returncode == 0 else ""
        self.assertEqual(refs, "")


if __name__ == "__main__":
    unittest.main()
