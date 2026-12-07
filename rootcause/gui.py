"""Interfaz local: barra lateral y panel de detalle, sin servidor HTTP."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import __version__
from .core import capture
from .store import Store,export
BG='#101722'; PANEL='#192431'; FG='#e7edf5'; MUTED='#9fb0c5'; ACCENT='#56b7ef'
class App:
    def __init__(self,root):
        self.root=root;self.store=Store();self.snapshot=None;self.page='Resumen'
        root.title(f'RootCause | Linux Inspector {__version__}');root.geometry('1000x650');root.minsize(700,440);root.configure(bg=BG)
        style=ttk.Style();style.theme_use('clam');style.configure('TButton',padding=7,background=PANEL,foreground=FG);style.map('TButton',background=[('active','#28445b')]);style.configure('TEntry',fieldbackground=PANEL,foreground=FG)
        sidebar=tk.Frame(root,bg=PANEL,width=200);sidebar.pack(side='left',fill='y');sidebar.pack_propagate(False)
        tk.Label(sidebar,text='ROOTCAUSE',font=('Sans',16,'bold'),fg=ACCENT,bg=PANEL).pack(anchor='w',padx=16,pady=(22,0))
        tk.Label(sidebar,text='LINUX INSPECTOR',fg=MUTED,bg=PANEL).pack(anchor='w',padx=16,pady=(0,24))
        self.pages=('Resumen','Recursos','Procesos','Red','Cobertura','Historial','Configuración','Manual','Acerca')
        for index,name in enumerate(self.pages,1):
            ttk.Button(sidebar,text=f'{name}',command=lambda n=name:self.show(n)).pack(fill='x',padx=12,pady=3)
            root.bind(f'<Control-Key-{index}>',lambda e,n=name:self.show(n))
        self.main=tk.Frame(root,bg=BG);self.main.pack(side='right',fill='both',expand=True,padx=18,pady=16)
        top=tk.Frame(self.main,bg=BG);top.pack(fill='x');ttk.Button(top,text='Capturar  F5',command=self.refresh).pack(side='left');ttk.Button(top,text='Exportar JSON',command=self.export).pack(side='left',padx=8)
        self.status=tk.Label(top,text='Sin captura',bg=BG,fg=MUTED);self.status.pack(side='right');self.body=tk.Frame(self.main,bg=BG);self.body.pack(fill='both',expand=True,pady=14)
        root.bind('<F5>',lambda e:self.refresh());root.bind('<Control-e>',lambda e:self.export());root.protocol('WM_DELETE_WINDOW',self.close);self.show('Resumen')
    def close(self):self.store.close();self.root.destroy()
    def refresh(self):
        try:self.snapshot=capture(self.store.settings());self.store.add(self.snapshot);self.status.configure(text=self.snapshot['captured_at'][11:19]+' UTC');self.show(self.page)
        except Exception as e:messagebox.showerror('Error de captura',str(e))
    def export(self):
        if not self.snapshot:return messagebox.showinfo('RootCause','Primero captura o selecciona un informe.')
        p=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')]);
        if p:
            try:export(p,self.snapshot);messagebox.showinfo('RootCause','Evidencia exportada.')
            except OSError as e:messagebox.showerror('Exportación',str(e))
    def show(self,page):
        self.page=page
        for child in self.body.winfo_children():child.destroy()
        tk.Label(self.body,text=page,font=('Sans',23,'bold'),bg=BG,fg=FG).pack(anchor='w')
        if page=='Configuración':
            settings=self.store.settings();entries=[]
            for key,label in [('warning','Advertencia (%)'),('critical','Crítico (%)')]:
                tk.Label(self.body,text=label,bg=BG,fg=FG).pack(anchor='w',pady=(10,2));e=ttk.Entry(self.body);e.insert(0,str(settings[key]));e.pack(anchor='w');entries.append(e)
            def save():
                try:self.store.save(*(int(e.get()) for e in entries));messagebox.showinfo('RootCause','Configuración guardada; aplica en próxima captura.')
                except ValueError as e:messagebox.showerror('Umbrales',str(e))
            ttk.Button(self.body,text='Guardar',command=save).pack(anchor='w',pady=12);return
        if page=='Historial':
            records=self.store.history();lst=tk.Listbox(self.body,bg=PANEL,fg=FG,selectbackground='#28445b');lst.pack(fill='both',expand=True,pady=8)
            for s in records:lst.insert('end',s['captured_at']+'   '+s['verdict']+' / '+s['assessment'])
            def load():
                if lst.curselection():self.snapshot=records[lst.curselection()[0]];self.status.configure(text='Historial');self.show('Resumen')
            def clear():
                if messagebox.askyesno('Historial','¿Borrar el historial local?'):self.store.clear();self.show(page)
            ttk.Button(self.body,text='Abrir selección',command=load).pack(side='left');ttk.Button(self.body,text='Borrar historial',command=clear).pack(side='left',padx=8);return
        s=self.snapshot;lines=[]
        if page=='Manual':lines=['Diagnóstico primero. Intervención después.','F5 captura bajo demanda; Ctrl+E exporta; Ctrl+1…9 cambia de sección.','Las reglas CPU/RAM/disco son heurísticas de presión, no detección de malware.','Cobertura parcial: consulta las superficies inaccesibles.','En Crostini solo se inspecciona el entorno Linux visible.','No requiere sudo, no modifica el equipo y no usa red.']
        elif page=='Acerca':lines=[f'RootCause Linux Inspector · {__version__}','Apache-2.0 · Python estándar + Tk','Estación Linux / entorno visible. Sin telemetría.','Validación física pendiente.']
        elif not s:lines=['Aún no hay evidencia. Pulsa Capturar para comenzar.']
        elif page=='Resumen':
            colors={'normal':'#51c99b','warning':'#f4c66a','critical':'#ff7777','unknown':MUTED}
            tk.Label(self.body,text=s['verdict'].upper()+'   ·   COBERTURA '+s['assessment'].upper(),bg=PANEL,fg=colors[s['verdict']],font=('Sans',16,'bold'),padx=12,pady=12).pack(fill='x',pady=10)
            lines=[s['captured_at'],s['scope'],*(f"{f['severity'].upper()} · {f['evidence']} — {f['recommendation']}" for f in s['findings'])] or []
            for k,title in [('cpu_percent','CPU'),('memory_used_percent','RAM'),('disk_used_percent','Disco raíz')]:
                if k in s['metrics']:lines.append(f"{title}: {s['metrics'][k]} %")
            if not s['findings']:lines.append('Sin hallazgos en reglas evaluadas; no certifica seguridad.')
        elif page=='Cobertura':lines=[f"{k} · {v['status']}\n  {v['reason']}" for k,v in s['coverage'].items()]
        else:
            prefixes={'Recursos':('cpu','memory','disk','logical'),'Procesos':('visible_process',),'Red':('network',)}[page];lines=[f'{k}: {v}' for k,v in s['metrics'].items() if k.startswith(prefixes)] or ['Superficie no disponible; consulta Cobertura.']
        t=tk.Text(self.body,bg=PANEL,fg=FG,relief='flat',wrap='word',font=('Sans',11),padx=14,pady=12);t.pack(fill='both',expand=True,pady=8);t.insert('1.0','\n\n'.join(lines));t.configure(state='disabled')
def run():
    root=tk.Tk();App(root);root.mainloop()
