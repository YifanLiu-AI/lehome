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
        self.assertEqual(
            build_env({"DATA_ROOT": "/data"})["LEHOME_REPO_URL"],
            "https://github.com/YifanLiu-AI/lehome-challenge.git",
        )
        custom = {"LEHOME_REPO_URL": "file:///work/challenge"}
        self.assertEqual(
            build_env(custom)["LEHOME_REPO_URL"], custom["LEHOME_REPO_URL"]
        )

    def test_status_without_a_checkout(self):
        with (
            patch("lehome_cli.doctor.find_work_repo", return_value=None),
            patch("lehome_cli.doctor.ensure_runtime") as extract,
            patch.object(cli, "run_named_command") as dispatch,
        ):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(cli.main(["status"]), 0)
            self.assertIn("8/8", out.getvalue())
            self.assertIn("还没找到", out.getvalue())
            extract.assert_not_called()
            dispatch.assert_not_called()

    def test_status_in_a_checkout(self):
        from pathlib import Path
        from lehome_cli.doctor import format_status

        def fixture(path):
            return path.name in {"train_act.yaml", "train_dp.yaml", "trace_plan.py"}

        with (
            patch("lehome_cli.doctor.find_work_repo", return_value=Path("work")),
            patch("lehome_cli.doctor.bundle_root") as resources,
            patch.object(Path, "is_file", fixture),
        ):
            resources.return_value.joinpath.return_value.is_file.return_value = False
            report, status = format_status()
        self.assertEqual(status, 1)
        self.assertIn("0/8", report)
        self.assertIn("act, dp", report)
        self.assertNotIn("smolvla", report)
        self.assertIn("robotrace", report)

    def test_status_rejects_typo(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["status", "extra"]), 2)

    def test_menu_status_shortcut(self):
        with (
            patch("builtins.input", side_effect=["s", "0"]),
            patch("lehome_cli.menu._pause"),
            patch("lehome_cli.menu.format_status", return_value=("example status", 0)),
            patch("lehome_cli.menu.run_named_command") as run,
        ):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(cli.main(["menu"]), 0)
            self.assertIn("example status", out.getvalue())
            run.assert_not_called()

    def test_unreadable_competition_disk_does_not_block_status(self):
        from lehome_cli.runtime import find_work_repo

        with patch("lehome_cli.runtime.is_work_repo_root", side_effect=PermissionError):
            self.assertIsNone(find_work_repo({"DATA_ROOT": "/root/data"}))

    def test_unreadable_parent_still_lets_us_find_another_checkout(self):
        from pathlib import Path
        from lehome_cli.runtime import find_work_repo

        with patch("lehome_cli.runtime.is_work_repo_root", side_effect=[PermissionError, True]):
            found = find_work_repo({"DATA_ROOT": "/root/data"}, cwd=Path.cwd())
            self.assertEqual(found, Path.cwd().resolve() / "lehome-challenge")
