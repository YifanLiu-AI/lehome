"""Check the installed CLI and its embedded scripts without launching a shell."""
import contextlib
import io
import unittest
from unittest.mock import patch

from lehome_cli import __version__, cli
from lehome_cli.commands import COMMANDS, build_env
from lehome_cli.runtime import bundle_root, packaged_manifest
from hashlib import sha256


class Distribution(unittest.TestCase):
    def test_bundle_integrity(self):
        manifest = packaged_manifest()
        entries = manifest["files"]
        self.assertEqual(len(entries), manifest["file_count"])
        targets = {cmd.script_relpath for cmd in COMMANDS.values()}
        self.assertEqual({e["bundle_relpath"] for e in entries}, targets)
        self.assertEqual(len(entries), len(targets))
        for entry in entries:
            path = entry["bundle_relpath"]
            with self.subTest(script=path):
                body = bundle_root().joinpath(*path.split("/")).read_bytes()
                self.assertEqual(len(body), entry["size"])
                self.assertEqual(sha256(body).hexdigest(), entry["sha256"])

    def test_help_and_version(self):
        with patch.object(cli, "run_named_command") as dispatch:
            for option in ("--help", "version"):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(cli.main([option]), 0)
                self.assertIn(__version__, out.getvalue())
            dispatch.assert_not_called()

    def test_unknown_command_fails(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["no-such-command"]), 2)

    def test_command_forwarding(self):
        with patch.object(cli, "run_named_command", return_value=7) as run:
            self.assertEqual(cli.main(["step1", "path with spaces"]), 7)
            run.assert_called_once_with("step1", ["path with spaces"])

    def test_environment(self):
        self.assertEqual(build_env({"DATA_ROOT": "/data"})["LEHOME_REPO_URL"],
                         "https://github.com/YifanLiu-AI/lehome-challenge.git")
        custom = {"LEHOME_REPO_URL": "file:///work/challenge"}
        self.assertEqual(build_env(custom)["LEHOME_REPO_URL"], custom["LEHOME_REPO_URL"])
