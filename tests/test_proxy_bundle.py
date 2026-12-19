from pathlib import Path
import shlex
import tempfile
import unittest
from unittest.mock import patch

from scripts.unified import mcp_installer


class ProxyBundleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="bundle test ")
        self.addCleanup(directory.cleanup)
        with patch.object(mcp_installer, "OUT", Path(directory.name)):
            self.bundle = mcp_installer.gen_http_proxy_linux(
                "sample", "python3 mcp_server.py", "/opt/tool"
            )

    def test_generated_app_is_valid_python(self):
        module = self.bundle / "http_proxy.py"
        compile(module.read_text(), str(module), "exec")

    def test_unit_runs_the_bundled_app_from_its_virtual_environment(self):
        unit = (self.bundle / "mcp-sample-proxy.service").read_text()
        settings = dict(line.split("=", 1) for line in unit.splitlines() if "=" in line)
        self.assertEqual(Path(settings["WorkingDirectory"]), self.bundle)
        command = shlex.split(settings["ExecStart"])
        self.assertEqual(Path(command[0]), self.bundle / ".venv/bin/gunicorn")
        self.assertIn("http_proxy:app", command)
