'''
1.- No esta agregado aqui el script de la base de datos para yo poderlo copiar y pegar en xampp 
y crear la base de para poder continuar con la revisión y hacer pruebas.
'''
#Regina sube el proyecto
# EQUIPO 4 - ESCUELA PRIMARIA NEZAHUALCOYOTL - SOLO AZULES - SERIO + KPIs + ANIMACIONES
# Portable: MySQL si hay XAMPP, si no SQLite escuela.db

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date
import os, sqlite3

try:
    import mysql.connector; TIENE_MYSQL=True
except: TIENE_MYSQL=False
try:
    import fitz; TIENE_FITZ=True
except: TIENE_FITZ=False; fitz=None
try:
    from PIL import Image, ImageTk; TIENE_PIL=True
except: TIENE_PIL=False; Image=None; ImageTk=None

BASE_DIR=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
RUTA_GLOSARIO=os.path.join(BASE_DIR,"glosario.pdf"); RUTA_DB=os.path.join(BASE_DIR,"escuela.db")
GRADOS=["Primero","Segundo","Tercero","Cuarto","Quinto","Sexto"]

# ===== DB PORTABLE =====
MODO="sqlite"; con=None; cur=None
if TIENE_MYSQL:
    try:
        ct=mysql.connector.connect(host="localhost",user="root",password="",port=3306,connection_timeout=2)
        cct=ct.cursor(); cct.execute("CREATE DATABASE IF NOT EXISTS primarianezhahualcoyotl"); ct.commit(); cct.close(); ct.close()
        con=mysql.connector.connect(host="localhost",user="root",password="",database="primarianezhahualcoyotl",port=3306); cur=con.cursor(); MODO="mysql"
    except: con=None
if con is None:
    con=sqlite3.connect(RUTA_DB); cur=con.cursor(); MODO="sqlite"
def Q(s): return s.replace("%s","?") if MODO=="sqlite" else s
def db_execute(sql, params=()):
    cur.execute(Q(sql), params); return cur
def db_commit():
    try: con.commit()
    except: pass
if MODO=="mysql":
    db_execute("CREATE TABLE IF NOT EXISTS docentes (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100) UNIQUE, grado VARCHAR(50), tipo VARCHAR(20) DEFAULT 'Titular')")
    db_execute("CREATE TABLE IF NOT EXISTS directores (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100) UNIQUE)")
    db_execute("CREATE TABLE IF NOT EXISTS alumnos (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100), grado VARCHAR(50), estado VARCHAR(50))")
    db_execute("CREATE TABLE IF NOT EXISTS asistencia (alumno VARCHAR(100), grado VARCHAR(50), retardos INT DEFAULT 0, faltas INT DEFAULT 0, PRIMARY KEY(alumno, grado))")
    db_execute("CREATE TABLE IF NOT EXISTS incidencias (id INT AUTO_INCREMENT PRIMARY KEY, alumno VARCHAR(100), grado VARCHAR(50), motivo VARCHAR(255), fecha VARCHAR(20), docente VARCHAR(100))")
    db_execute("CREATE TABLE IF NOT EXISTS pendientes (id INT AUTO_INCREMENT PRIMARY KEY, texto VARCHAR(255))")
else:
    db_execute("CREATE TABLE IF NOT EXISTS docentes (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE, grado TEXT, tipo TEXT DEFAULT 'Titular')")
    db_execute("CREATE TABLE IF NOT EXISTS directores (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE)")
    db_execute("CREATE TABLE IF NOT EXISTS alumnos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, grado TEXT, estado TEXT)")
    db_execute("CREATE TABLE IF NOT EXISTS asistencia (alumno TEXT, grado TEXT, retardos INTEGER DEFAULT 0, faltas INTEGER DEFAULT 0, PRIMARY KEY(alumno, grado))")
    db_execute("CREATE TABLE IF NOT EXISTS incidencias (id INTEGER PRIMARY KEY AUTOINCREMENT, alumno TEXT, grado TEXT, motivo TEXT, fecha TEXT, docente TEXT)")
    db_execute("CREATE TABLE IF NOT EXISTS pendientes (id INTEGER PRIMARY KEY AUTOINCREMENT, texto TEXT)")
db_commit()
def inicializar():
    db_execute("SELECT COUNT(*) FROM docentes")
    if cur.fetchone()[0]==0:
        for n,g in [("Prof. Maria Lopez","Primero"),("Prof. Juan Perez","Segundo"),("Prof. Ana Torres","Tercero"),("Prof. Carlos Ruiz","Cuarto"),("Prof. Fernanda Gomez","Quinto"),("Prof. Luis Mendoza","Sexto")]:
            try: db_execute("INSERT INTO docentes (nombre, grado, tipo) VALUES (%s,%s,'Titular')",(n,g))
            except: pass
    db_execute("SELECT COUNT(*) FROM directores")
    if cur.fetchone()[0]==0:
        try: db_execute("INSERT INTO directores (nombre) VALUES (%s)",("Director General",))
        except: pass
    db_execute("SELECT COUNT(*) FROM alumnos")
    if cur.fetchone()[0]==0:
        noms=["Juan Perez","Ana Lopez","Carlos Garcia","Maria Hernandez","Luis Torres","Sofia Ramirez","Jorge Cruz","Fernanda Diaz","Pedro Morales","Valeria Ortiz"]
        for g in GRADOS:
            for n in noms:
                db_execute("INSERT INTO alumnos (nombre, grado, estado) VALUES (%s,%s,%s)",(n,g,"✅ Asistencia"))
                try: db_execute("INSERT OR IGNORE INTO asistencia (alumno, grado) VALUES (%s,%s)" if MODO=="sqlite" else "INSERT IGNORE INTO asistencia (alumno, grado) VALUES (%s,%s)",(n,g))
                except: pass
    db_execute("SELECT COUNT(*) FROM pendientes")
    if cur.fetchone()[0]==0:
        for p in ["Revisar 3 reportes","Aprobar asistencia","Firmar boletas","Junta padres 10am","Honores lunes - Sexto"]: db_execute("INSERT INTO pendientes (texto) VALUES (%s)",(p,))
    db_commit()
inicializar()
def get_docentes():
    db_execute("SELECT nombre, grado, tipo FROM docentes"); return cur.fetchall()
def get_docentes_dict(): return {n:g for n,g,t in get_docentes()}
def get_directores():
    db_execute("SELECT nombre FROM directores"); return [r[0] for r in cur.fetchall()]
def get_alumnos(g):
    db_execute("SELECT nombre, grado, estado FROM alumnos WHERE grado=%s",(g,)); return [[a,b,c] for a,b,c in cur.fetchall()]
def get_todos_alumnos():
    db_execute("SELECT nombre, grado, estado FROM alumnos"); return cur.fetchall()
def get_contador(g,a):
    db_execute("SELECT retardos, faltas FROM asistencia WHERE alumno=%s AND grado=%s",(a,g)); r=cur.fetchone(); return {"retardos":r[0],"faltas":r[1]} if r else {"retardos":0,"faltas":0}
def set_estado(a,g,e):
    db_execute("UPDATE alumnos SET estado=%s WHERE nombre=%s AND grado=%s",(e,a,g)); db_commit()
def set_contador(a,g,ret,fal):
    db_execute("UPDATE asistencia SET retardos=%s, faltas=%s WHERE alumno=%s AND grado=%s",(ret,fal,a,g)); db_commit()
def get_pendientes():
    db_execute("SELECT id, texto FROM pendientes"); return cur.fetchall()
def add_pendiente(t):
    db_execute("INSERT INTO pendientes (texto) VALUES (%s)",(t,)); db_commit()
def del_pendiente(pid):
    db_execute("DELETE FROM pendientes WHERE id=%s",(pid,)); db_commit()
def update_pendiente(pid,t):
    db_execute("UPDATE pendientes SET texto=%s WHERE id=%s",(t,pid)); db_commit()
def get_incidencias():
    db_execute("SELECT alumno, grado, motivo, fecha, docente FROM incidencias"); return cur.fetchall()
def add_incidencia(a,g,m,f,d):
    db_execute("INSERT INTO incidencias (alumno, grado, motivo, fecha, docente) VALUES (%s,%s,%s,%s,%s)",(a,g,m,f,d)); db_commit()

# ===== SOLO AZULES =====
NAVY="#0B2447"; NAVY2="#19376D"; SLATE="#1E3A5F"; GRIS_BG="#EFF6FF"; GRIS_LINE="#BFDBFE"; BLANCO="white"
AZUL_SERIO="#1E40AF"; TEAL="#0E7490"; VERDE="#2563EB"; ROJO="#1E3A8A"; AMBAR="#3B82F6"; GRIS_TEXTO="#475569"
AZUL_CLARO="#60A5FA"; AZUL_PASTEL="#93C5FD"; AZUL_MEDIO="#1D4ED8"
COLORES_GRADOS=["#0B2447","#19376D","#1E40AF","#2563EB","#3B82F6","#60A5FA"]
FUENTE_TITULO=("Segoe UI",20,"bold"); FUENTE_SUB=("Segoe UI",13,"bold"); FUENTE_NORMAL=("Segoe UI",11); FUENTE_KPI=("Segoe UI",28,"bold")

def animar_conteo(lbl, valor_final, sufijo=""):
    cur_val=[0]; paso=max(1, valor_final//20) if valor_final>0 else 1
    def loop():
        if cur_val[0] < valor_final:
            cur_val[0]=min(valor_final, cur_val[0]+paso); lbl.config(text=f"{cur_val[0]}{sufijo}"); lbl.after(35, loop)
        else: lbl.config(text=f"{valor_final}{sufijo}")
    loop()
def animar_barra(barra, pct_final):
    cur=[0]
    def loop():
        if cur[0] < pct_final:
            cur[0]=min(pct_final, cur[0]+0.06); barra.place(x=0, y=0, relwidth=max(cur[0],0.03), relheight=1); barra.after(30, loop)
        else: barra.place(x=0, y=0, relwidth=max(pct_final,0.03), relheight=1)
    loop()

root=tk.Tk(); root.title(f"ESCUELA PRIMARIA NEZAHUALCOYOTL | Sistema de Gestión [{MODO.upper()}]"); root.configure(bg=GRIS_BG)
try: root.state('zoomed')
except: root.attributes('-zoomed', True)
root.geometry("1250x720"); root.minsize(1000,620)
main=tk.Frame(root, bg=GRIS_BG); main.pack(fill="both", expand=True)
docente_grado_map=get_docentes_dict(); lista_directores=get_directores()

# ===== LOGIN SOLO AZULES =====
login_frame=tk.Frame(main, bg=NAVY); director_frame=tk.Frame(main, bg=GRIS_BG); docente_frame=tk.Frame(main, bg=GRIS_BG)
login_frame.pack(fill="both", expand=True)
panel_izq=tk.Frame(login_frame, bg=NAVY, width=520); panel_izq.pack(side="left", fill="y"); panel_izq.pack_propagate(False)
tk.Label(panel_izq, text="ESCUELA PRIMARIA", bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",11,"bold")).pack(anchor="w", padx=42, pady=(48,6))
tk.Label(panel_izq, text="NEZAHUALCÓYOTL", bg=NAVY, fg=BLANCO, font=("Segoe UI",32,"bold")).pack(anchor="w", padx=42)
tk.Label(panel_izq, text="Sistema de Gestión Escolar", bg=NAVY, fg="#DBEAFE", font=("Segoe UI",14)).pack(anchor="w", padx=42, pady=(6,28))
tk.Frame(panel_izq, bg=AZUL_CLARO, height=3, width=80).pack(anchor="w", padx=42, pady=(0,28))
for titulo, desc in [("Asistencia","Control diario por grado, retardos y faltas"),("Conducta","Reportes y seguimiento de incidencias"),("Dirección","Pendientes, docentes y reportes en un solo lugar")]:
    f=tk.Frame(panel_izq, bg=NAVY); f.pack(fill="x", padx=42, pady=10)
    tk.Label(f, text="▸  "+titulo, bg=NAVY, fg=BLANCO, font=("Segoe UI",13,"bold")).pack(anchor="w")
    tk.Label(f, text=desc, bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",11)).pack(anchor="w")
tk.Label(panel_izq, text=f"© 2026  •  Modo {MODO.upper()}  •  Ciclo Escolar 2025-2026", bg=NAVY, fg="#93C5FD", font=("Segoe UI",10)).pack(side="bottom", padx=42, pady=28, anchor="w")
panel_der=tk.Frame(login_frame, bg=BLANCO); panel_der.pack(side="left", fill="both", expand=True)
centro=tk.Frame(panel_der, bg=BLANCO, padx=48, pady=20); centro.place(relx=0.5, rely=0.5, anchor="center", width=440)
tk.Label(centro, text="Bienvenido", bg=BLANCO, fg=NAVY, font=("Segoe UI",26,"bold")).pack(anchor="w")
tk.Label(centro, text="Inicia sesión para continuar", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",12)).pack(anchor="w", pady=(2,24))
usuario_var=tk.StringVar(value="Selecciona tu usuario"); usuario_real=tk.StringVar(value=""); nombre_seleccionado=tk.StringVar(value=""); recordar_var=tk.BooleanVar(value=False)
tk.Label(centro, text="USUARIO", bg=BLANCO, fg=SLATE, font=("Segoe UI",10,"bold")).pack(anchor="w", pady=(0,6))
combo_container=tk.Frame(centro, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); combo_container.pack(fill="x", ipady=10, pady=(0,16))
lbl_selected=tk.Label(combo_container, textvariable=usuario_var, bg=BLANCO, anchor="w", font=("Segoe UI",11), fg=SLATE, padx=12); lbl_selected.pack(side="left", fill="both", expand=True)
tk.Label(combo_container, text="▼", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10), padx=10).pack(side="right")
dropdown=None
def refrescar_listas_login():
    global docente_grado_map, lista_directores
    docente_grado_map=get_docentes_dict(); lista_directores=get_directores()
def toggle_dropdown(event=None):
    global dropdown
    refrescar_listas_login()
    if dropdown is not None and dropdown.winfo_exists():
        dropdown.destroy(); dropdown=None; return
    dropdown=tk.Toplevel(root); dropdown.overrideredirect(True); dropdown.configure(bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1)
    x=combo_container.winfo_rootx(); y=combo_container.winfo_rooty()+combo_container.winfo_height()+4; w=combo_container.winfo_width()
    total=len(lista_directores)+len(docente_grado_map); h=58*max(total,1)+8
    dropdown.geometry(f"{w}x{h}+{x}+{y}")
    def sel(rol,nombre,texto):
        usuario_var.set(texto); usuario_real.set(rol); nombre_seleccionado.set(nombre)
        try: dropdown.destroy()
        except: pass
    def celda(rol,nombre,txt):
        op=tk.Frame(dropdown, bg=BLANCO, padx=12, pady=10); op.pack(fill="x", padx=2, pady=1)
        op.bind("<Enter>", lambda e: op.config(bg=GRIS_BG)); op.bind("<Leave>", lambda e: op.config(bg=BLANCO))
        lbl=tk.Label(op, text=txt, bg=BLANCO, font=("Segoe UI",11), fg=NAVY, anchor="w"); lbl.pack(side="left", fill="x", expand=True)
        for wd in [op,lbl]: wd.bind("<Button-1>", lambda e,r=rol,n=nombre,t=txt: sel(r,n,t))
    for d in lista_directores: celda("director",d,f"{d}  •  Director")
    for doc,gr in docente_grado_map.items(): celda("docente",doc,f"{doc}  •  {gr}°")
combo_container.bind("<Button-1>", toggle_dropdown); lbl_selected.bind("<Button-1>", toggle_dropdown)
tk.Label(centro, text="CONTRASEÑA", bg=BLANCO, fg=SLATE, font=("Segoe UI",10,"bold")).pack(anchor="w", pady=(0,6))
pass_frame=tk.Frame(centro, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); pass_frame.pack(fill="x", ipady=10, pady=(0,14))
entry_pass=tk.Entry(pass_frame, bd=0, bg=BLANCO, font=("Segoe UI",11), fg=SLATE, show="•"); entry_pass.insert(0,"123"); entry_pass.pack(side="left", fill="x", expand=True, padx=12)
mostrar=[False]
#Regina 
def toggle_ojo():
    mostrar[0]=not mostrar[0]; entry_pass.config(show="" if mostrar[0] else "•"); btn_ojo.config(text="Ocultar" if mostrar[0] else "Mostrar")
btn_ojo=tk.Button(pass_frame, text="Mostrar", bg=BLANCO, fg=AZUL_SERIO, bd=0, font=("Segoe UI",10,"bold"), command=toggle_ojo); btn_ojo.pack(side="right", padx=10)
tk.Checkbutton(centro, text="Recordarme en este equipo", variable=recordar_var, bg=BLANCO, fg=SLATE, font=("Segoe UI",11), activebackground=BLANCO, bd=0).pack(anchor="w", pady=(2,18))
btn_acceso=tk.Button(centro, text="Iniciar sesión", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",12,"bold"), pady=13, cursor="hand2", command=lambda: login()); btn_acceso.pack(fill="x", pady=(2,14))
btn_acceso.bind("<Enter>", lambda e: btn_acceso.config(bg=AZUL_SERIO)); btn_acceso.bind("<Leave>", lambda e: btn_acceso.config(bg=NAVY))
tk.Label(centro, text="Contraseña general para demostración: 123", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10)).pack(pady=(6,0))
tk.Label(centro, text="Si el usuario no aparece, pídele al Director que lo agregue en Docentes.", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10), wraplength=360, justify="left").pack(pady=(8,0), anchor="w")

def crear_sidebar(principal, botones, comando_salir):
    sidebar=tk.Frame(principal, bg=NAVY, width=260); sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)
    tk.Label(sidebar, text="NEZAHUALCÓYOTL", bg=NAVY, fg=BLANCO, font=("Segoe UI",13,"bold")).pack(anchor="w", padx=20, pady=(20,2))
    tk.Label(sidebar, text="Primaria  •  Gestión Escolar", bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",10)).pack(anchor="w", padx=20, pady=(0,18))
    tk.Frame(sidebar, bg=NAVY2, height=1).pack(fill="x", padx=20, pady=(0,12))
    for txt, cmd in botones:
        b=tk.Button(sidebar, text=f"  {txt}", bg=NAVY, fg="#DBEAFE", bd=0, anchor="w", padx=20, pady=12, font=("Segoe UI",11), activebackground=NAVY2, command=cmd)
        b.pack(fill="x", pady=1)
        b.bind("<Enter>", lambda e, btn=b: btn.config(bg=NAVY2, fg=BLANCO))
        b.bind("<Leave>", lambda e, btn=b: btn.config(bg=NAVY, fg="#DBEAFE"))
    tk.Frame(sidebar, bg=NAVY2, height=1).pack(side="bottom", fill="x", padx=20, pady=12)
    tk.Label(sidebar, text=f"Usuario: {nombre_seleccionado.get()}", bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",10), wraplength=220, justify="left").pack(side="bottom", anchor="w", padx=20, pady=(0,4))
    tk.Button(sidebar, text="Cerrar sesión", bg=NAVY2, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, command=comando_salir).pack(side="bottom", fill="x", padx=20, pady=(0,18))
    return sidebar

def dialogo_acoplado(titulo, mensaje):
    win=tk.Toplevel(root); win.geometry("380x200"); win.configure(bg=BLANCO); win.transient(root); win.grab_set()
    tk.Label(win, text=titulo, bg=BLANCO, font=("Segoe UI",14,"bold"), fg=NAVY).pack(pady=18)
    tk.Label(win, text=mensaje, bg=BLANCO, font=("Segoe UI",11), wraplength=320, justify="center").pack(pady=8)
    tk.Button(win, text="Aceptar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=8, padx=24, command=win.destroy).pack(pady=14)

def get_kpis_globales():
    todos=get_todos_alumnos(); total=len(todos)
    asist=sum(1 for _,_,e in todos if "Asistencia" in e); faltas=sum(1 for _,_,e in todos if "Falta" in e); retardos=sum(1 for _,_,e in todos if "Retardo" in e)
    pct=int((asist/total*100)) if total else 0
    db_execute("SELECT COUNT(*) FROM docentes"); n_doc=cur.fetchone()[0]
    db_execute("SELECT COUNT(*) FROM pendientes"); n_pen=cur.fetchone()[0]
    db_execute("SELECT COUNT(*) FROM incidencias"); n_rep=cur.fetchone()[0]
    db_execute("SELECT COUNT(*) FROM directores"); n_dir=cur.fetchone()[0]
    return {"total":total,"asist":asist,"faltas":faltas,"retardos":retardos,"pct":pct,"docentes":n_doc,"pendientes":n_pen,"reportes":n_rep,"directores":n_dir}

# ===== DASHBOARD 8 KPIs SOLO AZULES =====
def crear_dashboard(parent, titulo_dashboard="Panel General"):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=12)
    tk.Label(header, text=titulo_dashboard, bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    tk.Label(header, text=f"{date.today()}  •  {nombre_seleccionado.get()}", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    k=get_kpis_globales()
    fila1=tk.Frame(parent, bg=GRIS_BG); fila1.pack(fill="x", padx=20, pady=4)
    fila2=tk.Frame(parent, bg=GRIS_BG); fila2.pack(fill="x", padx=20, pady=4)
    def kpi_card(padre, titulo, valor, subtitulo, color, sufijo=""):
        card=tk.Frame(padre, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=14)
        card.pack(side="left", fill="both", expand=True, padx=8)
        tk.Frame(card, bg=color, height=3).pack(fill="x", pady=(0,10))
        tk.Label(card, text=titulo.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold")).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=FUENTE_KPI); lbl.pack(anchor="w", pady=(4,2)); animar_conteo(lbl, valor, sufijo)
        tk.Label(card, text=subtitulo, bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10)).pack(anchor="w")
        fondo_bar=tk.Frame(card, bg=GRIS_LINE, height=6); fondo_bar.pack(fill="x", pady=(10,0))
        bar=tk.Frame(fondo_bar, bg=color, height=6); bar.place(x=0, y=0, relheight=1)
        pct=(valor/max(k["total"],1)) if titulo not in ["% Asistencia","Docentes","Pendientes","Reportes"] else (valor/100 if titulo=="% Asistencia" else 0.7)
        animar_barra(bar, pct)
        card.bind("<Enter>", lambda e: card.config(highlightbackground=color, highlightthickness=2))
        card.bind("<Leave>", lambda e: card.config(highlightbackground=GRIS_LINE, highlightthickness=1))
        return card
    kpi_card(fila1, "Total Alumnos", k["total"], f"En {len(GRADOS)} grados de primaria", NAVY)
    kpi_card(fila1, "Asistencia Hoy", k["asist"], "Alumnos presentes", AZUL_SERIO)
    kpi_card(fila1, "Faltas", k["faltas"], "Requieren seguimiento", NAVY2)
    kpi_card(fila1, "Retardos", k["retardos"], "3 retardos = 1 falta", AMBAR)
    kpi_card(fila2, "% Asistencia", k["pct"], "Meta: 95% o más", AZUL_MEDIO, sufijo="%")
    kpi_card(fila2, "Docentes", k["docentes"], "Plantilla activa", TEAL)
    kpi_card(fila2, "Pendientes", k["pendientes"], "Tareas de Dirección", AZUL_CLARO)
    kpi_card(fila2, "Reportes", k["reportes"], "Incidencias registradas", NAVY2)
    resumen=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); resumen.pack(fill="both", expand=True, padx=28, pady=12)
    tk.Label(resumen, text="Asistencia por grado", bg=BLANCO, fg=NAVY, font=("Segoe UI",13,"bold")).pack(anchor="w", padx=18, pady=(14,8))
    for i,g in enumerate(GRADOS):
        alumnos=get_alumnos(g); total_g=len(alumnos); asist_g=sum(1 for _,_,e in alumnos if "Asistencia" in e); pct_g=(asist_g/total_g*100) if total_g else 0
        row=tk.Frame(resumen, bg=BLANCO); row.pack(fill="x", padx=18, pady=4)
        tk.Label(row, text=f"{g}°", bg=BLANCO, fg=NAVY, font=("Segoe UI",11,"bold"), width=12, anchor="w").pack(side="left")
        tk.Label(row, text=f"{asist_g}/{total_g}", bg=BLANCO, fg=SLATE, font=("Segoe UI",11), width=10).pack(side="left")
        fondo=tk.Frame(row, bg=GRIS_LINE, height=10); fondo.pack(side="left", fill="x", expand=True, padx=8)
        bar=tk.Frame(fondo, bg=COLORES_GRADOS[i], height=10); bar.place(x=0, y=0, relheight=1); animar_barra(bar, pct_g/100)
        tk.Label(row, text=f"{int(pct_g)}%", bg=BLANCO, fg=NAVY, font=("Segoe UI",11,"bold"), width=6).pack(side="left")
    tk.Label(parent, text="Usa el menú de la izquierda para ver Pendientes, Grados, Reportes, Buscar, Docentes y Glosario.", bg=GRIS_BG, fg=GRIS_TEXTO, font=("Segoe UI",10)).pack(pady=(0,10))


#abril quito en la leyenda de pendientes (mysql)
def crear_vista_pendientes(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text="Pendientes  •  Dirección", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    tk.Label(header, text=f"{date.today()}  •  {nombre_seleccionado.get()}", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    k=get_kpis_globales(); mini=tk.Frame(parent, bg=GRIS_BG); mini.pack(fill="x", padx=20, pady=(0,6))
    for titulo, valor, color in [("Pendientes activos", k["pendientes"], AZUL_SERIO), ("Reportes", k["reportes"], NAVY2), ("Docentes", k["docentes"], NAVY)]:
        card=tk.Frame(mini, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); card.pack(side="left", fill="both", expand=True, padx=8)
        tk.Label(card, text=titulo.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold")).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=("Segoe UI",20,"bold")); lbl.pack(anchor="w"); animar_conteo(lbl, valor)
    form=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=12); form.pack(fill="x", padx=28, pady=(6,10))
    tk.Label(form, text="Nuevo pendiente", bg=BLANCO, fg=NAVY, font=("Segoe UI",11,"bold")).pack(side="left")
    e_nuevo=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", bg=BLANCO, fg=SLATE); e_nuevo.pack(side="left", padx=12, fill="x", expand=True, ipady=6)
    def agregar():
        if not e_nuevo.get().strip(): messagebox.showwarning("Aviso","Escribe un pendiente primero"); return
        add_pendiente(e_nuevo.get().strip()); e_nuevo.delete(0, tk.END); refrescar(); dialogo_acoplado("Guardado", "Pendiente agregado correctamente")
    tk.Button(form, text="Agregar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=18, pady=8, cursor="hand2", command=agregar).pack(side="left", padx=4)
    e_nuevo.bind("<Return>", lambda e: agregar())
    contenedor=tk.Frame(parent, bg=GRIS_BG); contenedor.pack(fill="both", expand=True, padx=28, pady=6)
    #valentina mejoro el logo de bote de basura
    def refrescar():
            for w in contenedor.winfo_children(): w.destroy()
            pens=get_pendientes()
            if not pens:
                tk.Label(contenedor, text="Sin pendientes. Todo en orden.", bg=GRIS_BG, font=("Segoe UI",13,"bold"), fg=AZUL_SERIO).pack(pady=30); return
            for pid,p in pens:
                row=tk.Frame(contenedor, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=12); row.pack(fill="x", pady=5)
                tk.Label(row, text="▸", bg=BLANCO, fg=NAVY, font=("Segoe UI",14,"bold")).pack(side="left")
                tk.Label(row, text=p, bg=BLANCO, font=("Segoe UI",12), fg=NAVY, anchor="w").pack(side="left", padx=10, fill="x", expand=True)
                for txt, bgc, cmd in [("Completar", AZUL_SERIO, lambda i=pid: [del_pendiente(i), refrescar()]), ("Editar", NAVY2, lambda i=pid, t=p: editar(i,t)), ("Eliminar", NAVY, lambda i=pid: [del_pendiente(i), refrescar()])]:
                    b=tk.Button(row, text=txt, bg=bgc, fg=BLANCO, bd=0, font=("Segoe UI",10,"bold"), padx=10, pady=6, cursor="hand2", command=cmd); b.pack(side="right", padx=3)

                #valentina agrego el boton de editar en pendientes
    def editar(pid, txt):
        nuevo=simpledialog.askstring("Editar pendiente", "Corrige:", initialvalue=txt)
        if nuevo and nuevo.strip(): update_pendiente(pid, nuevo.strip()); refrescar()
    refrescar()

# ===== ASISTENCIA =====
def crear_tabla_asistencia_con_colores(parent, grado_actual="Tercero"):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text=f"Asistencia  •  {grado_actual}° Primaria", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    tk.Label(header, text=f"{date.today()}  •  {nombre_seleccionado.get()}", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    datos=get_alumnos(grado_actual); total=max(len(datos),1)
    a=sum(1 for _,_,e in datos if "Asistencia" in e); f=sum(1 for _,_,e in datos if "Falta" in e); r=sum(1 for _,_,e in datos if "Retardo" in e); pct=int(a/total*100)
    kpi_frame=tk.Frame(parent, bg=GRIS_BG); kpi_frame.pack(fill="x", padx=20, pady=4)
    def kpi_mini(titulo, valor, color, sufijo=""):
        card=tk.Frame(kpi_frame, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); card.pack(side="left", fill="both", expand=True, padx=8)
        tk.Label(card, text=titulo.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold")).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=("Segoe UI",22,"bold")); lbl.pack(anchor="w"); animar_conteo(lbl, valor, sufijo)
        fondo=tk.Frame(card, bg=GRIS_LINE, height=5); fondo.pack(fill="x", pady=(6,0))
        bar=tk.Frame(fondo, bg=color, height=5); bar.place(x=0, y=0, relheight=1); animar_barra(bar, valor/total if titulo!="% Asistencia" else valor/100)
    kpi_mini("Asistencia", a, AZUL_SERIO); kpi_mini("Faltas", f, NAVY2); kpi_mini("Retardos", r, AMBAR); kpi_mini("% Asistencia", pct, AZUL_MEDIO, "%")
    reglas=tk.Frame(parent, bg="#DBEAFE", highlightbackground=GRIS_LINE, highlightthickness=1, padx=12, pady=8); reglas.pack(fill="x", padx=28, pady=6)
    tk.Label(reglas, text="Reglas:  3 retardos = 1 falta  •  4 faltas = citatorio  •  5 o más faltas = sanción  •  Doble clic para cambiar estado", bg="#DBEAFE", font=("Segoe UI",10,"bold"), fg=NAVY).pack()
    btns=tk.Frame(parent, bg=GRIS_BG); btns.pack(fill="x", padx=28, pady=6)
    tabla_frame=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=28, pady=6)
    style=ttk.Style(); style.configure("Treeview", font=("Segoe UI",11), rowheight=44); style.configure("Treeview.Heading", font=("Segoe UI",11,"bold"))
    cols=("No","Alumno","Grado","Estado","Advertencia"); tabla=ttk.Treeview(tabla_frame, columns=cols, show="headings", height=10)
    for col, txt in zip(cols, ["No","Alumno","Grado","Estado","Advertencia"]): tabla.heading(col, text=txt)
    tabla.column("No", width=40, anchor="center"); tabla.column("Alumno", width=180); tabla.column("Grado", width=90, anchor="center"); tabla.column("Estado", width=140, anchor="center"); tabla.column("Advertencia", width=260, anchor="center")
    scroll=ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview); tabla.configure(yscrollcommand=scroll.set)
    tabla.pack(side="left", fill="both", expand=True, padx=8, pady=8); scroll.pack(side="right", fill="y", pady=8)
    tabla.tag_configure("ASISTENCIA", background="#DBEAFE", foreground="#0B2447"); tabla.tag_configure("FALTA", background="#BFDBFE", foreground="#0B2447"); tabla.tag_configure("RETARDO", background="#EFF6FF", foreground="#1E40AF")
    def refrescar():
        datos2=get_alumnos(grado_actual)
        for i in tabla.get_children(): tabla.delete(i)
        for idx,(nom,grupo,est) in enumerate(datos2,1):
            cont=get_contador(grado_actual,nom); alerta=""
            if cont["faltas"]>=5: alerta=f"SANCIÓN - {cont['faltas']} faltas"
            elif cont["faltas"]==4: alerta="CITATORIO - 4 faltas"
            elif cont["retardos"]>0: alerta=f"{cont['retardos']}/3 retardos"
            tag="ASISTENCIA" if "Asistencia" in est else "FALTA" if "Falta" in est else "RETARDO"
            tabla.insert("", "end", values=(idx,nom,grupo,est,alerta), tags=(tag,))
    refrescar()
    def cambiar(event=None):
        sel=tabla.selection()
        if not sel: messagebox.showwarning("Aviso","Selecciona un alumno"); return
        vals=tabla.item(sel[0])["values"]; idx=int(vals[0])-1; datos2=get_alumnos(grado_actual); nom_alumno=datos2[idx][0]; estado_actual=datos2[idx][2]; cont=get_contador(grado_actual,nom_alumno)
        if "Asistencia" in estado_actual:
            nuevo="❌ Falta"; cont["faltas"]+=1
            if cont["faltas"]==4: dialogo_acoplado("Advertencia", f"{nom_alumno}\n4 faltas")
            elif cont["faltas"]>=5: dialogo_acoplado("Sanción", f"{nom_alumno}\n{cont['faltas']} faltas")
        elif "Falta" in estado_actual:
            nuevo="⏰ Retardo"
            if cont["faltas"]>0: cont["faltas"]-=1
            cont["retardos"]+=1
            if cont["retardos"]>=3: cont["retardos"]=0; cont["faltas"]+=1; dialogo_acoplado("Automático", f"{nom_alumno}\n3 retardos = 1 falta"); nuevo="❌ Falta"
        else:
            nuevo="✅ Asistencia"
            if cont["retardos"]>0: cont["retardos"]-=1
        set_estado(nom_alumno,grado_actual,nuevo); set_contador(grado_actual,nom_alumno,cont["retardos"],cont["faltas"]); crear_tabla_asistencia_con_colores(parent, grado_actual=grado_actual)
    tk.Button(btns, text="Cambiar estado:  ✅ → ❌ → ⏰", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=cambiar).pack(side="left", padx=3)
    tk.Button(btns, text="Guardar", bg=AZUL_SERIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=lambda: dialogo_acoplado("Guardado", f"Lista {grado_actual}° guardada")).pack(side="left", padx=4)
    tk.Button(btns, text="Volver", bg=NAVY2, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=lambda: parent.cambiar_a_grados()).pack(side="left", padx=4)
    tabla.bind("<Double-1>", cambiar)
    
#Valentina agrego el apartado de justificante en docentes
def crear_vista_justificar(parent, nombre_docente_actual):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    grado_doc = docente_grado_map.get(nombre_docente_actual, "General")
    header = tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1)
    header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text=f"Justificar Falta / Retardo  •  {grado_doc}°", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)

    form = tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=18, pady=16)
    form.pack(fill="x", padx=28, pady=10)

    tk.Label(form, text="Alumno:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0, sticky="w")
    e_alumno = tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=30)
    e_alumno.grid(row=0, column=1, padx=10, pady=6, ipady=6)

    tk.Label(form, text="Tipo:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=1, column=0, sticky="w")
    combo_tipo = ttk.Combobox(form, values=["Falta","Retardo"], width=28, font=("Segoe UI",11))
    combo_tipo.grid(row=1, column=1, padx=10, pady=6); combo_tipo.current(0)

    tk.Label(form, text="Motivo del justificante:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=2, column=0, sticky="w")
    e_motivo = tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=30)
    e_motivo.grid(row=2, column=1, padx=10, pady=6, ipady=6)

    def guardar():
        if not e_alumno.get().strip() or not e_motivo.get().strip():
            messagebox.showwarning("Aviso","Llena alumno y motivo"); return
        add_justificante(e_alumno.get().strip(), grado_doc, combo_tipo.get(), e_motivo.get().strip(), str(date.today()), nombre_docente_actual)
        # Si justifica, le quita la falta o retardo automáticamente
        cont = get_contador(grado_doc, e_alumno.get().strip())
        if combo_tipo.get() == "Falta" and cont["faltas"] > 0:
            set_contador(grado_doc, e_alumno.get().strip(), cont["retardos"], cont["faltas"]-1)
        if combo_tipo.get() == "Retardo" and cont["retardos"] > 0:
            set_contador(grado_doc, e_alumno.get().strip(), cont["retardos"]-1, cont["faltas"])
        set_estado(e_alumno.get().strip(), grado_doc, "✅ Asistencia")
        dialogo_acoplado("Justificado", f"Justificante de {e_alumno.get()} guardado\nSe le quitó 1 {combo_tipo.get()} y quedó en Asistencia")
        e_alumno.delete(0, tk.END); e_motivo.delete(0, tk.END)

    tk.Button(form, text="Guardar Justificante", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=guardar).grid(row=3, column=0, columnspan=2, pady=12, sticky="ew")

def add_justificante(a,g,tipo,m,f,d):
    db_execute("INSERT INTO justificantes (alumno, grado, tipo, motivo, fecha, docente) VALUES (%s,%s,%s,%s,%s,%s)",(a,g,tipo,m,f,d)); db_commit()

def get_justificantes():
    db_execute("SELECT alumno, grado, tipo, motivo, fecha, docente, estado FROM justificantes"); return cur.fetchall()

def crear_vista_conducta_docente(parent, nombre_docente_actual):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    grado_doc=docente_grado_map.get(nombre_docente_actual, "General")
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text=f"Reporte de Conducta  •  {grado_doc}°", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    form=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=18, pady=16); form.pack(fill="x", padx=28, pady=10)
    tk.Label(form, text="Alumno", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0, sticky="w")
    e_alumno=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=30); e_alumno.grid(row=0, column=1, padx=10, pady=6, ipady=6)
    tk.Label(form, text="Motivo", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=1, column=0, sticky="w")
    e_incid=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=30); e_incid.grid(row=1, column=1, padx=10, pady=6, ipady=6)
    def registrar():
        if not e_alumno.get().strip() or not e_incid.get().strip(): messagebox.showwarning("Aviso","Llena alumno y motivo"); return
        add_incidencia(e_alumno.get().strip(), grado_doc, e_incid.get().strip(), str(date.today()), nombre_docente_actual)
        dialogo_acoplado("Registrado", f"Reporte de {e_alumno.get()} guardado\nVisible para Dirección en Reportes")
        e_alumno.delete(0, tk.END); e_incid.delete(0, tk.END)
    tk.Button(form, text=f"Registrar en {grado_doc}°", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=registrar).grid(row=2, column=0, columnspan=2, pady=12, sticky="ew")
#abril coloco la barra deslizadora
def crear_vista_mis_reportes_docente(parent, nombre_docente_actual, es_director=False):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    titulo="Reportes  •  Toda la Primaria" if es_director else f"Mis Reportes  •  {docente_grado_map.get(nombre_docente_actual, '')}"
    tk.Label(header, text=titulo, bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    k=get_kpis_globales(); mini=tk.Frame(parent, bg=GRIS_BG); mini.pack(fill="x", padx=20, pady=(0,6))
    for t, v, col in [("Total reportes", k["reportes"], NAVY2), ("Pendientes", k["pendientes"], AZUL_SERIO), ("Docentes", k["docentes"], NAVY)]:
        card=tk.Frame(mini, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); card.pack(side="left", fill="both", expand=True, padx=8)
        tk.Label(card, text=t.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold")).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=("Segoe UI",20,"bold")); lbl.pack(anchor="w"); animar_conteo(lbl, v)
    tabla_frame=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=28, pady=10)
    cols=("Alumno","Grado","Motivo","Fecha","Docente"); tabla=ttk.Treeview(tabla_frame, columns=cols, show="headings", height=12)
    for c in cols: tabla.heading(c, text=c); tabla.column(c, anchor="center", stretch=True, width=140)
    sy=ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview); sx=ttk.Scrollbar(tabla_frame, orient="horizontal", command=tabla.xview)
    tabla.configure(yscrollcommand=sy.set, xscrollcommand=sx.set); tabla.pack(side="left", fill="both", expand=True, padx=8, pady=8); sy.pack(side="right", fill="y"); sx.pack(side="bottom", fill="x")
    def refrescar():
        for i in tabla.get_children(): tabla.delete(i)
        cont=0
        for alum,grupo,inc,fecha,docente in get_incidencias():
            if es_director or docente.strip().lower()==nombre_docente_actual.strip().lower():
                tabla.insert("", "end", values=(alum,grupo,inc,fecha,docente)); cont+=1
        if cont==0: tabla.insert("", "end", values=("Sin reportes","—","Ve a Conducta y registra uno","—","—"))
    refrescar()
    tk.Button(parent, text="Actualizar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=refrescar).pack(pady=8)

def crear_vista_buscar_alumnos(parent, grado_filtro=None):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text="Buscar Alumnos", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    tk.Label(header, text="Búsqueda en tiempo real", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    buscador_frame=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=12, pady=10); buscador_frame.pack(fill="x", padx=28, pady=10)
    tk.Label(buscador_frame, text="Buscar:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).pack(side="left", padx=6)
    entry_buscar=tk.Entry(buscador_frame, bd=0, font=("Segoe UI",12), fg=NAVY, bg=BLANCO); entry_buscar.pack(side="left", fill="x", expand=True, padx=6, ipady=6)
    entry_buscar.insert(0, "Escribe: Juan, Ana, Maria...")
    entry_buscar.bind("<FocusIn>", lambda e: entry_buscar.delete(0, tk.END) if entry_buscar.get()=="Escribe: Juan, Ana, Maria..." else None)
    chips_frame=tk.Frame(parent, bg=GRIS_BG); chips_frame.pack(fill="x", padx=28, pady=(0,8))
    filtro_actual={"grado": grado_filtro or "Todos"}; botones_chips={}
    def set_filtro(g):
        filtro_actual["grado"]=g
        for k,b in botones_chips.items(): b.config(bg=NAVY if k==g else BLANCO, fg=BLANCO if k==g else NAVY)
        filtrar()
    for g in ["Todos"]+GRADOS:
        b=tk.Button(chips_frame, text=g, bg=NAVY if g==filtro_actual["grado"] else BLANCO, fg=BLANCO if g==filtro_actual["grado"] else NAVY, bd=1, relief="solid", font=("Segoe UI",10,"bold"), padx=14, pady=7, cursor="hand2", command=lambda gg=g: set_filtro(gg))
        b.pack(side="left", padx=4, pady=2); botones_chips[g]=b
    lbl_result=tk.Label(parent, text="", bg=GRIS_BG, font=("Segoe UI",11,"bold"), fg=NAVY, anchor="w"); lbl_result.pack(fill="x", padx=28, pady=(2,6))
    contenedor_res=tk.Frame(parent, bg=GRIS_BG); contenedor_res.pack(fill="both", expand=True, padx=28, pady=4)
    canvas_res=tk.Canvas(contenedor_res, bg=GRIS_BG, highlightthickness=0); scrollbar=ttk.Scrollbar(contenedor_res, orient="vertical", command=canvas_res.yview)
    inner=tk.Frame(canvas_res, bg=GRIS_BG); inner.bind("<Configure>", lambda e: canvas_res.configure(scrollregion=canvas_res.bbox("all")))
    canvas_res.create_window((0,0), window=inner, anchor="nw"); canvas_res.configure(yscrollcommand=scrollbar.set)
    canvas_res.pack(side="left", fill="both", expand=True); scrollbar.pack(side="right", fill="y")
    def filtrar(*args):
        txt=entry_buscar.get().lower().strip()
        if txt=="escribe: juan, ana, maria...": txt=""
        for w in inner.winfo_children(): w.destroy()
        filtrados=[]
        for nom, grupo, est in get_todos_alumnos():
            if filtro_actual["grado"]!="Todos" and grupo!=filtro_actual["grado"]: continue
            if txt and txt not in nom.lower(): continue
            filtrados.append((nom,grupo,est))
        lbl_result.config(text=f"{len(filtrados)} alumnos encontrados  •  Grado: {filtro_actual['grado']}")
        if not filtrados:
            tk.Label(inner, text="No se encontró ningún alumno", bg=GRIS_BG, font=("Segoe UI",12,"bold"), fg=NAVY).pack(pady=30); return
        for nom,grupo,est in filtrados[:80]:
            color=COLORES_GRADOS[GRADOS.index(grupo)] if grupo in GRADOS else NAVY
            row=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); row.pack(fill="x", pady=4)
            tk.Label(row, text=nom, bg=BLANCO, font=("Segoe UI",12,"bold"), fg=NAVY).pack(side="left", padx=6)
            tk.Label(row, text=f"{grupo}°", bg=color, fg=BLANCO, font=("Segoe UI",10,"bold"), padx=10, pady=3).pack(side="left", padx=8)
            tk.Label(row, text=est, bg=BLANCO, font=("Segoe UI",11), fg=AZUL_SERIO if "Asistencia" in est else NAVY2).pack(side="right", padx=6)
    entry_buscar.bind("<KeyRelease>", filtrar); filtrar()

def crear_vista_gestion_docentes(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text="Plantilla Docente", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    tk.Label(header, text="Solo Dirección puede agregar", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    k=get_kpis_globales(); mini=tk.Frame(parent, bg=GRIS_BG); mini.pack(fill="x", padx=20, pady=(0,6))
    for t, v, col in [("Docentes", k["docentes"], NAVY), ("Grados cubiertos", len(set([g for _,g,_ in get_docentes()])), AZUL_SERIO), ("Directores", k["directores"], NAVY2)]:
        card=tk.Frame(mini, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); card.pack(side="left", fill="both", expand=True, padx=8)
        tk.Label(card, text=t.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold")).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=("Segoe UI",20,"bold")); lbl.pack(anchor="w"); animar_conteo(lbl, v)
    form=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=12); form.pack(fill="x", padx=28, pady=6)
    tk.Label(form, text="Nombre:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0)
    entry_doc=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=26); entry_doc.grid(row=0, column=1, padx=10, ipady=6)
    tk.Label(form, text="Grado:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=2)
    combo_grado=ttk.Combobox(form, values=GRADOS, width=12, font=("Segoe UI",11)); combo_grado.grid(row=0, column=3, padx=10); combo_grado.current(0)
    btns=tk.Frame(parent, bg=GRIS_BG); btns.pack(fill="x", padx=28, pady=(0,8))
    def refrescar():
        for i in tabla.get_children(): tabla.delete(i)
        for idx,(doc,grd,tipo) in enumerate(get_docentes(),1): tabla.insert("", "end", values=(idx,doc,grd,tipo))
  #REGINA. edito el apartado de docente
    def agregar():
        nombre=entry_doc.get().strip(); grado=combo_grado.get()
        if not nombre: messagebox.showwarning("Aviso","Escribe el nombre del docente"); return

#Miguel puso la advertencia al agregar otro docente
        db_execute("SELECT COUNT(*) FROM docentes WHERE grado=%s AND tipo='Titular'", (grado,)); ya=cur.fetchone()[0]>0; tipo="Titular"
        if ya:
                    if not messagebox.askyesno("Sustituto", f"Ya hay Titular en {grado}°. ¿Agregar como Sustituto?"): return
                    tipo="Sustituto"
        try:
            if MODO=="mysql": db_execute("INSERT INTO docentes (nombre, grado, tipo) VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE grado=VALUES(grado), tipo=VALUES(tipo)", (nombre,grado,tipo))
            else: db_execute("INSERT OR REPLACE INTO docentes (nombre, grado, tipo) VALUES (%s,%s,%s)", (nombre,grado,tipo))
            db_commit()
        except Exception as e: messagebox.showerror("Error", str(e)); return
        refrescar_listas_login(); entry_doc.delete(0, tk.END); refrescar(); dialogo_acoplado("Agregado", f"{nombre} a {grado}° como {tipo}")
    def quitar():
        sel=tabla.selection()
        if not sel: messagebox.showwarning("Aviso","Selecciona un docente"); return
        nombre=tabla.item(sel[0])["values"][1]; db_execute("DELETE FROM docentes WHERE nombre=%s", (nombre,)); db_commit(); refrescar_listas_login(); refrescar()
    def editar():
        sel=tabla.selection()
        if not sel: messagebox.showwarning("Aviso","Selecciona un docente"); return
        vals=tabla.item(sel[0])["values"]; viejo=vals[1]
        nuevo=simpledialog.askstring("Editar docente", "Nuevo nombre:", initialvalue=viejo)
        if not nuevo or not nuevo.strip(): return
        nuevo_grado=simpledialog.askstring("Editar grado", f"Grado ({', '.join(GRADOS)}):", initialvalue=vals[2])
        if not nuevo_grado or nuevo_grado not in GRADOS: messagebox.showwarning("Aviso","Grado no válido"); return
        db_execute("UPDATE docentes SET nombre=%s, grado=%s WHERE nombre=%s", (nuevo.strip(), nuevo_grado, viejo)); db_commit(); refrescar_listas_login(); refrescar()
        #uriel agrego el boton de editar en la parte de docente
    tk.Button(btns, text="Agregar docente", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=18, cursor="hand2", command=agregar).pack(side="left", padx=4)
    tk.Button(btns, text="Editar", bg=AZUL_SERIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=editar).pack(side="left", padx=4)
    tk.Button(btns, text="Quitar", bg=NAVY2, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=quitar).pack(side="left", padx=4)
    tabla_frame=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=28, pady=6)
    tabla=ttk.Treeview(tabla_frame, columns=("No","Docente","Grado","Tipo"), show="headings", height=12)
    for c in ["No","Docente","Grado","Tipo"]: tabla.heading(c, text=c)
    tabla.column("No", width=50, anchor="center")
    scroll=ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview); tabla.configure(yscrollcommand=scroll.set)
    tabla.pack(side="left", fill="both", expand=True, padx=8, pady=8); scroll.pack(side="right", fill="y")
    refrescar()

#uriel y miguel agregamos el glosario en pdf
def crear_vista_glosario(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    header=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=28, pady=(18,12), ipady=10)
    tk.Label(header, text="Glosario Inglés - Español", bg=BLANCO, fg=NAVY, font=FUENTE_TITULO).pack(side="left", padx=18)
    if not TIENE_FITZ or not TIENE_PIL or not os.path.exists(RUTA_GLOSARIO):
        tk.Label(parent, text="No se encontró glosario.pdf\nPon el archivo glosario.pdf junto a equipo4.py y vuelve a entrar.", bg=BLANCO, font=("Segoe UI",12), fg=NAVY, justify="center").pack(fill="both", expand=True, padx=28, pady=10)
        return
    doc=fitz.open(RUTA_GLOSARIO); estado={"pagina":0, "img":None}
    controles=tk.Frame(parent, bg=GRIS_BG); controles.pack(fill="x", padx=28, pady=8)
    lbl_pag=tk.Label(controles, text="", bg=GRIS_BG, font=("Segoe UI",11,"bold"), fg=NAVY); lbl_pag.pack(side="left", expand=True)
    marco_img=tk.Frame(parent, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); marco_img.pack(fill="both", expand=True, padx=28, pady=5)
    lbl_img=tk.Label(marco_img, bg=BLANCO); lbl_img.pack(fill="both", expand=True)
    def mostrar():
        pagina=doc[estado["pagina"]]; pix=pagina.get_pixmap(dpi=150)
        img=Image.frombytes("RGB", [pix.width, pix.height], pix.samples); img.thumbnail((900,620))
        estado["img"]=ImageTk.PhotoImage(img); lbl_img.config(image=estado["img"]); lbl_pag.config(text=f"Página {estado['pagina']+1} de {len(doc)}")
    def anterior():
        if estado["pagina"]>0: estado["pagina"]-=1; mostrar()
    def siguiente():
        if estado["pagina"]<len(doc)-1: estado["pagina"]+=1; mostrar()
    tk.Button(controles, text="◀  Anterior", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=anterior).pack(side="left", padx=4)
    tk.Button(controles, text="Siguiente  ▶", bg=AZUL_SERIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=siguiente).pack(side="left", padx=4)
    tk.Button(controles, text="Abrir PDF", bg=AZUL_MEDIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=lambda: os.startfile(RUTA_GLOSARIO) if os.name=="nt" else None).pack(side="right", padx=4)
    mostrar()

def crear_tarjeta(parent_grid, grado, indice, comando):
    color=COLORES_GRADOS[indice]
    sombra=tk.Frame(parent_grid, bg=GRIS_LINE)
    card=tk.Frame(sombra, bg=BLANCO, bd=0, highlightbackground=GRIS_LINE, highlightthickness=1, width=300, height=210); card.pack(padx=2, pady=2); card.pack_propagate(False)
    tk.Frame(card, bg=color, height=4).pack(fill="x")
    tk.Label(card, text=f"{grado}° Primaria", bg=BLANCO, fg=NAVY, font=("Segoe UI",16,"bold")).pack(pady=(16,2))
    tk.Label(card, text="Primaria  •  Nezahualcóyotl", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10)).pack()
    alumnos=get_alumnos(grado); asist=sum(1 for _,_,e in alumnos if "Asistencia" in e)
    tk.Label(card, text=f"{len(alumnos)} alumnos  •  {asist} presentes", bg=BLANCO, fg=SLATE, font=("Segoe UI",11,"bold")).pack(pady=(12,2))
    fondo=tk.Frame(card, bg=GRIS_LINE, height=7); fondo.pack(fill="x", padx=18, pady=6)
    bar=tk.Frame(fondo, bg=color, height=7); bar.place(x=0, y=0, relheight=1); animar_barra(bar, asist/max(len(alumnos),1))
    btn=tk.Button(card, text="Ver lista  →", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, cursor="hand2", command=comando); btn.pack(fill="x", side="bottom")
    btn.bind("<Enter>", lambda e: btn.config(bg=AZUL_SERIO)); btn.bind("<Leave>", lambda e: btn.config(bg=NAVY))
    card.bind("<Enter>", lambda e: card.config(highlightbackground=color, highlightthickness=2)); card.bind("<Leave>", lambda e: card.config(highlightbackground=GRIS_LINE, highlightthickness=1))
    card.bind("<Button-1>", lambda e: comando())
    return sombra

def mostrar_director():
    login_frame.pack_forget(); docente_frame.pack_forget(); director_frame.pack(fill="both", expand=True)
    for w in director_frame.winfo_children(): w.destroy()
    header=tk.Frame(director_frame, bg=NAVY, height=52); header.pack(fill="x")
    tk.Label(header, text=f"DIRECTOR  •  {nombre_seleccionado.get()}", bg=NAVY, fg=BLANCO, font=("Segoe UI",13,"bold")).pack(side="left", padx=20, pady=14)
    tk.Label(header, text="Escuela Primaria Nezahualcóyotl", bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",11)).pack(side="right", padx=20)
    principal=tk.Frame(director_frame, bg=GRIS_BG); principal.pack(fill="both", expand=True)
    area=tk.Frame(principal, bg=GRIS_BG); area.pack(side="left", fill="both", expand=True)
    vistas={}; f_dash=tk.Frame(area, bg=GRIS_BG); f_grados=tk.Frame(area, bg=GRIS_BG)
    tk.Label(f_grados, text="Grados de Primaria", bg=GRIS_BG, font=("Segoe UI",20,"bold"), fg=NAVY).pack(anchor="w", padx=28, pady=(18,4))
    tk.Label(f_grados, text="Selecciona un grado para ver su lista de asistencia", bg=GRIS_BG, font=("Segoe UI",11), fg=GRIS_TEXTO).pack(anchor="w", padx=28, pady=(0,10))
    grid_frame=tk.Frame(f_grados, bg=GRIS_BG); grid_frame.pack(fill="both", expand=True, padx=20, pady=10)
    def ver_grado_dir(g):
        if g in vistas and g not in ["Dashboard","Grados"]: cambiar(g); return
        f_nuevo=tk.Frame(area, bg=GRIS_BG); f_nuevo.cambiar_a_grados=lambda: cambiar("Grados"); crear_tabla_asistencia_con_colores(f_nuevo, grado_actual=g); vistas[g]=f_nuevo; cambiar(g)
    for c in range(3): grid_frame.grid_columnconfigure(c, weight=1)
    for r in range(2): grid_frame.grid_rowconfigure(r, weight=1)
    for i,g in enumerate(GRADOS): crear_tarjeta(grid_frame, g, i, lambda gg=g: ver_grado_dir(gg)).grid(row=i//3, column=i%3, padx=14, pady=14, sticky="nsew")
    f_mis=tk.Frame(area, bg=GRIS_BG); f_buscar=tk.Frame(area, bg=GRIS_BG); f_docentes=tk.Frame(area, bg=GRIS_BG); f_glosario=tk.Frame(area, bg=GRIS_BG); f_pen=tk.Frame(area, bg=GRIS_BG)
    vistas["Dashboard"]=f_dash; vistas["Grados"]=f_grados; vistas["Mis Reportes"]=f_mis; vistas["Buscar Alumnos"]=f_buscar; vistas["Docentes"]=f_docentes; vistas["Glosario"]=f_glosario; vistas["Pendientes"]=f_pen
    def cambiar(n):
        for v in vistas.values(): v.pack_forget()
        if n=="Dashboard": crear_dashboard(f_dash, "Panel General  •  Dirección")
        elif n=="Pendientes": crear_vista_pendientes(f_pen)
        elif n=="Mis Reportes": crear_vista_mis_reportes_docente(f_mis, nombre_seleccionado.get(), True)
        elif n=="Buscar Alumnos": crear_vista_buscar_alumnos(f_buscar, None)
        elif n=="Docentes": crear_vista_gestion_docentes(f_docentes)
        elif n=="Glosario": crear_vista_glosario(f_glosario)
        vistas[n].pack(fill="both", expand=True)
    def salir(): director_frame.pack_forget(); login_frame.pack(fill="both", expand=True); refrescar_listas_login()
    crear_sidebar(principal, [("Panel General", lambda: cambiar("Dashboard")), ("Pendientes", lambda: cambiar("Pendientes")), ("Grados", lambda: cambiar("Grados")), ("Reportes", lambda: cambiar("Mis Reportes")), ("Buscar", lambda: cambiar("Buscar Alumnos")), ("Docentes", lambda: cambiar("Docentes")), ("Glosario", lambda: cambiar("Glosario"))], salir)
    cambiar("Dashboard")

def mostrar_docente():
    login_frame.pack_forget(); director_frame.pack_forget(); docente_frame.pack(fill="both", expand=True)
    for w in docente_frame.winfo_children(): w.destroy()
    grado_asignado=docente_grado_map.get(nombre_seleccionado.get(), "Sin grado")
    header=tk.Frame(docente_frame, bg=NAVY, height=52); header.pack(fill="x")
    tk.Label(header, text=f"DOCENTE  •  {grado_asignado}°  •  {nombre_seleccionado.get()}", bg=NAVY, fg=BLANCO, font=("Segoe UI",13,"bold")).pack(side="left", padx=20, pady=14)
    principal=tk.Frame(docente_frame, bg=GRIS_BG); principal.pack(fill="both", expand=True)
    area=tk.Frame(principal, bg=GRIS_BG); area.pack(side="left", fill="both", expand=True)
    f_cond=tk.Frame(area, bg=GRIS_BG); f_mis=tk.Frame(area, bg=GRIS_BG); f_dash=tk.Frame(area, bg=GRIS_BG)
    f_grados_doc=tk.Frame(area, bg=GRIS_BG); tk.Label(f_grados_doc, text=f"Mi Grupo: {grado_asignado}° Primaria", bg=GRIS_BG, font=("Segoe UI",20,"bold"), fg=NAVY).pack(anchor="w", padx=28, pady=(18,10))
    grid_frame_doc=tk.Frame(f_grados_doc, bg=GRIS_BG); grid_frame_doc.pack(fill="both", expand=True, padx=15, pady=8)
    vistas_doc={"Conducta": f_cond, "Mis Reportes": f_mis, "Grados": f_grados_doc, "Dashboard": f_dash}
    f_buscar_doc=tk.Frame(area, bg=GRIS_BG); vistas_doc["Buscar Alumnos"]=f_buscar_doc
    f_glosario_doc=tk.Frame(area, bg=GRIS_BG); vistas_doc["Glosario"]=f_glosario_doc
    f_mi_detalle=tk.Frame(area, bg=GRIS_BG); f_mi_detalle.cambiar_a_grados=lambda: cambiar_doc("Grados")
    if grado_asignado in GRADOS: crear_tabla_asistencia_con_colores(f_mi_detalle, grado_actual=grado_asignado)
    vistas_doc[grado_asignado]=f_mi_detalle
    grid_frame_doc.grid_columnconfigure(0, weight=1)
    if grado_asignado in GRADOS: crear_tarjeta(grid_frame_doc, grado_asignado, GRADOS.index(grado_asignado), lambda: cambiar_doc(grado_asignado)).grid(row=0, column=0, padx=100, pady=20, sticky="nsew")
    def cambiar_doc(n):
        for v in vistas_doc.values(): v.pack_forget()
        vistas_doc[n].pack(fill="both", expand=True)
        if n=="Dashboard": crear_dashboard(f_dash, f"Panel  •  {grado_asignado}° Primaria")
        if n=="Conducta": crear_vista_conducta_docente(f_cond, nombre_seleccionado.get())
        if n=="Mis Reportes": crear_vista_mis_reportes_docente(f_mis, nombre_seleccionado.get(), False)
        if n=="Buscar Alumnos": crear_vista_buscar_alumnos(f_buscar_doc, grado_filtro=grado_asignado)
        if n=="Glosario": crear_vista_glosario(f_glosario_doc)
    def salir_doc(): docente_frame.pack_forget(); login_frame.pack(fill="both", expand=True)
    crear_sidebar(principal, [("Panel General", lambda: cambiar_doc("Dashboard")), (f"Mi Grupo: {grado_asignado}°", lambda: cambiar_doc("Grados")), ("Conducta", lambda: cambiar_doc("Conducta")), ("Mis Reportes", lambda: cambiar_doc("Mis Reportes")), (f"Buscar {grado_asignado}°", lambda: cambiar_doc("Buscar Alumnos")), ("Glosario", lambda: cambiar_doc("Glosario"))], salir_doc)
    cambiar_doc("Dashboard")

def login():
    if usuario_real.get() not in ["director","docente"]:
        messagebox.showwarning("Aviso","Selecciona tu usuario"); return
    if entry_pass.get()!="123":
        messagebox.showwarning("Aviso","Contraseña incorrecta"); return
    if usuario_real.get()=="director": mostrar_director()
    else: mostrar_docente()

if __name__=="__main__":
    root.mainloop()