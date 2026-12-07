import io, json, platform, unittest
from contextlib import redirect_stdout, redirect_stderr
from rootcause import __version__, cli
from rootcause.core import RULES

SNAPSHOT = {
    'schema_version': '0.1', 'product': 'rootcause-linux-inspector', 'version': __version__,
    'captured_at': '2026-12-07T12:00:00+00:00', 'scope': 'linux-visible-environment',
    'platform': {'system': 'Linux', 'kernel': '6.8.0-test', 'architecture': 'x86_64'},
    'thresholds': {'warning': 80, 'critical': 95},
    'coverage': {'cpu': {'status': 'available', 'reason': 'Fuente local accesible'},
                 'security': {'status': 'unavailable', 'reason': 'Fuera de alcance en 0.1.0'}},
    'metrics': {'cpu_percent': 96.0, 'logical_cpu': 8, 'cpu_sample_ms': 200,
                'memory_used_percent': 50.0, 'memory_total_bytes': 2 * 1024 ** 3, 'memory_available_bytes': 1024 ** 3,
                'disk_used_percent': 10.0, 'disk_total_bytes': 1024 ** 4, 'disk_free_bytes': 900 * 1024 ** 3,
                'disk_scope': '/', 'visible_process_count': 312,
                'network_rx_bytes': 1024 ** 3, 'network_tx_bytes': 512 * 1024 ** 2},
    'findings': [{'id': 'cpu-pressure', 'severity': 'critical', 'evidence': 'CPU: 96.0%', 'recommendation': 'Repetir la captura.'}],
    'verdict': 'critical', 'assessment': 'partial',
}
PLAIN = cli.Painter(False)


class Parser(unittest.TestCase):
    def test_default_command_is_gui(self):
        self.assertIsNone(cli.build_parser().parse_args([]).command)

    def test_json_shortcut(self):
        self.assertEqual(cli.build_parser().parse_args(['status', '--json']).format, 'json')

    def test_text_is_default_format(self):
        self.assertEqual(cli.build_parser().parse_args(['status']).format, 'text')

    def test_export_requires_output(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            cli.build_parser().parse_args(['export'])

    def test_version_flag(self):
        out = io.StringIO()
        with self.assertRaises(SystemExit) as ctx, redirect_stdout(out):
            cli.build_parser().parse_args(['--version'])
        self.assertEqual(ctx.exception.code, 0)
        self.assertEqual(out.getvalue().strip(), f'rootcause-linux-inspector {__version__}')

    def test_every_command_is_reachable(self):
        for command in ('status', 'export', 'history', 'rules', 'coverage', 'gui'):
            argv = ['export', '-o', 'x.json'] if command == 'export' else [command]
            self.assertEqual(cli.build_parser().parse_args(argv).command, command)

    def test_help_documents_exit_codes(self):
        self.assertIn('códigos de salida', cli.build_parser().format_help())


class ExitCodes(unittest.TestCase):
    def test_nagios_mapping(self):
        self.assertEqual(cli.EXIT_BY_VERDICT, {'normal': 0, 'warning': 1, 'critical': 2, 'unknown': 3})


class Render(unittest.TestCase):
    def test_snapshot_text(self):
        text = cli.render_snapshot(SNAPSHOT, PLAIN)
        for expected in ('VEREDICTO CRITICAL', 'cpu-pressure', 'COBERTURA', 'unavailable', '96.0 %', '312'):
            self.assertIn(expected, text)
        self.assertNotIn('\033[', text)

    def test_snapshot_without_findings(self):
        clean = dict(SNAPSHOT, findings=[], verdict='normal')
        self.assertIn('ninguno en las reglas evaluadas', cli.render_snapshot(clean, PLAIN))

    def test_snapshot_without_metrics(self):
        empty = dict(SNAPSHOT, metrics={}, findings=[], verdict='unknown')
        self.assertIn('sin métricas', cli.render_snapshot(empty, PLAIN))

    def test_color_is_applied_when_requested(self):
        self.assertIn('\033[', cli.render_snapshot(SNAPSHOT, cli.Painter(True)))

    def test_history_text(self):
        text = cli.render_history([SNAPSHOT], PLAIN)
        self.assertIn('HISTORIAL (1', text)
        self.assertIn('CRITICAL', text)

    def test_empty_history_text(self):
        self.assertIn('Sin capturas guardadas', cli.render_history([], PLAIN))

    def test_rules_text_lists_every_rule(self):
        text = cli.render_rules(PLAIN)
        for rule in RULES:
            self.assertIn(rule['id'], text)

    def test_coverage_text(self):
        self.assertIn('security', cli.render_coverage(SNAPSHOT, PLAIN))

    def test_human_bytes(self):
        self.assertEqual(cli.human_bytes(512), '512 B')
        self.assertEqual(cli.human_bytes(1024), '1.0 KiB')
        self.assertEqual(cli.human_bytes(1024 ** 3), '1.0 GiB')
        self.assertEqual(cli.human_bytes(None), 'None')


class Color(unittest.TestCase):
    class Stream:
        def __init__(self, tty): self.tty = tty
        def isatty(self): return self.tty

    def test_never_and_always(self):
        self.assertFalse(cli.use_color(self.Stream(True), 'never'))
        self.assertTrue(cli.use_color(self.Stream(False), 'always'))

    def test_auto_requires_tty(self):
        self.assertFalse(cli.use_color(self.Stream(False), 'auto'))

    def test_no_color_env(self):
        import os
        os.environ['NO_COLOR'] = '1'
        try:
            self.assertFalse(cli.use_color(self.Stream(True), 'auto'))
        finally:
            del os.environ['NO_COLOR']


class Rules(unittest.TestCase):
    def test_json_payload_is_serializable(self):
        self.assertEqual(json.loads(json.dumps({'rules': list(RULES)}))['rules'][0]['id'], 'cpu-pressure')

    def test_rule_contract(self):
        for rule in RULES:
            self.assertEqual(set(rule), {'id', 'metric', 'label', 'surface', 'question', 'recommendation'})


class NonLinux(unittest.TestCase):
    @unittest.skipIf(platform.system() == 'Linux', 'comportamiento específico de plataformas no Linux')
    def test_status_fails_cleanly(self):
        err = io.StringIO()
        with redirect_stderr(err), redirect_stdout(io.StringIO()):
            code = cli.main(['status', '--no-store'])
        self.assertEqual(code, 1)
        self.assertIn('requiere Linux', err.getvalue())


class LinuxEndToEnd(unittest.TestCase):
    @unittest.skipUnless(platform.system() == 'Linux', 'Linux only')
    def test_status_json(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli.main(['status', '--no-store', '--json'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())['product'], 'rootcause-linux-inspector')

    @unittest.skipUnless(platform.system() == 'Linux', 'Linux only')
    def test_quiet_and_exit_code(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli.main(['status', '--no-store', '--quiet', '--exit-code'])
        self.assertEqual(out.getvalue(), '')
        self.assertIn(code, (0, 1, 2, 3))

    @unittest.skipUnless(platform.system() == 'Linux', 'Linux only')
    def test_invalid_thresholds_report_error(self):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(['status', '--no-store', '-w', '90', '-c', '80']), 1)

    @unittest.skipUnless(platform.system() == 'Linux', 'Linux only')
    def test_rules_command(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(['rules']), 0)
        self.assertIn('cpu-pressure', out.getvalue())


if __name__ == '__main__':
    unittest.main()
