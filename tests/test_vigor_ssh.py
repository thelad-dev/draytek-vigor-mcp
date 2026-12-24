import tempfile
import unittest
from pathlib import Path

from vigor_ssh import load_config, strip_cli_output


class CliOutputTests(unittest.TestCase):
    def test_removes_echo_prompt_and_ansi(self):
        raw = "exec sysinfo\r\n\x1b[1mModel Name : Vigor167\x1b[0m\r\nvigor> "
        self.assertEqual(strip_cli_output(raw, "exec sysinfo"), "Model Name : Vigor167")

    def test_only_prompt_gives_empty_text(self):
        self.assertEqual(strip_cli_output("vigor> ", "exec sysinfo"), "")


class ConfigTests(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "env"
            path.write_text(text, encoding="utf-8")
            return load_config(path)

    def test_reads_host_port_and_login(self):
        cfg = self.load('# Kommentar\nVIGOR_HOST: 192.0.2.1\nVIGOR_PORT: 2222\nbeispiel: "geheim:mit:doppelpunkt"\n')
        self.assertEqual((cfg.host, cfg.port, cfg.username), ("192.0.2.1", 2222, "beispiel"))
        self.assertEqual(cfg.password, "geheim:mit:doppelpunkt")

    def test_missing_host_or_login_is_an_error(self):
        with self.assertRaises(ValueError):
            self.load('beispiel: "x"\n')
        with self.assertRaises(ValueError):
            self.load("VIGOR_HOST: 192.0.2.1\n")


if __name__ == "__main__":
    unittest.main()
