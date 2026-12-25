"""Local deployment safety checks; no SSH or live server access."""

from pathlib import Path
import platform
import subprocess
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent
REQUIRED = ("404.html", ".htaccess", "favicon.ico", "styles.css", "theme.js",
            "deployment-version.json", ".deployment-manifest", ".deployment-exchange")


class DeploymentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compiler = tempfile.TemporaryDirectory(prefix="arkr-compiler-")
        cls.binary = Path(cls.compiler.name) / "exchange"
        subprocess.run([
            "gcc", "-static", "-O2", "-Wall", "-Wextra", "-Werror",
            str(SCRIPTS / "hostinger-exchange.c"), "-o", str(cls.binary),
        ], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.compiler.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="arkr-deploy-")
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name).resolve()
        self.live = self.parent / "public_html"
        self.live.mkdir()
        (self.live / "keep").write_text("live")
        self.stage = self.parent / ".static-release-123-1"
        self.stage.mkdir()
        for name in REQUIRED:
            (self.stage / name).write_text("new")

    def exchange(self, root=None, stage=None):
        return subprocess.run([str(self.binary), str(root or self.live), str(stage or self.stage)],
                              capture_output=True, text=True)

    def cleanup(self, *args, root=None):
        return subprocess.run(["bash", str(SCRIPTS / "hostinger-cleanup.sh"),
                               str(root or self.live), *args], capture_output=True, text=True)

    def test_static_binary_and_actual_atomic_exchange_without_index(self):
        headers = subprocess.check_output(["readelf", "-l", str(self.binary)], text=True)
        self.assertNotIn("INTERP", headers)
        live_inode, staged_inode = self.live.stat().st_ino, self.stage.stat().st_ino
        result = self.exchange()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.live.stat().st_ino, staged_inode)
        self.assertEqual(self.stage.stat().st_ino, live_inode)
        self.assertEqual((self.live / "404.html").read_text(), "new")
        self.assertEqual((self.stage / "keep").read_text(), "live")

    def test_each_missing_staged_file_leaves_live_unchanged(self):
        for name in REQUIRED:
            with self.subTest(file=name):
                target = self.stage / name
                target.unlink()
                self.assertNotEqual(self.exchange().returncode, 0)
                self.assertEqual((self.live / "keep").read_text(), "live")
                target.write_text("new")

    def test_exchange_rejects_symlinks_and_invalid_paths(self):
        alias = self.parent / ".static-release-456-1"
        alias.symlink_to(self.stage, target_is_directory=True)
        self.assertNotEqual(self.exchange(stage=alias).returncode, 0)
        (self.stage / "404.html").unlink()
        (self.stage / "404.html").symlink_to(self.live / "keep")
        self.assertNotEqual(self.exchange().returncode, 0)
        self.assertNotEqual(self.exchange(root=self.parent).returncode, 0)
        self.assertEqual((self.live / "keep").read_text(), "live")

    def test_cleanup_guards_then_removes_all_releases_and_is_repeatable(self):
        other = self.parent / "unrelated"
        other.mkdir()
        (other / "keep").write_text("safe")
        old = self.parent / ".static-release-old"
        old.mkdir()
        alias = self.parent / ".static-release-link"
        alias.symlink_to(other, target_is_directory=True)
        (old / "nested-link").symlink_to(other, target_is_directory=True)
        self.assertNotEqual(self.cleanup("123-1").returncode, 0)  # Missing version.
        (self.live / "deployment-version.json").write_text('{"run":"123-10"}')
        self.assertNotEqual(self.cleanup("123-1").returncode, 0)
        self.assertTrue(self.stage.exists())
        self.assertTrue(old.exists())
        (self.live / "deployment-version.json").write_text('{"run":"123-1"}')
        result = self.cleanup("123-1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(old.exists())
        self.assertFalse(self.stage.exists())
        self.assertTrue(alias.is_symlink())
        self.assertEqual((other / "keep").read_text(), "safe")
        self.assertEqual((self.live / "keep").read_text(), "live")
        self.assertEqual(self.cleanup("123-1").returncode, 0)

    def test_manual_cleanup_needs_no_version(self):
        self.assertEqual(self.cleanup().returncode, 0)
        self.assertFalse(self.stage.exists())
        self.assertEqual(self.cleanup().returncode, 0)

    def test_cleanup_refuses_invalid_or_symlink_roots(self):
        self.assertNotEqual(self.cleanup(root=self.parent).returncode, 0)
        self.assertNotEqual(self.cleanup("").returncode, 0)
        alias = self.parent / "alias"
        alias.symlink_to(self.parent, target_is_directory=True)
        self.assertNotEqual(self.cleanup(root=alias / "public_html").returncode, 0)
        self.live.rename(self.parent / "real-live")
        self.live.symlink_to(self.parent / "real-live", target_is_directory=True)
        self.assertNotEqual(self.cleanup().returncode, 0)
        self.assertTrue(self.stage.exists())

    def test_preflight_checks_architecture(self):
        command = ["bash", str(SCRIPTS / "hostinger-preflight.sh"), str(self.live)]
        if platform.machine() in ("x86_64", "aarch64"):
            self.assertEqual(subprocess.run(command + [platform.machine()], capture_output=True).returncode, 0)
        self.assertNotEqual(subprocess.run(command + ["wrong-architecture"], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
