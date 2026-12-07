"""Interfaz de línea de comandos. Texto legible por omisión, JSON cuando se pide."""
import argparse, json, os, sys
from . import __version__
from .core import DEFAULTS, PRODUCT, RULES, SAMPLE_MS_DEFAULT, capture, validate_thresholds
from .store import Store, export

PROG = 'rootcause-linux-inspector'
EPILOG = """\
códigos de salida:
  0   ejecución correcta (o veredicto normal con --exit-code)
  1   error de ejecución (o veredicto warning con --exit-code)
  2   veredicto critical con --exit-code
  3   veredicto unknown con --exit-code: ninguna regla pudo evaluarse

ejemplos:
  %(prog)s status                      captura y muestra el estado actual
  %(prog)s status --json               la misma captura como objeto JSON
  %(prog)s status -w 70 -c 90          umbrales solo para esta captura
  %(prog)s status --exit-code          para cron, Nagios o un chequeo de CI
  %(prog)s export -o evidencia.json    escribe la evidencia sin sobrescribir
  %(prog)s history -n 5                las cinco capturas más recientes
  %(prog)s rules                       reglas publicadas por este binario
  %(prog)s gui                         interfaz gráfica (requiere Tk)

El veredicto describe solo las reglas evaluadas: no certifica seguridad.
No usa red, no solicita privilegios y no modifica el equipo.
"""
EXIT_BY_VERDICT = {'normal': 0, 'warning': 1, 'critical': 2, 'unknown': 3}
SEVERITY_COLOR = {'normal': '\033[32m', 'warning': '\033[33m', 'critical': '\033[31m', 'unknown': '\033[90m'}
RESET, BOLD, DIM = '\033[0m', '\033[1m', '\033[2m'


def use_color(stream, flag):
    if flag == 'never': return False
    if flag == 'always': return True
    return stream.isatty() and not os.environ.get('NO_COLOR') and os.environ.get('TERM') != 'dumb'


def human_bytes(value):
    if not isinstance(value, (int, float)): return str(value)
    size = float(value)
    for unit in ('B', 'KiB', 'MiB', 'GiB', 'TiB', 'PiB'):
        if abs(size) < 1024 or unit == 'PiB': return f'{size:.0f} {unit}' if unit == 'B' else f'{size:.1f} {unit}'
        size /= 1024


class Painter:
    def __init__(self, enabled): self.enabled = enabled
    def __call__(self, text, code): return f'{code}{text}{RESET}' if self.enabled else text
    def bold(self, text): return self(text, BOLD)
    def dim(self, text): return self(text, DIM)
    def verdict(self, text, verdict): return self(text, BOLD + SEVERITY_COLOR.get(verdict, '')) if self.enabled else text


def render_snapshot(snapshot, paint):
    m, cov, out = snapshot.get('metrics', {}), snapshot.get('coverage', {}), []
    plat = snapshot.get('platform', {})
    thresholds = snapshot.get('thresholds', DEFAULTS)
    out.append(paint.bold(f"ROOTCAUSE · Linux Inspector {snapshot.get('version', '?')}"))
    out.append(f"Captura {snapshot.get('captured_at', '?')} · alcance {snapshot.get('scope', '?')}")
    out.append(paint.dim(f"{plat.get('system', '?')} {plat.get('kernel', '?')} · {plat.get('architecture', '?')}"))
    out.append('')
    verdict = snapshot.get('verdict', 'unknown')
    out.append('  '.join([paint.verdict(f'VEREDICTO {verdict.upper()}', verdict),
                          paint.dim(f"evaluación {snapshot.get('assessment', '?')} · umbrales {thresholds['warning']}/{thresholds['critical']} %")]))
    out.append('')
    out.append(paint.bold('RECURSOS'))
    rows = []
    if 'cpu_percent' in m:
        rows.append(('CPU', f"{m['cpu_percent']} %", f"{m.get('logical_cpu', '?')} CPU lógicas · muestra {m.get('cpu_sample_ms', SAMPLE_MS_DEFAULT)} ms"))
    if 'memory_used_percent' in m:
        rows.append(('RAM', f"{m['memory_used_percent']} %", f"{human_bytes(m.get('memory_available_bytes'))} disponibles de {human_bytes(m.get('memory_total_bytes'))}"))
    if 'disk_used_percent' in m:
        rows.append((f"Disco {m.get('disk_scope', '/')}", f"{m['disk_used_percent']} %", f"{human_bytes(m.get('disk_free_bytes'))} libres de {human_bytes(m.get('disk_total_bytes'))}"))
    if 'visible_process_count' in m:
        rows.append(('Procesos visibles', str(m['visible_process_count']), 'recuento, sin nombres ni argumentos'))
    if 'network_rx_bytes' in m:
        rows.append(('Red', f"rx {human_bytes(m['network_rx_bytes'])}", f"tx {human_bytes(m.get('network_tx_bytes'))} · contadores acumulados, no conexiones"))
    for label, value, note in rows or [('—', 'sin métricas', 'consulta la cobertura')]:
        out.append(f'  {label:<20} {value:>12}   ' + paint.dim(note))
    out.append('')
    findings = snapshot.get('findings', [])
    out.append(paint.bold(f'HALLAZGOS ({len(findings)})'))
    if not findings:
        out.append('  ' + paint.dim('ninguno en las reglas evaluadas; no certifica seguridad'))
    for f in findings:
        out.append(f"  {paint.verdict('[' + f['severity'].upper() + ']', f['severity'])} {f['id']}")
        out.append(f"      evidencia  {f['evidence']}")
        out.append(f"      acción     {f['recommendation']}")
    out.append('')
    out.append(paint.bold('COBERTURA'))
    for key, value in cov.items():
        out.append(f"  {key:<14} {value['status']:<12} " + paint.dim(value['reason']))
    out.append('')
    out.append(paint.dim('Un veredicto normal describe solo las reglas evaluadas. Una superficie no observable no equivale a ausencia de riesgo.'))
    return '\n'.join(out)


def render_history(records, paint):
    if not records: return 'Sin capturas guardadas. Ejecuta `' + PROG + ' status` para crear la primera.'
    noun = 'captura' if len(records) == 1 else 'capturas'
    out = [paint.bold(f'HISTORIAL ({len(records)} {noun}, de la más reciente a la más antigua)'), '']
    for index, s in enumerate(records, 1):
        verdict = s.get('verdict', 'unknown')
        out.append(f"  {index:>3}. {s.get('captured_at', '?'):<32} " + paint.verdict(verdict.upper().ljust(9), verdict) +
                   paint.dim(f" {len(s.get('findings', []))} hallazgos · evaluación {s.get('assessment', '?')}"))
    return '\n'.join(out)


def render_rules(paint):
    out = [paint.bold(f'REGLAS PUBLICADAS ({len(RULES)})'), '']
    for rule in RULES:
        out.append(f"  {paint.bold(rule['id']):<28} superficie {rule['surface']} · métrica {rule['metric']}")
        out.append(f"      pregunta   {rule['question']}")
        out.append(f"      severidad  warning al alcanzar el umbral de advertencia; critical al alcanzar el crítico")
        out.append('')
    out.append(paint.dim('Las reglas son heurísticas de presión de recursos, no detección de malware por firma.'))
    return '\n'.join(out)


def render_coverage(snapshot, paint):
    out = [paint.bold('COBERTURA DECLARADA'), '']
    for key, value in snapshot.get('coverage', {}).items():
        out.append(f"  {key:<14} {value['status']:<12} " + paint.dim(value['reason']))
    out.append('')
    out.append(paint.dim('available: inspeccionada · partial: parcial por diseño del entorno · unavailable: fuera de alcance en esta versión.'))
    return '\n'.join(out)


def build_parser():
    parent = argparse.ArgumentParser(add_help=False)
    fmt = parent.add_argument_group('salida')
    fmt.add_argument('-f', '--format', choices=('text', 'json'), default='text', help='formato de salida (por omisión: text)')
    fmt.add_argument('--json', dest='format', action='store_const', const='json', help='atajo de --format json')
    fmt.add_argument('--color', choices=('auto', 'always', 'never'), default='auto', help='color en la salida de texto (por omisión: auto; respeta NO_COLOR)')
    fmt.add_argument('-q', '--quiet', action='store_true', help='no escribir en la salida estándar; solo el código de salida')

    p = argparse.ArgumentParser(prog=PROG, formatter_class=argparse.RawDescriptionHelpFormatter,
                                description='Sensor forense local de recursos para estaciones Linux. Solo lectura: no usa red, no solicita privilegios y no modifica el equipo.',
                                epilog=EPILOG)
    p.add_argument('-V', '--version', action='version', version=f'{PROG} {__version__}')
    sub = p.add_subparsers(dest='command', metavar='comando')

    def add(name, help_text, parents=(parent,)):
        return sub.add_parser(name, parents=list(parents), help=help_text, description=help_text,
                              formatter_class=argparse.RawDescriptionHelpFormatter)

    status = add('status', 'Captura el estado actual y lo muestra.')
    status.add_argument('-o', '--output', metavar='ARCHIVO', help='escribir además la evidencia JSON en ARCHIVO (no sobrescribe)')
    status.add_argument('--no-store', action='store_true', help='no guardar la captura en el historial local')
    status.add_argument('--sample-ms', type=int, default=SAMPLE_MS_DEFAULT, metavar='MS', help=f'ventana de muestreo de CPU, 50-5000 ms (por omisión: {SAMPLE_MS_DEFAULT})')
    status.add_argument('-w', '--warning', type=int, metavar='PCT', help='umbral de advertencia solo para esta captura')
    status.add_argument('-c', '--critical', type=int, metavar='PCT', help='umbral crítico solo para esta captura')
    status.add_argument('--exit-code', action='store_true', help='devolver el veredicto como código de salida (0/1/2/3)')

    history = add('history', 'Lista las capturas guardadas en el historial local.')
    history.add_argument('-n', '--limit', type=int, metavar='N', help='mostrar solo las N capturas más recientes')
    history.add_argument('--clear', action='store_true', help='borrar el historial local (borrado lógico, no forense)')

    exportcmd = add('export', 'Captura y escribe la evidencia JSON en un archivo nuevo.')
    exportcmd.add_argument('-o', '--output', metavar='ARCHIVO', required=True, help='ruta de destino; falla si ya existe, para no pisar evidencia previa')
    exportcmd.add_argument('--no-store', action='store_true', help='no guardar la captura en el historial local')
    exportcmd.add_argument('--sample-ms', type=int, default=SAMPLE_MS_DEFAULT, metavar='MS', help='ventana de muestreo de CPU, 50-5000 ms')

    add('rules', 'Lista las reglas de detección publicadas por este binario.')
    coverage = add('coverage', 'Muestra qué superficies se inspeccionan y cuáles no.')
    coverage.add_argument('--no-store', action='store_true', help='no guardar la captura en el historial local')
    coverage.add_argument('--sample-ms', type=int, default=SAMPLE_MS_DEFAULT, metavar='MS', help='ventana de muestreo de CPU, 50-5000 ms')
    add('gui', 'Abre la interfaz gráfica local (requiere Tk).', parents=())
    return p


def thresholds_for(args, store):
    base = store.settings() if store else DEFAULTS.copy()
    warning = args.warning if getattr(args, 'warning', None) is not None else base['warning']
    critical = args.critical if getattr(args, 'critical', None) is not None else base['critical']
    return validate_thresholds(warning, critical)


def emit(text, args):
    if not args.quiet: print(text)


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    command = args.command or 'gui'
    if command == 'gui':
        from .gui import run
        run()
        return 0
    paint = Painter(use_color(sys.stdout, args.color) and args.format == 'text')
    try:
        if command == 'rules':
            emit(json.dumps({'product': PRODUCT, 'version': __version__, 'rules': list(RULES)}, ensure_ascii=False, indent=2)
                 if args.format == 'json' else render_rules(paint), args)
            return 0
        store = None if getattr(args, 'no_store', False) else Store()
        try:
            if command == 'history':
                if args.clear:
                    store.clear()
                    emit('Historial local borrado.', args)
                    return 0
                records = store.history()
                if args.limit is not None: records = records[:max(args.limit, 0)]
                emit(json.dumps(records, ensure_ascii=False, indent=2) if args.format == 'json' else render_history(records, paint), args)
                return 0
            snapshot = capture(thresholds_for(args, store), args.sample_ms)
            if getattr(args, 'output', None): export(args.output, snapshot)
            if store: store.add(snapshot)
            if command == 'coverage':
                emit(json.dumps(snapshot['coverage'], ensure_ascii=False, indent=2) if args.format == 'json' else render_coverage(snapshot, paint), args)
                return 0
            emit(json.dumps(snapshot, ensure_ascii=False, indent=2) if args.format == 'json' else render_snapshot(snapshot, paint), args)
            return EXIT_BY_VERDICT[snapshot['verdict']] if getattr(args, 'exit_code', False) else 0
        finally:
            if store: store.close()
    except (OSError, RuntimeError, ValueError, ImportError) as exc:
        print(f'{PROG}: {exc}', file=sys.stderr)
        return 1
