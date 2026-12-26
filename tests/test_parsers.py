import unittest

from parsers import parse_cfg_status, parse_dslinfo, parse_services, parse_sysinfo


class ParserTests(unittest.TestCase):
    def test_dslinfo_reads_text_and_numbers(self):
        out = parse_dslinfo(
            "Status : SHOWTIME\r\n"
            "Mode : VDSL2\r\n"
            "Downstream Line Rate : 109344 Kbps\r\n"
            "SNR Downstream : 9.5 dB\r\n"
            "SNR Upstream : n/a\r\n"
        )
        self.assertEqual(out["status"], "SHOWTIME")
        self.assertEqual(out["downstream_rate_kbps"], 109344.0)
        self.assertEqual(out["snr_downstream_db"], 9.5)
        self.assertEqual(out["snr_downstream_db_text"], "9.5 dB")
        self.assertEqual(out["snr_upstream_db"], "n/a")
        self.assertNotIn("upstream_rate_kbps", out)
        self.assertIsNone(out["annex"])

    def test_dslinfo_without_data(self):
        out = parse_dslinfo("")
        self.assertIsNone(out["status"])
        self.assertEqual(out["raw"], {})

    def test_sysinfo_keeps_colons_in_values(self):
        out = parse_sysinfo("Model Name : Vigor167\nBuild Time : 2024-01-02 10:11:12\n")
        self.assertEqual(out["model"], "Vigor167")
        self.assertEqual(out["build_time"], "2024-01-02 10:11:12")
        self.assertIsNone(out["firmware_version"])

    def test_services_skips_header_and_other_lines(self):
        out = parse_services("Proto Service Port\nTCP ssh 22\nUDP snmp 161\nTCP kurz\n")
        self.assertEqual(
            out,
            [
                {"protocol": "TCP", "service": "ssh", "port": "22"},
                {"protocol": "UDP", "service": "snmp", "port": "161"},
            ],
        )

    def test_cfg_status(self):
        self.assertEqual(
            parse_cfg_status("Profile version: 12 Status: saved\n"),
            {"profile_version": "12", "status": "saved"},
        )
        self.assertEqual(parse_cfg_status("nichts"), {})


if __name__ == "__main__":
    unittest.main()
