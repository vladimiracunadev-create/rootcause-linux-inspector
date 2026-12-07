"""Colectores pasivos Linux. Nunca lee argumentos de procesos ni ejecuta comandos."""
import os, platform, shutil, time
from datetime import datetime, timezone
from pathlib import Path
from . import __version__
DEFAULTS = {"warning": 80, "critical": 95}
SAMPLE_MS_DEFAULT = 200
SCHEMA_VERSION = '0.1'
PRODUCT = 'rootcause-linux-inspector'
VERDICTS = ('normal', 'warning', 'critical', 'unknown')

# Catálogo publicado por `rootcause-linux-inspector rules`. Un identificador de regla
# es parte del contrato de evidencia: no se renombra ni se reutiliza entre versiones.
RULES = (
    {'id': 'cpu-pressure', 'metric': 'cpu_percent', 'label': 'CPU', 'surface': 'cpu',
     'question': '¿La CPU estaba saturada durante la ventana de muestreo?',
     'recommendation': 'Repetir la captura y revisar el consumo con las herramientas del sistema (top, htop, pidstat). No implica malware.'},
    {'id': 'memory-pressure', 'metric': 'memory_used_percent', 'label': 'RAM', 'surface': 'memory',
     'question': '¿La memoria disponible quedó por debajo del margen declarado?',
     'recommendation': 'Revisar los procesos con mayor residencia (ps, smem) y el uso de swap antes de concluir una fuga. No implica malware.'},
    {'id': 'storage-pressure', 'metric': 'disk_used_percent', 'label': 'Disco raíz', 'surface': 'storage',
     'question': '¿El sistema de archivos raíz está cerca de llenarse?',
     'recommendation': 'Localizar el crecimiento con du o ncdu antes de borrar nada; un disco lleno degrada servicios y registros. No implica malware.'},
)
RULE_METRICS = tuple(r['metric'] for r in RULES)


def validate_thresholds(warning, critical):
    if not (isinstance(warning, int) and isinstance(critical, int) and 1 <= warning < critical <= 100):
        raise ValueError("Se requiere 1 <= advertencia < crítico <= 100")
    return {"warning": warning, "critical": critical}

def cpu_times(text):
    parts = text.splitlines()[0].split()
    if parts[0] != 'cpu': raise ValueError('CPU aggregate missing')
    a = list(map(int, parts[1:9])) # guest fields already included in user/nice
    if len(a) < 4: raise ValueError('CPU fields missing')
    return sum(a), a[3] + (a[4] if len(a) > 4 else 0)

def cpu_percent(a, b):
    total, idle = b[0]-a[0], b[1]-a[1]
    if total <= 0 or not 0 <= idle <= total: raise ValueError('Invalid CPU interval')
    return round(100*(total-idle)/total, 1)

def memory(text):
    values = {}
    for line in text.splitlines():
        k, _, v = line.partition(':')
        if k in ('MemTotal', 'MemAvailable'):
            values[k] = int(v.split()[0])*1024
    total, free = values['MemTotal'], values['MemAvailable']
    if not 0 <= free <= total or total == 0: raise ValueError('Invalid RAM values')
    return {'total_bytes':total, 'available_bytes':free, 'used_percent':round(100*(total-free)/total,1)}

def evaluate(metrics, thresholds):
    findings=[]
    for rule in RULES:
        v=metrics.get(rule['metric'])
        if isinstance(v,(int,float)) and 0 <= v <= 100 and v >= thresholds['warning']:
            findings.append({'id':rule['id'],'severity':'critical' if v>=thresholds['critical'] else 'warning',
                             'evidence':f"{rule['label']}: {v}%",'recommendation':rule['recommendation']})
    evaluated=any(isinstance(metrics.get(k),(int,float)) and 0<=metrics[k]<=100 for k in RULE_METRICS)
    return findings, ('critical' if any(f['severity']=='critical' for f in findings) else 'warning' if findings else 'normal' if evaluated else 'unknown')

def capture(thresholds=None, sample_ms=SAMPLE_MS_DEFAULT):
    thresholds=validate_thresholds(**thresholds) if thresholds else DEFAULTS
    if not isinstance(sample_ms,int) or not 50 <= sample_ms <= 5000: raise ValueError('La ventana de muestreo debe estar entre 50 y 5000 ms')
    if platform.system()!='Linux': raise RuntimeError('Esta edición requiere Linux.')
    m={}; coverage={}
    def collect(key, fn):
        try: m.update(fn()); coverage[key]={'status':'available','reason':'Fuente local accesible'}
        except (OSError, ValueError, KeyError, IndexError, ZeroDivisionError) as exc: coverage[key]={'status':'unavailable','reason':type(exc).__name__}
    proc=Path('/proc')
    def cpu():
        a=cpu_times((proc/'stat').read_text());time.sleep(sample_ms/1000);b=cpu_times((proc/'stat').read_text())
        return {'cpu_percent':cpu_percent(a,b),'logical_cpu':os.cpu_count(),'cpu_sample_ms':sample_ms}
    def mem():
        r=memory((proc/'meminfo').read_text());return {'memory_used_percent':r['used_percent'],'memory_total_bytes':r['total_bytes'],'memory_available_bytes':r['available_bytes']}
    def disk():
        r=shutil.disk_usage('/');return {'disk_used_percent':round(r.used/r.total*100,1),'disk_total_bytes':r.total,'disk_free_bytes':r.free,'disk_scope':'/'}
    def processes():
        # Solo recuento visible, no nombres ni argumentos, y no sigue enlaces de procesos.
        return {'visible_process_count':sum(p.name.isdecimal() for p in proc.iterdir())}
    def network():
        rx=tx=0
        for line in (proc/'net/dev').read_text().splitlines()[2:]:
            iface, _, data=line.partition(':'); fields=data.split()
            if iface.strip()!='lo' and len(fields)>=16: rx+=int(fields[0]);tx+=int(fields[8])
        return {'network_rx_bytes':rx,'network_tx_bytes':tx}
    for k,fn in [('cpu',cpu),('memory',mem),('storage',disk),('processes',processes),('network',network)]: collect(k,fn)
    # Indicios, no certificación del entorno: los namespaces pueden ocultar recursos.
    crostini=Path('/dev/.cros_milestone').exists() or Path('/opt/google/cros-containers').exists()
    container=Path('/.dockerenv').exists() or Path('/run/.containerenv').exists() or bool(os.environ.get('container'))
    scope='crostini-detected' if crostini else 'container-detected' if container else 'linux-visible-environment'
    coverage['host_scope']={'status':'partial','reason':'Solo recursos visibles en el entorno Linux actual; /proc puede reflejar el host o la VM, no cuotas efectivas.'}
    coverage['security']={'status':'unavailable','reason':'No se inspeccionan kernel, persistencia, integridad ni registros protegidos en 0.1.0.'}
    f,v=evaluate(m,thresholds)
    return {'schema_version':SCHEMA_VERSION,'product':PRODUCT,'version':__version__,'captured_at':datetime.now(timezone.utc).isoformat(),'scope':scope,'platform':{'system':platform.system(),'kernel':platform.release(),'architecture':platform.machine()},'thresholds':thresholds,'coverage':coverage,'metrics':m,'findings':f,'verdict':v,'assessment':'partial'}
