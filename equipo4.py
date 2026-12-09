import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, datetime
import os
import mysql.connector
try:
    import fitz; TIENE_FITZ=True
except: TIENE_FITZ=False; fitz=None
try:
    from PIL import Image, ImageTk; TIENE_PIL=True
except: TIENE_PIL=False; Image=None; ImageTk=None

BASE_DIR=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
RUTA_GLOSARIO=os.path.join(BASE_DIR,"glosario.pdf")
GRADOS=["Primero","Segundo","Tercero","Cuarto","Quinto","Sexto"]

# ===== CONEXION MYSQL - SI NO HAY BASE, NO ABRE =====
def _morir(mensaje):
    _r=tk.Tk(); _r.withdraw()
    messagebox.showerror("Sin Base de Datos", mensaje)
    _r.destroy(); raise SystemExit
try:
    _tmp=mysql.connector.connect(host="localhost",user="root",password="",port=3306)
    _ct=_tmp.cursor()
except Exception as e:
    _morir(f"Prende MySQL en XAMPP primero.\n\nError: {e}")
_ct.execute("SHOW DATABASES")
_bases=[r[0] for r in _ct.fetchall()]
if "primarianezhahualcoyotl" not in _bases:
    _ct.close(); _tmp.close()
    _morir("NO EXISTE la base de datos 'primarianezhahualcoyotl'.\n\nVe a phpMyAdmin > SQL y pega el script de la base primero.\nEl programa NO la va a crear solo.")
_ct.close(); _tmp.close()
try:
    con=mysql.connector.connect(host="localhost",user="root",password="",database="primarianezhahualcoyotl",port=3306)
    cur=con.cursor()
except Exception as e:
    _morir(f"No se pudo entrar a la base.\n\nError: {e}")
cur.execute("SHOW TABLES")
_tablas=[r[0] for r in cur.fetchall()]
_necesarias=["docentes","directores","alumnos","asistencia","incidencias","pendientes"]
_faltan=[t for t in _necesarias if t not in _tablas]
if _faltan:
    _morir(f"Faltan las tablas: {', '.join(_faltan)}\n\nTienes la base pero sin tablas.\nPega el script completo en phpMyAdmin.")
MODO="mysql"
print("Conectado a MySQL - Base ya existia, OK")

def Q(s): return s
def db_execute(sql, params=()):
    cur.execute(sql, params); return cur
def db_commit():
    try: con.commit()
    except: pass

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
def add_historial(texto, accion):
    fecha=datetime.now().strftime("%d/%m/%Y %H:%M")
    try:
        db_execute("INSERT INTO historial_pendientes (texto, accion, fecha) VALUES (%s,%s,%s)", (texto, accion, fecha)); db_commit()
    except Exception as e: print("Error historial:", e)
def get_historial():
    try:
        db_execute("SELECT texto, accion, fecha FROM historial_pendientes ORDER BY id DESC"); return cur.fetchall()
    except: return []
def del_pendiente(pid, accion="Completado"):
    db_execute("SELECT texto FROM pendientes WHERE id=%s", (pid,)); r=cur.fetchone()
    if r: add_historial(r[0], accion)
    db_execute("DELETE FROM pendientes WHERE id=%s", (pid,)); db_commit()
def update_pendiente(pid,t):
    db_execute("UPDATE pendientes SET texto=%s WHERE id=%s",(t,pid)); db_commit()
def get_incidencias():
    db_execute("SELECT alumno, grado, motivo, fecha, docente FROM incidencias"); return cur.fetchall()
def add_incidencia(a,g,m,f,d):
    db_execute("INSERT INTO incidencias (alumno, grado, motivo, fecha, docente) VALUES (%s,%s,%s,%s,%s)",(a,g,m,f,d)); db_commit()
def get_num_incidencias_alumno(alumno, grado):
    db_execute("SELECT COUNT(*) FROM incidencias WHERE alumno=%s AND grado=%s", (alumno, grado)); r=cur.fetchone(); return r[0] if r else 0

NAVY="#0B2447"; NAVY2="#19376D"; SLATE="#1E3A5F"; GRIS_BG="#EFF6FF"; GRIS_LINE="#BFDBFE"; BLANCO="white"
AZUL_SERIO="#1E40AF"; TEAL="#0E7490"; AMBAR="#3B82F6"; GRIS_TEXTO="#475569"; AZUL_CLARO="#60A5FA"; AZUL_PASTEL="#93C5FD"; AZUL_MEDIO="#1D4ED8"
COLORES_GRADOS=["#0B2447","#19376D","#1E40AF","#2563EB","#3B82F6","#60A5FA"]
def escala():
    try: w=root.winfo_screenwidth()
    except: w=1366
    return max(0.85, min(1.15, w/1366))
def fs(b): return int(b*escala())
def pad(b): return int(b*escala())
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
def scrollable(parent, bg=GRIS_BG):
    cont=tk.Frame(parent, bg=bg); cont.pack(fill="both", expand=True)
    canvas=tk.Canvas(cont, bg=bg, highlightthickness=0)
    sb=ttk.Scrollbar(cont, orient="vertical", command=canvas.yview)
    inner=tk.Frame(canvas, bg=bg)
    win_id=canvas.create_window((0,0), window=inner, anchor="nw")
    def on_inner(e): canvas.configure(scrollregion=canvas.bbox("all"))
    def on_canvas(e): canvas.itemconfig(win_id, width=e.width)
    inner.bind("<Configure>", on_inner); canvas.bind("<Configure>", on_canvas)
    canvas.configure(yscrollcommand=sb.set); canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
    def rueda(e):
        try: canvas.yview_scroll(int(-1*(e.delta/120)), "units")
        except: pass
    canvas.bind_all("<MouseWheel>", rueda)
    return inner, cont

root=tk.Tk()
root.title(f"ESCUELA PRIMARIA NEZAHUALCOYOTL")
root.configure(bg=GRIS_BG)
sw=root.winfo_screenwidth(); sh=root.winfo_screenheight()
root.minsize(950,600)
try: root.state('zoomed')
except: root.attributes('-zoomed', True)
main=tk.Frame(root, bg=GRIS_BG); main.pack(fill="both", expand=True)
docente_grado_map=get_docentes_dict(); lista_directores=get_directores()

# ===== LOGIN SERIO PERO VIVO - NEZAHUALCOYOTL =====
login_frame=tk.Frame(main, bg="#0B2447"); director_frame=tk.Frame(main, bg=GRIS_BG); docente_frame=tk.Frame(main, bg=GRIS_BG)
login_frame.pack(fill="both", expand=True)
panel_izq=tk.Frame(login_frame, bg="#0B2447", width=480); panel_izq.pack(side="left", fill="y"); panel_izq.pack_propagate(False)
panel_der=tk.Frame(login_frame, bg="#F1F5F9"); panel_der.pack(side="left", fill="both", expand=True)
escudo_frame=tk.Frame(panel_izq, bg="#0B2447", width=92, height=92, highlightbackground="#C9A227", highlightthickness=2)
escudo_frame.pack(pady=(70,20)); escudo_frame.pack_propagate(False)
lbl_escudo=tk.Label(escudo_frame, text="N", bg="#0B2447", fg="#C9A227", font=("Segoe UI", 42, "bold")); lbl_escudo.pack(expand=True)
def pulso_escudo(on=True):
    try: escudo_frame.config(highlightbackground="#FFFFFF" if on else "#C9A227")
    except: return
    root.after(1200, lambda: pulso_escudo(not on))
root.after(1200, pulso_escudo)
tk.Label(panel_izq, text="ESCUELA PRIMARIA", bg="#0B2447", fg="#93C5FD", font=("Segoe UI", 10, "bold")).pack()
tk.Label(panel_izq, text="NEZAHUALCÓYOTL", bg="#0B2447", fg="white", font=("Segoe UI", 28, "bold")).pack(pady=(2,6))
tk.Frame(panel_izq, bg="#C9A227", height=3, width=70).pack(pady=(0,14))
tk.Label(panel_izq, text="Sistema de Gestión Escolar", bg="#0B2447", fg="#DBEAFE", font=("Segoe UI", 12)).pack()
tk.Label(panel_izq, text="Asistencia  •  Conducta  •  Dirección", bg="#0B2447", fg="#93C5FD", font=("Segoe UI", 10)).pack(pady=(8,28))
for titulo, desc in [("CONTROL", "Asistencia diaria, retardos y faltas por grado"), ("SEGUIMIENTO", "Incidencias, justificantes y conducta"), ("GESTIÓN", "Docentes, alumnos y pendientes en un solo lugar")]:
    f=tk.Frame(panel_izq, bg="#0B2447"); f.pack(fill="x", padx=42, pady=10)
    tk.Label(f, text=titulo, bg="#0B2447", fg="#C9A227", font=("Segoe UI", 9, "bold")).pack(anchor="w")
    tk.Label(f, text=desc, bg="#0B2447", fg="#DBEAFE", font=("Segoe UI", 10), wraplength=360).pack(anchor="w")
tk.Label(panel_izq, text="Ciclo Escolar 2025 - 2026", bg="#0B2447", fg="#64748B", font=("Segoe UI", 9)).pack(side="bottom", pady=28)
login_centro=tk.Frame(panel_der, bg="#F1F5F9")
login_centro.place(relx=0.5, rely=0.60, anchor="center")
def animar_entrada_login(paso=0):
    y=0.60 + (0.48-0.60)*(paso/22)
    try: login_centro.place(relx=0.5, rely=y, anchor="center")
    except: return
    if paso<22: root.after(16, lambda: animar_entrada_login(paso+1))
root.after(80, animar_entrada_login)
centro=tk.Frame(login_centro, bg="white", padx=34, pady=28, highlightbackground="#E2E8F0", highlightthickness=1)
centro.pack(); centro.configure(width=400)
tk.Label(centro, text="BIENVENIDO", bg="white", fg="#0B2447", font=("Segoe UI", 20, "bold")).pack(anchor="w")
tk.Label(centro, text="Inicia sesión para continuar", bg="white", fg="#64748B", font=("Segoe UI", 11)).pack(anchor="w", pady=(2,20))
tk.Frame(centro, bg="#C9A227", height=2).pack(fill="x", pady=(0,20))
usuario_var=tk.StringVar(value=""); usuario_real=tk.StringVar(value=""); nombre_seleccionado=tk.StringVar(value=""); recordar_var=tk.BooleanVar(value=True)
def refrescar_listas_login():
    global docente_grado_map, lista_directores
    docente_grado_map=get_docentes_dict(); lista_directores=get_directores()
def brillo_entry(frame, on=True):
    frame.config(highlightbackground="#C9A227" if on else "#E2E8F0", highlightthickness=2 if on else 1)
tk.Label(centro, text="USUARIO", bg="white", fg="#334155", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0,6))
user_frame=tk.Frame(centro, bg="white", highlightbackground="#E2E8F0", highlightthickness=1); user_frame.pack(fill="x", pady=(0,14))
tk.Label(user_frame, text="  ◉  ", bg="white", fg="#0B2447", font=("Segoe UI", 11)).pack(side="left")
entry_usuario=tk.Entry(user_frame, bd=0, bg="white", fg="#0F172A", insertbackground="#0B2447", font=("Segoe UI", 11))
entry_usuario.pack(side="left", fill="x", expand=True, padx=6, pady=11)
# ===== YA VIENE PUESTO: Director / 123 =====
entry_usuario.insert(0, "Director")
entry_usuario.bind("<FocusIn>", lambda e: brillo_entry(user_frame, True))
entry_usuario.bind("<FocusOut>", lambda e: brillo_entry(user_frame, False))
tk.Label(centro, text="CONTRASEÑA", bg="white", fg="#334155", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0,6))
pass_frame=tk.Frame(centro, bg="white", highlightbackground="#E2E8F0", highlightthickness=1); pass_frame.pack(fill="x", pady=(0,14))
tk.Label(pass_frame, text="  ◆  ", bg="white", fg="#0B2447", font=("Segoe UI", 11)).pack(side="left")
entry_pass=tk.Entry(pass_frame, bd=0, bg="white", fg="#0F172A", insertbackground="#0B2447", font=("Segoe UI", 11), show="•")
entry_pass.pack(side="left", fill="x", expand=True, padx=6, pady=11)
entry_pass.insert(0, "123")
entry_pass.bind("<FocusIn>", lambda e: brillo_entry(pass_frame, True))
entry_pass.bind("<FocusOut>", lambda e: brillo_entry(pass_frame, False))
fila_extra=tk.Frame(centro, bg="white"); fila_extra.pack(fill="x", pady=(0,16))
tk.Checkbutton(fila_extra, text="Recordarme", variable=recordar_var, bg="white", fg="#475569", font=("Segoe UI", 10), activebackground="white", bd=0).pack(side="left")
lbl_forgot=tk.Label(fila_extra, text="¿Olvidaste tu contraseña?", bg="white", fg="#1E40AF", font=("Segoe UI", 10, "underline"), cursor="hand2"); lbl_forgot.pack(side="right")
lbl_forgot.bind("<Button-1>", lambda e: messagebox.showinfo("Contraseña", "La contraseña general es: 123\n\nUsuario director: Director"))
btn_acceso=tk.Button(centro, text="INICIAR SESIÓN  →", bg="#0B2447", fg="white", bd=0, font=("Segoe UI", 11, "bold"), pady=13, cursor="hand2", command=lambda: login())
btn_acceso.pack(fill="x")
btn_acceso.bind("<Enter>", lambda e: btn_acceso.config(bg="#19376D"))
btn_acceso.bind("<Leave>", lambda e: btn_acceso.config(bg="#0B2447"))
kpi_login_frame=tk.Frame(login_centro, bg="#F1F5F9"); kpi_login_frame.pack(fill="x", pady=(18,0))
def get_kpis_globales():
    todos=get_todos_alumnos(); total=len(todos)
    asist=sum(1 for _,_,e in todos if "Asistencia" in e); faltas=sum(1 for _,_,e in todos if "Falta" in e); retardos=sum(1 for _,_,e in todos if "Retardo" in e)
    pct=int((asist/total*100)) if total else 0
    db_execute("SELECT COUNT(*) FROM docentes"); n_doc=cur.fetchone()[0]
    db_execute("SELECT COUNT(*) FROM pendientes"); n_pen=cur.fetchone()[0]
    db_execute("SELECT COUNT(*) FROM incidencias"); n_rep=cur.fetchone()[0]
    db_execute("SELECT COUNT(*) FROM directores"); n_dir=cur.fetchone()[0]
    return {"total":total,"asist":asist,"faltas":faltas,"retardos":retardos,"pct":pct,"docentes":n_doc,"pendientes":n_pen,"reportes":n_rep,"directores":n_dir}
def actualizar_kpis_login():
    try: k=get_kpis_globales()
    except: k={"total":0,"docentes":0,"pct":0,"pendientes":0}
    datos=[("ALUMNOS", k["total"]), ("DOCENTES", k["docentes"]), ("ASISTENCIA", f"{k['pct']}%"), ("PENDIENTES", k["pendientes"])]
    for w in kpi_login_frame.winfo_children(): w.destroy()
    def crear_kpi(i):
        if i>=len(datos): return
        titulo, valor=datos[i]
        card=tk.Frame(kpi_login_frame, bg="white", padx=12, pady=10, highlightbackground="#E2E8F0", highlightthickness=1)
        card.grid(row=0, column=i, padx=5, sticky="nsew")
        kpi_login_frame.grid_columnconfigure(i, weight=1)
        tk.Label(card, text=titulo, bg="white", fg="#64748B", font=("Segoe UI", 8, "bold")).pack()
        lbl_val=tk.Label(card, text="0", bg="white", fg="#0B2447", font=("Segoe UI", 17, "bold")); lbl_val.pack()
        if isinstance(valor, str) and "%" in valor:
            lbl_val.config(text=valor)
        else:
            def contar(v=0, final=valor, lbl=lbl_val):
                if v<=final:
                    lbl.config(text=str(v)); root.after(28, lambda: contar(v+1, final, lbl))
                else: lbl.config(text=str(final))
            contar()
        tk.Frame(card, bg="#C9A227", height=2).pack(fill="x", pady=(6,0))
        root.after(180*(i+1), lambda: crear_kpi(i+1))
    crear_kpi(0)
actualizar_kpis_login()
entry_usuario.bind("<Return>", lambda e: login())
entry_pass.bind("<Return>", lambda e: login())

def crear_sidebar(principal, botones, comando_salir):
    ancho=int(max(210, min(260, root.winfo_screenwidth()*0.19)))
    sidebar=tk.Frame(principal, bg=NAVY, width=ancho)
    sidebar.grid(row=0, column=0, sticky="ns"); sidebar.grid_propagate(False)
    tk.Label(sidebar, text="NEZAHUALCÓYOTL", bg=NAVY, fg=BLANCO, font=("Segoe UI",13,"bold"), wraplength=ancho-20).pack(anchor="w", padx=18, pady=(20,2))
    tk.Label(sidebar, text="Primaria  •  Gestión Escolar", bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",10)).pack(anchor="w", padx=18, pady=(0,18))
    tk.Frame(sidebar, bg=NAVY2, height=1).pack(fill="x", padx=18, pady=(0,12))
    for txt, cmd in botones:
        b=tk.Button(sidebar, text=f"  {txt}", bg=NAVY, fg="#DBEAFE", bd=0, anchor="w", padx=18, pady=11, font=("Segoe UI",11), activebackground=NAVY2, command=cmd)
        b.pack(fill="x", pady=1)
        b.bind("<Enter>", lambda e, btn=b: btn.config(bg=NAVY2, fg=BLANCO))
        b.bind("<Leave>", lambda e, btn=b: btn.config(bg=NAVY, fg="#DBEAFE"))
    tk.Label(sidebar, text=f"Usuario:\n{nombre_seleccionado.get()}", bg=NAVY, fg=AZUL_PASTEL, font=("Segoe UI",10), wraplength=ancho-20, justify="left").pack(side="bottom", anchor="w", padx=18, pady=18)
    return sidebar
def crear_header(parent, titulo, comando_salir):
    header=tk.Frame(parent, bg=NAVY); header.pack(fill="x")
    tk.Label(header, text=titulo, bg=NAVY, fg=BLANCO, font=("Segoe UI",fs(13),"bold"), wraplength=int(sw*0.55)).pack(side="left", padx=20, pady=12)
    btn=tk.Button(header, text="⬅  Cerrar sesión", bg="#DC2626", fg=BLANCO, bd=0, font=("Segoe UI",fs(11),"bold"), padx=16, pady=6, cursor="hand2", command=comando_salir)
    btn.pack(side="right", padx=16, pady=8)
    btn.bind("<Enter>", lambda e: btn.config(bg="#B91C1C")); btn.bind("<Leave>", lambda e: btn.config(bg="#DC2626"))
    return header
def dialogo_acoplado(titulo, mensaje):
    win=tk.Toplevel(root); win.configure(bg=BLANCO); win.transient(root); win.grab_set()
    w=int(min(460, sw*0.85)); h=220
    x=(win.winfo_screenwidth()//2)-(w//2); y=(win.winfo_screenheight()//2)-(h//2)
    win.geometry(f"{w}x{h}+{x}+{y}")
    tk.Label(win, text=titulo, bg=BLANCO, font=("Segoe UI",14,"bold"), fg=NAVY, wraplength=w-40).pack(pady=18)
    tk.Label(win, text=mensaje, bg=BLANCO, font=("Segoe UI",11), wraplength=w-40, justify="center").pack(pady=8)
    tk.Button(win, text="Aceptar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=8, padx=24, command=win.destroy).pack(pady=14)
def crear_dashboard(parent, titulo_dashboard="Panel General"):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=12)
    tk.Label(header, text=titulo_dashboard, bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold"), wraplength=int(sw*0.55)).pack(side="left", padx=18)
    tk.Label(header, text=f"{date.today()}", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    k=get_kpis_globales()
    cols=4 if sw>=1200 else 2
    grid=tk.Frame(inner, bg=GRIS_BG); grid.pack(fill="x", padx=pad(20), pady=4)
    for c in range(cols): grid.grid_columnconfigure(c, weight=1, uniform="kpi")
    def kpi_card(idx, titulo, valor, subtitulo, color, sufijo=""):
        card=tk.Frame(grid, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=14)
        card.grid(row=idx//cols, column=idx%cols, padx=8, pady=8, sticky="nsew")
        tk.Frame(card, bg=color, height=3).pack(fill="x", pady=(0,10))
        tk.Label(card, text=titulo.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold"), wraplength=180).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(26),"bold")); lbl.pack(anchor="w", pady=(4,2)); animar_conteo(lbl, valor, sufijo)
        tk.Label(card, text=subtitulo, bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10), wraplength=180).pack(anchor="w")
        fondo_bar=tk.Frame(card, bg=GRIS_LINE, height=6); fondo_bar.pack(fill="x", pady=(10,0))
        bar=tk.Frame(fondo_bar, bg=color, height=6); bar.place(x=0, y=0, relheight=1)
        pct=(valor/max(k["total"],1)) if titulo not in ["% Asistencia","Docentes","Pendientes","Incidencias"] else (valor/100 if titulo=="% Asistencia" else 0.7)
        animar_barra(bar, pct)
    datos_kpi=[("Total Alumnos",k["total"],f"En {len(GRADOS)} grados",NAVY,""),("Asistencia Hoy",k["asist"],"Alumnos presentes",AZUL_SERIO,""),("Faltas",k["faltas"],"Requieren seguimiento",NAVY2,""),("Retardos",k["retardos"],"3 retardos = 1 falta",AMBAR,""),("% Asistencia",k["pct"],"Meta: 95% o más",AZUL_MEDIO,"%"),("Docentes",k["docentes"],"Plantilla activa",TEAL,""),("Pendientes",k["pendientes"],"Tareas de Dirección",AZUL_CLARO,""),("Incidencias",k["reportes"],"Incidencias registradas",NAVY2,"")]
    for i,(t,v,s,c,suf) in enumerate(datos_kpi): kpi_card(i,t,v,s,c,suf)
    resumen=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); resumen.pack(fill="both", expand=True, padx=pad(28), pady=12)
    tk.Label(resumen, text="Asistencia por grado", bg=BLANCO, fg=NAVY, font=("Segoe UI",13,"bold")).pack(anchor="w", padx=18, pady=(14,8))
    for i,g in enumerate(GRADOS):
        alumnos=get_alumnos(g); total_g=len(alumnos); asist_g=sum(1 for _,_,e in alumnos if "Asistencia" in e); pct_g=(asist_g/total_g*100) if total_g else 0
        row=tk.Frame(resumen, bg=BLANCO); row.pack(fill="x", padx=18, pady=4)
        tk.Label(row, text=f"{g}°", bg=BLANCO, fg=NAVY, font=("Segoe UI",11,"bold"), width=12, anchor="w").pack(side="left")
        tk.Label(row, text=f"{asist_g}/{total_g}", bg=BLANCO, fg=SLATE, font=("Segoe UI",11), width=10).pack(side="left")
        fondo=tk.Frame(row, bg=GRIS_LINE, height=10); fondo.pack(side="left", fill="x", expand=True, padx=8)
        bar=tk.Frame(fondo, bg=COLORES_GRADOS[i], height=10); bar.place(x=0, y=0, relheight=1); animar_barra(bar, pct_g/100)
        tk.Label(row, text=f"{int(pct_g)}%", bg=BLANCO, fg=NAVY, font=("Segoe UI",11,"bold"), width=6).pack(side="left")
def crear_vista_historial_pendientes(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text="Historial de Pendientes", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    tk.Button(header, text="Borrar Historial", bg="#DC2626", fg=BLANCO, bd=0, font=("Segoe UI",10,"bold"), padx=12, pady=6, command=lambda: [db_execute("DELETE FROM historial_pendientes"), db_commit(), crear_vista_historial_pendientes(parent)]).pack(side="right", padx=14)
    cont=tk.Frame(inner, bg=GRIS_BG); cont.pack(fill="both", expand=True, padx=pad(28), pady=8)
    datos=get_historial()
    if not datos:
        tk.Label(cont, text="Aún no hay historial.\nCompleta o borra un pendiente y aquí aparece.", bg=GRIS_BG, font=("Segoe UI",12,"bold"), fg=NAVY).pack(pady=30); return
    for texto, accion, fecha in datos:
        color="#0E7490" if accion=="Completado" else "#DC2626"
        row=tk.Frame(cont, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); row.pack(fill="x", pady=4)
        tk.Label(row, text="✅" if accion=="Completado" else "🗑️", bg=BLANCO, font=("Segoe UI",14)).pack(side="left")
        tk.Label(row, text=texto, bg=BLANCO, font=("Segoe UI",12,"bold"), fg=NAVY).pack(side="left", padx=8)
        tk.Label(row, text=f"{accion}  •  {fecha}", bg=color, fg=BLANCO, font=("Segoe UI",10,"bold"), padx=10, pady=4).pack(side="right")
def crear_vista_pendientes(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text="Pendientes  •  Dirección", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    tk.Button(header, text="📜 Ver Historial", bg=NAVY2, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=7, command=lambda: crear_vista_historial_pendientes(parent)).pack(side="right", padx=14)
    form=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=12); form.pack(fill="x", padx=pad(28), pady=(6,10))
    tk.Label(form, text="Nuevo pendiente", bg=BLANCO, fg=NAVY, font=("Segoe UI",11,"bold")).pack(side="left")
    e_nuevo=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", bg=BLANCO, fg=SLATE); e_nuevo.pack(side="left", padx=12, fill="x", expand=True, ipady=6)
    def agregar():
        if not e_nuevo.get().strip(): messagebox.showwarning("Aviso","Escribe un pendiente primero"); return
        add_pendiente(e_nuevo.get().strip()); e_nuevo.delete(0, tk.END); refrescar(); dialogo_acoplado("Guardado", "Pendiente agregado correctamente - Guardado en MySQL")
    tk.Button(form, text="Agregar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=18, pady=8, cursor="hand2", command=agregar).pack(side="left", padx=4)
    e_nuevo.bind("<Return>", lambda e: agregar())
    contenedor=tk.Frame(inner, bg=GRIS_BG); contenedor.pack(fill="both", expand=True, padx=pad(28), pady=6)
    def refrescar():
        for w in contenedor.winfo_children(): w.destroy()
        pens=get_pendientes()
        if not pens:
            tk.Label(contenedor, text="Sin pendientes. Todo en orden.", bg=GRIS_BG, font=("Segoe UI",13,"bold"), fg=AZUL_SERIO).pack(pady=30); return
        for pid,p in pens:
            row=tk.Frame(contenedor, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=12); row.pack(fill="x", pady=5)
            tk.Label(row, text="▸", bg=BLANCO, fg=NAVY, font=("Segoe UI",14,"bold")).pack(side="left")
            tk.Label(row, text=p, bg=BLANCO, font=("Segoe UI",12), fg=NAVY, anchor="w", wraplength=int(sw*0.45)).pack(side="left", padx=10, fill="x", expand=True)
            for txt, bgc, cmd in [("Completar", AZUL_SERIO, lambda i=pid: [del_pendiente(i, "Completado"), refrescar()]), ("Editar", NAVY2, lambda i=pid, t=p: editar(i,t)), ("Eliminar", NAVY, lambda i=pid: [del_pendiente(i, "Eliminado"), refrescar()])]:
                b=tk.Button(row, text=txt, bg=bgc, fg=BLANCO, bd=0, font=("Segoe UI",10,"bold"), padx=10, pady=6, cursor="hand2", command=cmd); b.pack(side="right", padx=3)
    def editar(pid, txt):
        nuevo=simpledialog.askstring("Editar pendiente", "Corrige:", initialvalue=txt)
        if nuevo and nuevo.strip(): update_pendiente(pid, nuevo.strip()); refrescar()
    refrescar()
def crear_tabla_asistencia_con_colores(parent, grado_actual="Tercero", solo_lectura=False):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text=f"Asistencia  •  {grado_actual}°", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    tk.Label(header, text=f"{date.today()}", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(side="right", padx=18)
    datos=get_alumnos(grado_actual); total=max(len(datos),1)
    a=sum(1 for _,_,e in datos if "Asistencia" in e); f=sum(1 for _,_,e in datos if "Falta" in e); r=sum(1 for _,_,e in datos if "Retardo" in e); pct=int(a/total*100)
    kpi_frame=tk.Frame(inner, bg=GRIS_BG); kpi_frame.pack(fill="x", padx=pad(20), pady=4)
    cols_kpi=4 if sw>=1200 else 2
    for c in range(cols_kpi): kpi_frame.grid_columnconfigure(c, weight=1, uniform="kpi2")
    def kpi_mini(idx,titulo, valor, color, sufijo=""):
        card=tk.Frame(kpi_frame, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); card.grid(row=idx//cols_kpi, column=idx%cols_kpi, padx=8, pady=6, sticky="nsew")
        tk.Label(card, text=titulo.upper(), bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10,"bold")).pack(anchor="w")
        lbl=tk.Label(card, text="0", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(22),"bold")); lbl.pack(anchor="w"); animar_conteo(lbl, valor, sufijo)
    kpi_mini(0,"Asistencia",a,AZUL_SERIO); kpi_mini(1,"Faltas",f,NAVY2); kpi_mini(2,"Retardos",r,AMBAR); kpi_mini(3,"% Asistencia",pct,AZUL_MEDIO,"%")
    reglas=tk.Frame(inner, bg="#DBEAFE", highlightbackground=GRIS_LINE, highlightthickness=1, padx=12, pady=8); reglas.pack(fill="x", padx=pad(28), pady=6)
    tk.Label(reglas, text="Reglas:  3 retardos = 1 falta  •  4 faltas = citatorio  •  5 o más faltas = sanción  •  Solo el docente califica", bg="#DBEAFE", font=("Segoe UI",10,"bold"), fg=NAVY, wraplength=int(sw*0.6)).pack()
    btns=tk.Frame(inner, bg=GRIS_BG); btns.pack(fill="x", padx=pad(28), pady=6)
    tabla_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=pad(28), pady=6)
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
        if solo_lectura:
            messagebox.showinfo("Solo lectura","Solo el docente califica este grupo"); return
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
        set_estado(nom_alumno,grado_actual,nuevo); set_contador(grado_actual,nom_alumno,cont["retardos"],cont["faltas"]); crear_tabla_asistencia_con_colores(parent, grado_actual=grado_actual, solo_lectura=solo_lectura)
    if not solo_lectura:
        tk.Button(btns, text="Cambiar estado:  ✅ → ❌ → ⏰", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=cambiar).pack(side="left", padx=3)
        tk.Button(btns, text="Guardar", bg=AZUL_SERIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=lambda: dialogo_acoplado("Guardado", f"Lista {grado_actual}° guardada en MySQL")).pack(side="left", padx=4)
    tk.Button(btns, text="Volver", bg=NAVY2, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=lambda: parent.cambiar_a_grados()).pack(side="left", padx=4)
    tabla.bind("<Double-1>", cambiar)
def crear_vista_calificar_alumnos(parent, nombre_docente_actual):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    grado_doc=docente_grado_map.get(nombre_docente_actual, "General")
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text=f"Calificar Alumnos  •  {grado_doc}°  •  {nombre_docente_actual}", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    tk.Label(inner, text="Dale clic a un alumno y luego a Cambiar estado para calificar: ✅ Asistencia, ❌ Falta, ⏰ Retardo. Se guarda en MySQL.", bg=GRIS_BG, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(anchor="w", padx=pad(28), pady=6)
    sub=tk.Frame(inner, bg=GRIS_BG); sub.pack(fill="both", expand=True)
    sub.cambiar_a_grados=lambda: None
    crear_tabla_asistencia_con_colores(sub, grado_actual=grado_doc, solo_lectura=False)
def crear_vista_justificar(parent, nombre_docente_actual):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    grado_doc=docente_grado_map.get(nombre_docente_actual, "General")
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text=f"Justificar Faltas  •  {grado_doc}°  •  {nombre_docente_actual}", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    tk.Label(inner, text="Solo aparecen alumnos con faltas o retardos. Al justificar se les quita 1 falta o 1 retardo y queda como Justificado.", bg=GRIS_BG, fg=GRIS_TEXTO, font=("Segoe UI",11)).pack(anchor="w", padx=pad(28), pady=6)
    form=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=12); form.pack(fill="x", padx=pad(28), pady=6)
    tk.Label(form, text="Alumno:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0)
    combo_alumno=ttk.Combobox(form, values=[], width=28, font=("Segoe UI",11)); combo_alumno.grid(row=0, column=1, padx=8)
    tk.Label(form, text="Motivo:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=2)
    e_motivo=tk.Entry(form, font=("Segoe UI",11), width=32); e_motivo.grid(row=0, column=3, padx=8, ipady=5)
    tabla_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=pad(28), pady=6)
    cols=("Alumno","Grado","Faltas","Retardos","Estado")
    tabla=ttk.Treeview(tabla_frame, columns=cols, show="headings", height=11)
    for c in cols: tabla.heading(c, text=c)
    tabla.column("Alumno", width=170); tabla.column("Grado", width=80, anchor="center"); tabla.column("Faltas", width=80, anchor="center"); tabla.column("Retardos", width=90, anchor="center"); tabla.column("Estado", width=160, anchor="center")
    tabla.pack(side="left", fill="both", expand=True, padx=8, pady=8)
    def refrescar():
        for i in tabla.get_children(): tabla.delete(i)
        lista=[]
        for nom, grupo, est in get_alumnos(grado_doc):
            cont=get_contador(grado_doc, nom)
            if cont["faltas"]>0 or cont["retardos"]>0 or "Falta" in est or "Retardo" in est:
                tabla.insert("", "end", values=(nom, grupo, cont["faltas"], cont["retardos"], est))
                lista.append(nom)
        combo_alumno["values"]=lista
        if lista: combo_alumno.current(0)
    def justificar():
        alum=combo_alumno.get().strip(); motivo=e_motivo.get().strip()
        if not alum: messagebox.showwarning("Aviso","Elige un alumno"); return
        if not motivo: messagebox.showwarning("Aviso","Escribe el motivo de la justificación"); return
        cont=get_contador(grado_doc, alum)
        if cont["faltas"]>0: cont["faltas"]-=1
        elif cont["retardos"]>0: cont["retardos"]-=1
        else: messagebox.showinfo("Aviso","Este alumno ya no tiene faltas ni retardos para justificar"); return
        set_contador(grado_doc, alum, cont["retardos"], cont["faltas"])
        set_estado(alum, grado_doc, "✅ Justificado")
        add_incidencia(alum, grado_doc, f"JUSTIFICANTE: {motivo}", str(date.today()), nombre_docente_actual)
        e_motivo.delete(0, tk.END); refrescar()
        dialogo_acoplado("Justificado", f"{alum}\nMotivo: {motivo}\n\nAhora le quedan {cont['faltas']} faltas y {cont['retardos']} retardos.")
    tk.Button(form, text="✅ Justificar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=16, pady=8, command=justificar).grid(row=0, column=4, padx=8)
    e_motivo.bind("<Return>", lambda e: justificar()); refrescar()
def crear_vista_incidencias(parent, nombre_docente_actual):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    grado_doc=docente_grado_map.get(nombre_docente_actual, "General")
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text=f"Incidencias Tipo Excel  •  {grado_doc}°", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    ley=tk.Frame(inner, bg="#DBEAFE", highlightbackground=GRIS_LINE, highlightthickness=1, padx=12, pady=8); ley.pack(fill="x", padx=pad(28), pady=6)
    tk.Label(ley, text="🟢 0 = Sin incidencias   🟡 1 = Primera advertencia   🟠 2 = Cuidado   🔴 3 o más = Ya no es incidencia, es SANCIÓN", bg="#DBEAFE", font=("Segoe UI",10,"bold"), fg=NAVY, wraplength=int(sw*0.6)).pack()
    form=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=12); form.pack(fill="x", padx=pad(28), pady=6)
    tk.Label(form, text="Alumno:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0)
    alumnos_grado=[a for a,g,e in get_alumnos(grado_doc)]
    combo_alumno=ttk.Combobox(form, values=alumnos_grado, width=28, font=("Segoe UI",11)); combo_alumno.grid(row=0, column=1, padx=8)
    if alumnos_grado: combo_alumno.current(0)
    tk.Label(form, text="Motivo:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=2)
    e_motivo=tk.Entry(form, font=("Segoe UI",11), width=30); e_motivo.grid(row=0, column=3, padx=8, ipady=5)
    tabla_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=pad(28), pady=6)
    cols=("Alumno","Grado","Total","Estado","Último Motivo","Fecha")
    tabla=ttk.Treeview(tabla_frame, columns=cols, show="headings", height=11)
    for c in cols: tabla.heading(c, text=c)
    tabla.column("Alumno", width=170); tabla.column("Grado", width=80, anchor="center"); tabla.column("Total", width=60, anchor="center"); tabla.column("Estado", width=160, anchor="center"); tabla.column("Último Motivo", width=220); tabla.column("Fecha", width=110, anchor="center")
    tabla.pack(side="left", fill="both", expand=True, padx=8, pady=8)
    tabla.tag_configure("CERO", background="#DBEAFE", foreground="#0B2447"); tabla.tag_configure("UNO", background="#FEF9C3", foreground="#854D0E"); tabla.tag_configure("DOS", background="#FED7AA", foreground="#9A3412"); tabla.tag_configure("TRES", background="#FECACA", foreground="#991B1B")
    def refrescar():
        for i in tabla.get_children(): tabla.delete(i)
        for nom, grupo, est in get_alumnos(grado_doc):
            total=get_num_incidencias_alumno(nom, grado_doc)
            db_execute("SELECT motivo, fecha FROM incidencias WHERE alumno=%s AND grado=%s ORDER BY id DESC LIMIT 1", (nom, grado_doc)); ult=cur.fetchone()
            motivo=ult[0] if ult else "—"; fecha=ult[1] if ult else "—"
            if total==0: estado="🟢 Sin incidencias"; tag="CERO"
            elif total==1: estado="🟡 1ra Advertencia"; tag="UNO"
            elif total==2: estado="🟠 2 - Cuidado"; tag="DOS"
            else: estado="🔴 3+ SANCIÓN"; tag="TRES"
            tabla.insert("", "end", values=(nom, grupo, total, estado, motivo, fecha), tags=(tag,))
    def agregar():
        alum=combo_alumno.get().strip(); motivo=e_motivo.get().strip()
        if not alum or not motivo: messagebox.showwarning("Aviso","Elige alumno y escribe motivo"); return
        total_antes=get_num_incidencias_alumno(alum, grado_doc)
        add_incidencia(alum, grado_doc, motivo, str(date.today()), nombre_docente_actual)
        total_despues=total_antes+1
        if total_despues==1: dialogo_acoplado("⚠️ Primera Incidencia", f"{alum}\nTiene 1 de 3 incidencias.\n\nOJO: A la 3ra ya NO será una incidencia,\nserá una SANCIÓN y se llamará a su tutor.")
        elif total_despues==2: dialogo_acoplado("⚠️ Segunda Incidencia", f"{alum}\nYa lleva 2 de 3.\n\nSi comete UNA MÁS, ya no es incidencia,\nse convierte en SANCIÓN.")
        elif total_despues>=3: dialogo_acoplado("🔴 SANCIÓN", f"{alum}\nYa llegó a {total_despues} incidencias.\n\nYa NO es una incidencia, es SANCIÓN.\nSe debe citar a su tutor y registrar en Dirección.")
        e_motivo.delete(0, tk.END); refrescar()
    def eliminar():
        sel=tabla.selection()
        if not sel: messagebox.showwarning("Aviso","Selecciona un alumno en la tabla"); return
        alum=tabla.item(sel[0])["values"][0]
        db_execute("SELECT id FROM incidencias WHERE alumno=%s AND grado=%s ORDER BY id DESC LIMIT 1", (alum, grado_doc)); r=cur.fetchone()
        if not r: messagebox.showinfo("Aviso","Este alumno no tiene incidencias para borrar"); return
        if messagebox.askyesno("Borrar", f"¿Borrar la última incidencia de {alum}?"):
            db_execute("DELETE FROM incidencias WHERE id=%s", (r[0],)); db_commit(); refrescar(); dialogo_acoplado("Borrado", f"Se borró la última incidencia de {alum}")
    tk.Button(form, text="➕ Agregar Incidencia", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=agregar).grid(row=0, column=4, padx=8)
    tk.Button(inner, text="🗑️ Eliminar última incidencia del alumno seleccionado", bg="#DC2626", fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=eliminar).pack(pady=6)
    e_motivo.bind("<Return>", lambda e: agregar()); refrescar()
def crear_vista_conducta_docente(parent, nombre_docente_actual):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    grado_doc=docente_grado_map.get(nombre_docente_actual, "General")
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text=f"Reporte de Conducta  •  {grado_doc}°", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    form=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=18, pady=16); form.pack(fill="x", padx=pad(28), pady=10)
    tk.Label(form, text="Alumno", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0, sticky="w")
    e_alumno=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=30); e_alumno.grid(row=0, column=1, padx=10, pady=6, ipady=6)
    tk.Label(form, text="Motivo", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=1, column=0, sticky="w")
    e_incid=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=30); e_incid.grid(row=1, column=1, padx=10, pady=6, ipady=6)
    def registrar():
        if not e_alumno.get().strip() or not e_incid.get().strip(): messagebox.showwarning("Aviso","Llena alumno y motivo"); return
        total_antes=get_num_incidencias_alumno(e_alumno.get().strip(), grado_doc)
        add_incidencia(e_alumno.get().strip(), grado_doc, e_incid.get().strip(), str(date.today()), nombre_docente_actual)
        if total_antes+1==1: dialogo_acoplado("⚠️ Primera Incidencia", f"{e_alumno.get()}\nTiene 1 de 3.\nA la 3ra ya NO será incidencia, será SANCIÓN.")
        elif total_antes+1>=3: dialogo_acoplado("🔴 SANCIÓN", f"{e_alumno.get()}\nYa tiene {total_antes+1}. Ya no es incidencia, es SANCIÓN.")
        else: dialogo_acoplado("Registrado", f"Incidencia de {e_alumno.get()} guardada en MySQL")
        e_alumno.delete(0, tk.END); e_incid.delete(0, tk.END)
    tk.Button(form, text=f"Registrar en {grado_doc}°", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=registrar).grid(row=2, column=0, columnspan=2, pady=12, sticky="ew")
def crear_vista_mis_reportes_docente(parent, nombre_docente_actual, es_director=False):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    titulo="Incidencias  •  Toda la Primaria" if es_director else f"Mis Incidencias  •  {docente_grado_map.get(nombre_docente_actual, '')}"
    tk.Label(header, text=titulo, bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    tabla_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=pad(28), pady=10)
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
        if cont==0: tabla.insert("", "end", values=("Sin incidencias","—","Ve a Conducta y registra una","—","—"))
    refrescar()
    tk.Button(inner, text="Actualizar", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=refrescar).pack(pady=8)
def crear_vista_buscar_alumnos(parent, grado_filtro=None):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text="Buscar Alumnos", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    buscador_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=12, pady=10); buscador_frame.pack(fill="x", padx=pad(28), pady=10)
    tk.Label(buscador_frame, text="Buscar:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).pack(side="left", padx=6)
    entry_buscar=tk.Entry(buscador_frame, bd=0, font=("Segoe UI",12), fg=NAVY, bg=BLANCO); entry_buscar.pack(side="left", fill="x", expand=True, padx=6, ipady=6)
    entry_buscar.insert(0, "Escribe: Juan, Ana, Maria...")
    entry_buscar.bind("<FocusIn>", lambda e: entry_buscar.delete(0, tk.END) if entry_buscar.get()=="Escribe: Juan, Ana, Maria..." else None)
    chips_frame=tk.Frame(inner, bg=GRIS_BG); chips_frame.pack(fill="x", padx=pad(28), pady=(0,8))
    filtro_actual={"grado": grado_filtro or "Todos"}; botones_chips={}
    def set_filtro(g):
        filtro_actual["grado"]=g
        for k,b in botones_chips.items(): b.config(bg=NAVY if k==g else BLANCO, fg=BLANCO if k==g else NAVY)
        filtrar()
    for g in ["Todos"]+GRADOS:
        b=tk.Button(chips_frame, text=g, bg=NAVY if g==filtro_actual["grado"] else BLANCO, fg=BLANCO if g==filtro_actual["grado"] else NAVY, bd=1, relief="solid", font=("Segoe UI",10,"bold"), padx=14, pady=7, cursor="hand2", command=lambda gg=g: set_filtro(gg))
        b.pack(side="left", padx=4, pady=2); botones_chips[g]=b
    lbl_result=tk.Label(inner, text="", bg=GRIS_BG, font=("Segoe UI",11,"bold"), fg=NAVY, anchor="w"); lbl_result.pack(fill="x", padx=pad(28), pady=(2,6))
    contenedor_res=tk.Frame(inner, bg=GRIS_BG); contenedor_res.pack(fill="both", expand=True, padx=pad(28), pady=4)
    def filtrar(*args):
        txt=entry_buscar.get().lower().strip()
        if txt=="escribe: juan, ana, maria...": txt=""
        for w in contenedor_res.winfo_children(): w.destroy()
        filtrados=[]
        for nom, grupo, est in get_todos_alumnos():
            if filtro_actual["grado"]!="Todos" and grupo!=filtro_actual["grado"]: continue
            if txt and txt not in nom.lower(): continue
            filtrados.append((nom,grupo,est))
        lbl_result.config(text=f"{len(filtrados)} alumnos encontrados  •  Grado: {filtro_actual['grado']}")
        if not filtrados:
            tk.Label(contenedor_res, text="No se encontró ningún alumno", bg=GRIS_BG, font=("Segoe UI",12,"bold"), fg=NAVY).pack(pady=30); return
        for nom,grupo,est in filtrados[:80]:
            color=COLORES_GRADOS[GRADOS.index(grupo)] if grupo in GRADOS else NAVY
            row=tk.Frame(contenedor_res, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=14, pady=10); row.pack(fill="x", pady=4)
            tk.Label(row, text=nom, bg=BLANCO, font=("Segoe UI",12,"bold"), fg=NAVY).pack(side="left", padx=6)
            tk.Label(row, text=f"{grupo}°", bg=color, fg=BLANCO, font=("Segoe UI",10,"bold"), padx=10, pady=3).pack(side="left", padx=8)
            tk.Label(row, text=est, bg=BLANCO, font=("Segoe UI",11), fg=AZUL_SERIO if "Asistencia" in est else NAVY2).pack(side="right", padx=6)
    entry_buscar.bind("<KeyRelease>", filtrar); filtrar()
def crear_vista_gestion_docentes(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text="Plantilla Docente", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    form=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=16, pady=12); form.pack(fill="x", padx=pad(28), pady=6)
    tk.Label(form, text="Nombre:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0)
    entry_doc=tk.Entry(form, font=("Segoe UI",11), bd=1, relief="solid", width=26); entry_doc.grid(row=0, column=1, padx=10, ipady=6)
    tk.Label(form, text="Grado:", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=2)
    combo_grado=ttk.Combobox(form, values=GRADOS, width=12, font=("Segoe UI",11)); combo_grado.grid(row=0, column=3, padx=10); combo_grado.current(0)
    btns=tk.Frame(inner, bg=GRIS_BG); btns.pack(fill="x", padx=pad(28), pady=(0,8))
    def refrescar():
        for i in tabla.get_children(): tabla.delete(i)
        for idx,(doc,grd,tipo) in enumerate(get_docentes(),1): tabla.insert("", "end", values=(idx,doc,grd,tipo))
    def agregar():
        nombre=entry_doc.get().strip(); grado=combo_grado.get()
        if not nombre: messagebox.showwarning("Aviso","Escribe el nombre del docente"); return
        db_execute("SELECT COUNT(*) FROM docentes WHERE grado=%s AND tipo='Titular'", (grado,)); ya=cur.fetchone()[0]>0; tipo="Titular"
        if ya:
            if not messagebox.askyesno("Sustituto", f"Ya hay Titular en {grado}°. ¿Agregar como Sustituto?"): return
            tipo="Sustituto"
        try: db_execute("INSERT INTO docentes (nombre, grado, tipo) VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE grado=VALUES(grado), tipo=VALUES(tipo)", (nombre,grado,tipo)); db_commit()
        except Exception as e: messagebox.showerror("Error", str(e)); return
        refrescar_listas_login(); entry_doc.delete(0, tk.END); refrescar(); dialogo_acoplado("Agregado", f"{nombre} a {grado}° como {tipo} - Guardado en MySQL")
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
    tk.Button(btns, text="Agregar docente", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=18, cursor="hand2", command=agregar).pack(side="left", padx=4)
    tk.Button(btns, text="Editar", bg=AZUL_SERIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=editar).pack(side="left", padx=4)
    tk.Button(btns, text="Quitar", bg=NAVY2, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=quitar).pack(side="left", padx=4)
    tabla_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=pad(28), pady=6)
    tabla=ttk.Treeview(tabla_frame, columns=("No","Docente","Grado","Tipo"), show="headings", height=12)
    for c in ["No","Docente","Grado","Tipo"]: tabla.heading(c, text=c)
    tabla.column("No", width=50, anchor="center")
    scroll=ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview); tabla.configure(yscrollcommand=scroll.set)
    tabla.pack(side="left", fill="both", expand=True, padx=8, pady=8); scroll.pack(side="right", fill="y")
    refrescar()
def crear_vista_alta_alumno(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    tk.Label(inner, text="Dar de alta Alumno  •  Director", bg=GRIS_BG, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(anchor="w", padx=pad(28), pady=18)
    form=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1, padx=18, pady=16); form.pack(fill="x", padx=pad(28), pady=10)
    tk.Label(form, text="Nombre del alumno", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=0, column=0, sticky="w")
    e_nombre=tk.Entry(form, font=("Segoe UI",11), width=30); e_nombre.grid(row=0, column=1, padx=10, pady=6, ipady=6)
    tk.Label(form, text="Grupo / Grado", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=1, column=0, sticky="w")
    combo_grupo=ttk.Combobox(form, values=GRADOS, width=28, font=("Segoe UI",11)); combo_grupo.grid(row=1, column=1, padx=10, pady=6); combo_grupo.current(0)
    tk.Label(form, text="Nombre del Tutor", bg=BLANCO, font=("Segoe UI",11,"bold"), fg=NAVY).grid(row=2, column=0, sticky="w")
    e_tutor=tk.Entry(form, font=("Segoe UI",11), width=30); e_tutor.grid(row=2, column=1, padx=10, pady=6, ipady=6)
    def guardar():
        nombre=e_nombre.get().strip(); grupo=combo_grupo.get(); tutor=e_tutor.get().strip()
        if not nombre or not tutor: messagebox.showwarning("Aviso","Llena nombre del alumno y del tutor"); return
        db_execute("INSERT INTO alumnos (nombre, grado, estado, tutor) VALUES (%s,%s,%s,%s)", (nombre, grupo, "✅ Asistencia", tutor))
        try: db_execute("INSERT IGNORE INTO asistencia (alumno, grado) VALUES (%s,%s)", (nombre, grupo))
        except: pass
        db_commit(); dialogo_acoplado("Guardado", f"{nombre} en {grupo}°\nTutor: {tutor}\nGuardado en MySQL")
        e_nombre.delete(0, tk.END); e_tutor.delete(0, tk.END); refrescar()
    tk.Button(form, text="Dar de alta", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=16, command=guardar).grid(row=3, column=0, columnspan=2, pady=12, sticky="ew")
    tabla_frame=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); tabla_frame.pack(fill="both", expand=True, padx=pad(28), pady=10)
    tabla=ttk.Treeview(tabla_frame, columns=("Alumno","Grado","Tutor"), show="headings", height=8)
    for c in ["Alumno","Grado","Tutor"]: tabla.heading(c, text=c)
    tabla.pack(fill="both", expand=True, padx=8, pady=8)
    def refrescar():
        for i in tabla.get_children(): tabla.delete(i)
        db_execute("SELECT nombre, grado, tutor FROM alumnos")
        for n,g,t in cur.fetchall(): tabla.insert("", "end", values=(n,g,t or ""))
    def borrar():
        sel=tabla.selection()
        if not sel: return
        vals=tabla.item(sel[0])["values"]
        if messagebox.askyesno("Borrar", f"¿Borrar a {vals[0]} de {vals[1]}°?"):
            db_execute("DELETE FROM alumnos WHERE nombre=%s AND grado=%s", (vals[0], vals[1]))
            db_execute("DELETE FROM asistencia WHERE alumno=%s AND grado=%s", (vals[0], vals[1]))
            db_commit(); refrescar()
    tk.Button(inner, text="Borrar alumno seleccionado", bg="#1E3A8A", fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, padx=14, command=borrar).pack(pady=8)
    refrescar()
def crear_vista_glosario(parent):
    for w in parent.winfo_children(): w.destroy(); parent.configure(bg=GRIS_BG)
    inner,_=scrollable(parent)
    header=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); header.pack(fill="x", padx=pad(28), pady=(18,12), ipady=10)
    tk.Label(header, text="Glosario Inglés - Español", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(20),"bold")).pack(side="left", padx=18)
    if not TIENE_FITZ or not TIENE_PIL or not os.path.exists(RUTA_GLOSARIO):
        tk.Label(inner, text="No se encontró glosario.pdf\nPon el archivo glosario.pdf junto a equipo4.py", bg=BLANCO, font=("Segoe UI",12), fg=NAVY, justify="center").pack(fill="both", expand=True, padx=pad(28), pady=10)
        return
    doc=fitz.open(RUTA_GLOSARIO); estado={"pagina":0, "img":None}
    controles=tk.Frame(inner, bg=GRIS_BG); controles.pack(fill="x", padx=pad(28), pady=8)
    lbl_pag=tk.Label(controles, text="", bg=GRIS_BG, font=("Segoe UI",11,"bold"), fg=NAVY); lbl_pag.pack(side="left", expand=True)
    marco_img=tk.Frame(inner, bg=BLANCO, highlightbackground=GRIS_LINE, highlightthickness=1); marco_img.pack(fill="both", expand=True, padx=pad(28), pady=5)
    lbl_img=tk.Label(marco_img, bg=BLANCO); lbl_img.pack(fill="both", expand=True)
    def mostrar():
        pagina=doc[estado["pagina"]]; pix=pagina.get_pixmap(dpi=150)
        img=Image.frombytes("RGB", [pix.width, pix.height], pix.samples); img.thumbnail((900,620))
        estado["img"]=ImageTk.PhotoImage(img); lbl_img.config(image=estado["img"]); lbl_pag.config(text=f"Página {estado['pagina']+1} de {len(doc)}")
    def anterior():
        if estado["pagina"]>0: estado["pagina"]-=1; mostrar()
    def siguiente():
        if estado["pagina"]<len(doc)-1: estado["pagina"]+=1; mostrar()
    tk.Button(controles, text="◀️  Anterior", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=anterior).pack(side="left", padx=4)
    tk.Button(controles, text="Siguiente  ▶️", bg=AZUL_SERIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=siguiente).pack(side="left", padx=4)
    tk.Button(controles, text="Abrir PDF", bg=AZUL_MEDIO, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), padx=14, pady=8, command=lambda: os.startfile(RUTA_GLOSARIO) if os.name=="nt" else None).pack(side="right", padx=4)
    mostrar()
def crear_tarjeta(parent_grid, grado, indice, comando, fila, col):
    color=COLORES_GRADOS[indice]
    sombra=tk.Frame(parent_grid, bg=GRIS_LINE); sombra.grid(row=fila, column=col, padx=10, pady=10, sticky="nsew")
    card=tk.Frame(sombra, bg=BLANCO, bd=0, highlightbackground=GRIS_LINE, highlightthickness=1); card.pack(padx=2, pady=2, fill="both", expand=True)
    tk.Frame(card, bg=color, height=4).pack(fill="x")
    tk.Label(card, text=f"{grado}° Primaria", bg=BLANCO, fg=NAVY, font=("Segoe UI",fs(16),"bold")).pack(pady=(16,2))
    tk.Label(card, text="Primaria  •  Nezahualcóyotl", bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI",10)).pack()
    alumnos=get_alumnos(grado); asist=sum(1 for _,_,e in alumnos if "Asistencia" in e)
    tk.Label(card, text=f"{len(alumnos)} alumnos  •  {asist} presentes", bg=BLANCO, fg=SLATE, font=("Segoe UI",11,"bold")).pack(pady=(12,2))
    fondo=tk.Frame(card, bg=GRIS_LINE, height=7); fondo.pack(fill="x", padx=18, pady=6)
    bar=tk.Frame(fondo, bg=color, height=7); bar.place(x=0, y=0, relheight=1); animar_barra(bar, asist/max(len(alumnos),1))
    btn=tk.Button(card, text="Ver lista  →", bg=NAVY, fg=BLANCO, bd=0, font=("Segoe UI",11,"bold"), pady=10, cursor="hand2", command=comando); btn.pack(fill="x", side="bottom")
    return sombra
def mostrar_director():
    login_frame.pack_forget(); docente_frame.pack_forget(); director_frame.pack(fill="both", expand=True)
    for w in director_frame.winfo_children(): w.destroy()
    def salir():
        director_frame.pack_forget()
        usuario_var.set(""); usuario_real.set(""); nombre_seleccionado.set("")
        entry_usuario.delete(0, tk.END); entry_usuario.insert(0, "Director")
        entry_pass.delete(0, tk.END); entry_pass.insert(0, "123"); entry_pass.config(show="•")
        login_frame.pack(fill="both", expand=True); refrescar_listas_login(); actualizar_kpis_login()
    crear_header(director_frame, f"DIRECTOR  •  {nombre_seleccionado.get()}", salir)
    principal=tk.Frame(director_frame, bg=GRIS_BG); principal.pack(fill="both", expand=True)
    principal.grid_columnconfigure(1, weight=1); principal.grid_columnconfigure(0, weight=0); principal.grid_rowconfigure(0, weight=1)
    area=tk.Frame(principal, bg=GRIS_BG); area.grid(row=0, column=1, sticky="nsew")
    area.grid_columnconfigure(0, weight=1); area.grid_rowconfigure(0, weight=1)
    f_dash=tk.Frame(area, bg=GRIS_BG); f_grados=tk.Frame(area, bg=GRIS_BG); f_mis=tk.Frame(area, bg=GRIS_BG); f_buscar=tk.Frame(area, bg=GRIS_BG); f_docentes=tk.Frame(area, bg=GRIS_BG); f_glosario=tk.Frame(area, bg=GRIS_BG); f_pen=tk.Frame(area, bg=GRIS_BG); f_alta=tk.Frame(area, bg=GRIS_BG)
    vistas={"Dashboard":f_dash,"Grados":f_grados,"Mis Incidencias":f_mis,"Buscar Alumnos":f_buscar,"Docentes":f_docentes,"Glosario":f_glosario,"Pendientes":f_pen,"Alta Alumno":f_alta}
    def cambiar(n):
        for v in vistas.values(): v.grid_forget()
        if n=="Dashboard": crear_dashboard(f_dash, "Panel General  •  Dirección")
        elif n=="Pendientes": crear_vista_pendientes(f_pen)
        elif n=="Mis Incidencias": crear_vista_mis_reportes_docente(f_mis, nombre_seleccionado.get(), True)
        elif n=="Buscar Alumnos": crear_vista_buscar_alumnos(f_buscar, None)
        elif n=="Docentes": crear_vista_gestion_docentes(f_docentes)
        elif n=="Glosario": crear_vista_glosario(f_glosario)
        elif n=="Alta Alumno": crear_vista_alta_alumno(f_alta)
        elif n=="Grados": crear_grados_dir()
        vistas[n].grid(row=0, column=0, sticky="nsew")
    def crear_grados_dir():
        for w in f_grados.winfo_children(): w.destroy()
        inner,_=scrollable(f_grados)
        tk.Label(inner, text="Grados de Primaria", bg=GRIS_BG, font=("Segoe UI",fs(20),"bold"), fg=NAVY).pack(anchor="w", padx=pad(28), pady=(18,4))
        tk.Label(inner, text="Selecciona un grado (Solo lectura)", bg=GRIS_BG, font=("Segoe UI",11), fg=GRIS_TEXTO).pack(anchor="w", padx=pad(28), pady=(0,10))
        grid_frame=tk.Frame(inner, bg=GRIS_BG); grid_frame.pack(fill="both", expand=True, padx=pad(20), pady=10)
        cols_g=3 if sw>=1200 else 2
        for c in range(cols_g): grid_frame.grid_columnconfigure(c, weight=1, uniform="grados")
        def ver_grado_dir(g):
            f_nuevo=tk.Frame(area, bg=GRIS_BG); f_nuevo.cambiar_a_grados=lambda: cambiar("Grados"); crear_tabla_asistencia_con_colores(f_nuevo, grado_actual=g, solo_lectura=True); vistas[g]=f_nuevo; cambiar(g)
        for i,g in enumerate(GRADOS): crear_tarjeta(grid_frame, g, i, lambda gg=g: ver_grado_dir(gg), i//cols_g, i%cols_g)
    crear_sidebar(principal, [("Panel General", lambda: cambiar("Dashboard")), ("Pendientes", lambda: cambiar("Pendientes")), ("Grados", lambda: cambiar("Grados")), ("Incidencias", lambda: cambiar("Mis Incidencias")), ("Alta Alumno", lambda: cambiar("Alta Alumno")), ("Buscar", lambda: cambiar("Buscar Alumnos")), ("Docentes", lambda: cambiar("Docentes")), ("Glosario", lambda: cambiar("Glosario"))], salir)
    cambiar("Dashboard")
def mostrar_docente():
    login_frame.pack_forget(); director_frame.pack_forget(); docente_frame.pack(fill="both", expand=True)
    for w in docente_frame.winfo_children(): w.destroy()
    grado_asignado=docente_grado_map.get(nombre_seleccionado.get(), "Sin grado")
    def salir_doc():
        docente_frame.pack_forget()
        usuario_var.set(""); usuario_real.set(""); nombre_seleccionado.set("")
        entry_usuario.delete(0, tk.END); entry_usuario.insert(0, "Director")
        entry_pass.delete(0, tk.END); entry_pass.insert(0, "123"); entry_pass.config(show="•")
        login_frame.pack(fill="both", expand=True); actualizar_kpis_login()
    crear_header(docente_frame, f"DOCENTE  •  {grado_asignado}°  •  {nombre_seleccionado.get()}", salir_doc)
    principal=tk.Frame(docente_frame, bg=GRIS_BG); principal.pack(fill="both", expand=True)
    principal.grid_columnconfigure(1, weight=1); principal.grid_columnconfigure(0, weight=0); principal.grid_rowconfigure(0, weight=1)
    area=tk.Frame(principal, bg=GRIS_BG); area.grid(row=0, column=1, sticky="nsew")
    area.grid_columnconfigure(0, weight=1); area.grid_rowconfigure(0, weight=1)
    f_cond=tk.Frame(area, bg=GRIS_BG); f_mis=tk.Frame(area, bg=GRIS_BG); f_dash=tk.Frame(area, bg=GRIS_BG); f_buscar_doc=tk.Frame(area, bg=GRIS_BG); f_glosario_doc=tk.Frame(area, bg=GRIS_BG); f_grados_doc=tk.Frame(area, bg=GRIS_BG)
    f_cal=tk.Frame(area, bg=GRIS_BG); f_exc=tk.Frame(area, bg=GRIS_BG); f_just=tk.Frame(area, bg=GRIS_BG)
    f_mi_detalle=tk.Frame(area, bg=GRIS_BG); f_mi_detalle.cambiar_a_grados=lambda: cambiar_doc("Grados")
    if grado_asignado in GRADOS: crear_tabla_asistencia_con_colores(f_mi_detalle, grado_actual=grado_asignado, solo_lectura=False)
    vistas_doc={"Conducta": f_cond, "Mis Incidencias": f_mis, "Grados": f_grados_doc, "Dashboard": f_dash, "Buscar Alumnos": f_buscar_doc, "Glosario": f_glosario_doc, "Calificar": f_cal, "Incidencias Excel": f_exc, "Justificar": f_just, grado_asignado: f_mi_detalle}
    def cambiar_doc(n):
        for v in vistas_doc.values():
            try: v.grid_forget()
            except: pass
        if n=="Dashboard": crear_dashboard(f_dash, f"Panel  •  {grado_asignado}° Primaria")
        if n=="Conducta": crear_vista_conducta_docente(f_cond, nombre_seleccionado.get())
        if n=="Mis Incidencias": crear_vista_mis_reportes_docente(f_mis, nombre_seleccionado.get(), False)
        if n=="Buscar Alumnos": crear_vista_buscar_alumnos(f_buscar_doc, grado_filtro=grado_asignado)
        if n=="Glosario": crear_vista_glosario(f_glosario_doc)
        if n=="Calificar": crear_vista_calificar_alumnos(f_cal, nombre_seleccionado.get())
        if n=="Incidencias Excel": crear_vista_incidencias(f_exc, nombre_seleccionado.get())
        if n=="Justificar": crear_vista_justificar(f_just, nombre_seleccionado.get())
        if n=="Grados":
            for w in f_grados_doc.winfo_children(): w.destroy()
            inner,_=scrollable(f_grados_doc)
            tk.Label(inner, text=f"Mi Grupo: {grado_asignado}° Primaria", bg=GRIS_BG, font=("Segoe UI",fs(20),"bold"), fg=NAVY).pack(anchor="w", padx=pad(28), pady=(18,10))
            grid2=tk.Frame(inner, bg=GRIS_BG); grid2.pack(fill="both", expand=True, padx=15, pady=8); grid2.grid_columnconfigure(0, weight=1)
            if grado_asignado in GRADOS: crear_tarjeta(grid2, grado_asignado, GRADOS.index(grado_asignado), lambda: cambiar_doc(grado_asignado), 0, 0)
        vistas_doc[n].grid(row=0, column=0, sticky="nsew")
    crear_sidebar(principal, [("Panel General", lambda: cambiar_doc("Dashboard")), (f"Mi Grupo: {grado_asignado}°", lambda: cambiar_doc("Grados")), ("Calificar Alumnos", lambda: cambiar_doc("Calificar")), ("Justificar Faltas", lambda: cambiar_doc("Justificar")), ("Incidencias Excel", lambda: cambiar_doc("Incidencias Excel")), ("Conducta", lambda: cambiar_doc("Conducta")), ("Mis Incidencias", lambda: cambiar_doc("Mis Incidencias")), (f"Buscar {grado_asignado}°", lambda: cambiar_doc("Buscar Alumnos")), ("Glosario", lambda: cambiar_doc("Glosario"))], salir_doc)
    cambiar_doc("Dashboard")
def login():
    usuario = entry_usuario.get().strip()
    clave = entry_pass.get().strip()
    if not usuario:
        messagebox.showwarning("Aviso","Escribe tu usuario"); return
    if clave != "123":
        messagebox.showwarning("Aviso","Contraseña incorrecta"); return
    # Si escribes "Director" entra como el primer director de la base
    if usuario.lower() == "director":
        db_execute("SELECT nombre FROM directores LIMIT 1")
        r0 = cur.fetchone()
        if r0:
            nombre_seleccionado.set(r0[0]); usuario_real.set("director"); usuario_var.set(r0[0]); mostrar_director(); return
    db_execute("SELECT nombre FROM directores WHERE nombre=%s", (usuario,))
    r = cur.fetchone()
    if r:
        nombre_seleccionado.set(r[0]); usuario_real.set("director"); usuario_var.set(r[0]); mostrar_director(); return
    db_execute("SELECT nombre, grado FROM docentes WHERE nombre=%s", (usuario,))
    r2 = cur.fetchone()
    if r2:
        nombre_seleccionado.set(r2[0]); usuario_real.set("docente"); usuario_var.set(r2[0])
        global docente_grado_map
        docente_grado_map = get_docentes_dict(); mostrar_docente(); return
    messagebox.showwarning("Aviso", f"Usuario '{usuario}' no encontrado.\n\nPídele al director que te dé de alta.")
if __name__=="__main__":
    root.mainloop()#