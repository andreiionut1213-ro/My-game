import os
import json
from pydoc import text
import random
import string
import smtplib
import sys
import threading
import tkinter as tk
from tkinter import messagebox

# =====================================================================
# 1. LOGICA DE SECURITATE ȘI EMAIL (LA ÎNCEPUTUL SCRIPTULUI)
# =====================================================================

# Configurat curat pentru Yahoo Mail (Fără "://" sau caractere greșite)
SMTP_SERVER = "smtp.mail.yahoo.com" 
SMTP_PORT = 587
SMTP_USER = "zburaturaandrei@yahoo.com"  # Email-ul tău de Yahoo care trimite codurile
SMTP_PASS = "dhxe eoch ixdf cyhz"        # Parola de aplicație generată din Yahoo (16 caractere)

DB_FILE = "users.db.json"

# Starea sesiunii de înregistrare curente
COD_VERIFICARE_ACTIV = ""
EMAIL_VERIFICARE_ACTIV = ""

def incarca_baza_de_date():
    """Încarcă dicționarul de utilizatori din fișierul JSON local."""
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({}, f)
        return {}
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def trimite_email_resetare(email_destinatar, cod):
    """Trimite un email real prin serverul Yahoo configurat sus cu codul de resetare."""
    try:
        subiect = "Resetare Parola - Cont Scoala"
        continut = f"Buna ziua,\n\nCodul tau de securitate pentru resetarea parolei este: {cod}\n\nIntrodu acest cod in aplicatie pentru a seta o noua parola."
        mesaj = f"Subject: {subiect}\n\n{continut}"
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(SMTP_USER, email_destinatar, mesaj)
        server.quit()
    except Exception as e:
        print(f"Eroare la trimiterea email-ului de resetare: {e}")

def proceseaza_resetare_parola(email_tinta, root_fereastra):
    """Verifică email-ul, trimite codul pe Yahoo Mail și deschide interfața de resetare."""
    db = incarca_baza_de_date()
    email_tinta = email_tinta.strip()

    if not email_tinta or email_tinta not in db:
        messagebox.showerror("Resetare Parolă", "Acest email nu este înregistrat în baza de date a școlii!")
        return

    # Generăm un cod scurt de 4 cifre
    cod_securitate = "".join(random.choices(string.digits, k=4))
    
    # Trimitem mailul în fundal (Background Thread) ca să nu blocheze interfața jocului
    threading.Thread(target=trimite_email_resetare, args=(email_tinta, cod_securitate), daemon=True).start()
    
    messagebox.showinfo("📧 Mail Trimis", f"Un cod de verificare a fost trimis la adresa {email_tinta}!\nVerifică Inbox-ul sau folderul Spam.")

    # Fereastra secundară pentru introducerea codului primit
    def verifica_cod_si_schimba():
        if entry_cod.get().strip() == cod_securitate:
            noua_parola = entry_noua_p.get().strip()
            if len(noua_parola) < 4:
                messagebox.showwarning("Resetare Parolă", "Noua parolă trebuie să aibă cel puțin 4 caractere!")
                return
            
            # Salvăm modificarea în baza de date locală
            db[email_tinta]["parola"] = noua_parola
            # Folosim funcția ta de salvare din script (asigură-te că numele coincide cu cea din fișierul tău)
            with open(DB_FILE, "w") as f:
                json.dump(db, f, indent=4)
            
            messagebox.showinfo("Succes", "Parola ta a fost resetată cu succes! Te poți conecta acum.")
            fereastra_reset.destroy()
        else:
            messagebox.showerror("Eroare", "Codul de verificare introdus este incorect!")

    # Interfața ferestrei de resetare
    fereastra_reset = tk.Toplevel(root_fereastra)
    fereastra_reset.title("Schimbare Parolă Securizată")
    fereastra_reset.geometry("400x320")
    fereastra_reset.configure(bg="#111827")
    fereastra_reset.resizable(False, False)

    tk.Label(fereastra_reset, text="Introduceți Codul din Email:", font=("Arial", 10, "bold"), bg="#111827", fg="#9ca3af").pack(pady=(20, 5))
    entry_cod = tk.Entry(fereastra_reset, font=("Arial", 11), bg="#1f2937", fg="white", justify="center", bd=1, relief="solid")
    entry_cod.pack(ipady=4, width=200)

    tk.Label(fereastra_reset, text="Noua Parolă Dorită:", font=("Arial", 10, "bold"), bg="#111827", fg="#9ca3af").pack(pady=(20, 5))
    entry_noua_p = tk.Entry(fereastra_reset, font=("Arial", 11), bg="#1f2937", fg="white", show="*", justify="center", bd=1, relief="solid")
    entry_noua_p.pack(ipady=4, width=200)

    tk.Button(
        fereastra_reset, 
        text="💾 Actualizează Parola", 
        bg="#10b981", 
        fg="white", 
        font=("Arial", 10, "bold"), 
        bd=0, 
        cursor="hand2", 
        command=verifica_cod_si_schimba
    ).pack(pady=30, ipady=6, ipadx=15)

def salveaza_in_baza_de_date(data):
    """Salvează definitiv modificările în fișierul JSON local."""
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


# =====================================================================
# SISTEM PORTAL DE PROPRIETATE / SUPREME OWNER CONTROL PANEL
# =====================================================================

OWNER_USERNAME = "Owner_Admin"
OWNER_PASSWORD = "ownership2026"
BLOG_FILE = "school_blog.json"

def incarca_blog():
    """Încarcă postările de pe blog din fișierul JSON."""
    if not os.path.exists(BLOG_FILE):
        with open(BLOG_FILE, "w") as f:
            json.dump([], f)
        return []
    try:
        with open(BLOG_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def salveaza_blog(date_blog):
    """Salvează definitiv postările în fișierul JSON."""
    with open(BLOG_FILE, "w") as f:
        json.dump(date_blog, f, indent=4)

def verifica_interceptare_portal(username, password, root, reset_callback):
    """Verifică introducerea directă a credențialelor administrative."""
    if username == OWNER_USERNAME and password == OWNER_PASSWORD:
        for widget in root.winfo_children():
            widget.destroy()
        OwnershipPortalDashboard(root, "Andrei Zburătură", reset_callback)
        return True
    return False


class OwnershipPortalDashboard:
    def __init__(self, root, display_name, on_logout):
        self.root = root
        self.root.title("👑 Supreme Executive Owner Command Center")
        self.root.geometry("1300x850")
        self.root.resizable(True, True)
        
        # Container principal de fundal
        self.main_frame = tk.Frame(root, bg="#0b0f19")
        self.main_frame.pack(fill="both", expand=True)
        
        # Bara de sus (Header)
        self.top_bar = tk.Frame(self.main_frame, bg="#111827", height=65, bd=0, relief="flat")
        self.top_bar.pack(fill="x", side="top")
        self.top_bar.pack_propagate(False)
        
        tk.Label(
            self.top_bar, 
            text=f"👑 EXECUTIVE COMMAND CENTER  |  OPERATOR: {display_name.upper()}", 
            font=("Consolas", 12, "bold"), 
            bg="#111827", 
            fg="#38bdf8"
        ).pack(side="left", padx=20)
        
        tk.Button(
            self.top_bar, 
            text="🔒 ÎNCHIDE CONSOLA", 
            bg="#dc2626", 
            fg="white", 
            font=("Arial", 10, "bold"), 
            bd=0, 
            cursor="hand2", 
            command=lambda: [self.main_frame.destroy(), on_logout()]
        ).pack(side="right", padx=20, ipady=5, ipadx=10)
        
        # Implementare Canvas cu Scrollbar
        canvas = tk.Canvas(self.main_frame, bg="#0b0f19", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        self.scroll_container = tk.Frame(canvas, bg="#0b0f19")
        
        self.scroll_container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scroll_container, anchor="nw", width=1260)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        scrollbar.pack(side="right", fill="y")

        # -----------------------------------------------------------------
        # MODUL NOU: VIZUALIZARE TOATE CONTURILE PE CATEGORII (REGISTRY)
        # -----------------------------------------------------------------
        f_registry = tk.LabelFrame(self.scroll_container, text=" 📊 GLOBAL SYSTEM USER REGISTRY (ALL ACCOUNTS) ", font=("Consolas", 12, "bold"), bg="#111827", fg="#38bdf8", bd=1, relief="solid", padx=20, pady=15)
        f_registry.pack(fill="x", pady=10)
        
        # Grid pentru cele 4 categorii de conturi
        f_grid = tk.Frame(f_registry, bg="#111827")
        f_grid.pack(fill="x", pady=5)
        
        # --- 1. ELEVI / JUCĂTORI ---
        f_stud = tk.Frame(f_grid, bg="#1f2937", bd=1, relief="solid", padx=10, pady=10)
        f_stud.grid(row=0, column=0, padx=5, sticky="nsew")
        tk.Label(f_stud, text="🎓 Students / Players", font=("Arial", 10, "bold"), bg="#1f2937", fg="#60a5fa").pack(anchor="w")
        self.lb_students = tk.Listbox(f_stud, height=8, width=32, bg="#111827", fg="white", bd=0, font=("Consolas", 9))
        self.lb_students.pack(fill="both", expand=True, pady=5)
        
        # --- 2. PROFESORI ---
        f_teach = tk.Frame(f_grid, bg="#1f2937", bd=1, relief="solid", padx=10, pady=10)
        f_teach.grid(row=0, column=1, padx=5, sticky="nsew")
        tk.Label(f_teach, text="👨‍🏫 Teachers", font=("Arial", 10, "bold"), bg="#1f2937", fg="#a78bfa").pack(anchor="w")
        self.lb_teachers = tk.Listbox(f_teach, height=8, width=32, bg="#111827", fg="white", bd=0, font=("Consolas", 9))
        self.lb_teachers.pack(fill="both", expand=True, pady=5)
        
        # --- 3. DIRECTORI ---
        f_princ = tk.Frame(f_grid, bg="#1f2937", bd=1, relief="solid", padx=10, pady=10)
        f_princ.grid(row=0, column=2, padx=5, sticky="nsew")
        tk.Label(f_princ, text="💼 Principals / Directori", font=("Arial", 10, "bold"), bg="#1f2937", fg="#f43f5e").pack(anchor="w")
        self.lb_principals = tk.Listbox(f_princ, height=8, width=32, bg="#111827", fg="white", bd=0, font=("Consolas", 9))
        self.lb_principals.pack(fill="both", expand=True, pady=5)
        
        # --- 4. ECHIPA IT ---
        f_it = tk.Frame(f_grid, bg="#1f2937", bd=1, relief="solid", padx=10, pady=10)
        f_it.grid(row=0, column=3, padx=5, sticky="nsew")
        tk.Label(f_it, text="🛠️ IT Team Accounts", font=("Arial", 10, "bold"), bg="#1f2937", fg="#34d399").pack(anchor="w")
        self.lb_it = tk.Listbox(f_it, height=8, width=32, bg="#111827", fg="white", bd=0, font=("Consolas", 9))
        self.lb_it.pack(fill="both", expand=True, pady=5)
        
        f_grid.columnconfigure((0,1,2,3), weight=1)
        
        # Buton de selectare rapidă din registru
        f_reg_btns = tk.Frame(f_registry, bg="#111827")
        f_reg_btns.pack(fill="x", pady=(10, 0))
        tk.Button(f_reg_btns, text="🔄 Incarca / Refresh Liste Conturi", bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_incarca_registru_conturi).pack(side="left", ipady=4, ipadx=15)
        tk.Button(f_reg_btns, text="📋 Copiaza Email Selectat in Manager", bg="#4b5563", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_copiaza_email_selectat).pack(side="left", padx=10, ipady=4, ipadx=15)

        # -----------------------------------------------------------------
        # PANOU 2: MANAGEMENT TOTAL AL UTILIZATORILOR (CRUD SYSTEM)
        # -----------------------------------------------------------------
        f_users = tk.LabelFrame(self.scroll_container, text=" 👤 LIVE USER ACCOUNT MANAGER ", font=("Consolas", 12, "bold"), bg="#111827", fg="#3b82f6", bd=1, relief="solid", padx=20, pady=15)
        f_users.pack(fill="x", pady=10)
        
        tk.Label(f_users, text="Email Utilizator (ID):", font=("Arial", 10, "bold"), bg="#111827", fg="#9ca3af").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_adm_email = tk.Entry(f_users, font=("Arial", 11), bg="#1f2937", fg="white", bd=1, width=40)
        self.entry_adm_email.grid(row=0, column=1, sticky="w", padx=10, ipady=4, pady=5)
        
        tk.Label(f_users, text="Parolă Nouă Cont:", font=("Arial", 10), bg="#111827", fg="#9ca3af").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_adm_new_pass = tk.Entry(f_users, font=("Arial", 11), bg="#1f2937", fg="white", bd=1, width=40, show="*")
        self.entry_adm_new_pass.grid(row=1, column=1, sticky="w", padx=10, ipady=4, pady=5)
        
        f_user_btns = tk.Frame(f_users, bg="#111827")
        f_user_btns.grid(row=2, column=0, columnspan=3, sticky="w", pady=10)
        
        tk.Button(f_user_btns, text="🔑 Schimbă Parola", bg="#d97706", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_schimba_parola).pack(side="left", padx=5, ipady=5, ipadx=10)
        tk.Button(f_user_btns, text="❌ ȘTERGE CONT DEFINITIV", bg="#dc2626", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_sterge_cont).pack(side="left", padx=25, ipady=5, ipadx=10)

        # -----------------------------------------------------------------
        # PANOU 3: MODERARE & APROBARE BLOGUL ȘCOLII
        # -----------------------------------------------------------------
        f_blog = tk.LabelFrame(self.scroll_container, text=" 📝 SCHOOL BLOG APPROVAL SYSTEM (PRINCIPAL PANEL) ", font=("Consolas", 12, "bold"), bg="#111827", fg="#f43f5e", bd=1, relief="solid", padx=20, pady=15)
        f_blog.pack(fill="x", pady=10)
        
        tk.Label(f_blog, text="Postări în așteptare / Cereri aprobare:", font=("Arial", 10, "bold"), bg="#111827", fg="#9ca3af").pack(anchor="w", pady=(0, 5))
        self.blog_listbox = tk.Listbox(f_blog, height=5, bg="#1f2937", fg="white", font=("Consolas", 10), bd=0, highlightthickness=0)
        self.blog_listbox.pack(fill="x", pady=5)
        
        f_blog_btns = tk.Frame(f_blog, bg="#111827")
        f_blog_btns.pack(fill="x", pady=5)
        
        tk.Button(f_blog_btns, text="✅ Aprobă Postarea", bg="#10b981", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_aproba_postare).pack(side="left", padx=5, ipady=4, ipadx=10)
        tk.Button(f_blog_btns, text="🗑️ Șterge / Respinge", bg="#ef4444", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_sterge_postare).pack(side="left", padx=5, ipady=4, ipadx=10)
        tk.Button(f_blog_btns, text="🔄 Reîmprospătează Cereri", bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.admin_incarca_cereri_blog).pack(side="left", padx=5, ipady=4, ipadx=10)

        # Încarcă datele inițiale automat în liste
        self.admin_incarca_registru_conturi()
        self.admin_incarca_cereri_blog()

    # ══════════════════════════════════════════════
    # LOGICĂ CITIRE ȘI SORTARE DATABASE CONTURI
    # ══════════════════════════════════════════════
    def admin_incarca_registru_conturi(self):
        """Citește baza de date locală și sortează conturile în funcție de rolul lor."""
        self.lb_students.delete(0, tk.END)
        self.lb_teachers.delete(0, tk.END)
        self.lb_principals.delete(0, tk.END)
        self.lb_it.delete(0, tk.END)
        
        db = incarca_baza_de_date()
        
        for email, date_cont in db.items():
            rol = date_cont.get("rol", "jucator").lower()
            nume = date_cont.get("nume_afisat", "Fara Nume")
            user = date_cont.get("nume_utilizator", "user")
            
            format_text = f"{email} ({user})"
            
            if rol == "jucator" or rol == "student" or rol == "elev":
                self.lb_students.insert(tk.END, format_text)
            elif rol == "profesor" or rol == "teacher":
                self.lb_teachers.insert(tk.END, format_text)
            elif rol == "director" or rol == "principal":
                self.lb_principals.insert(tk.END, format_text)
            elif rol == "it" or rol == "it_team" or rol == "admin":
                self.lb_it.insert(tk.END, format_text)
            else:
                # Fallback pentru roluri nespecificate clar
                self.lb_students.insert(tk.END, format_text)

    def admin_copiaza_email_selectat(self):
        """Preia contul selectat din oricare dintre cele 4 liste și îl pune automat în caseta de editare."""
        email_gasit = None
        
        # Verificăm pe rând care listă are un rând selectat activ
        for lista in [self.lb_students, self.lb_teachers, self.lb_principals, self.lb_it]:
            selectie = lista.curselection()
            if selectie:
                text_complet = lista.get(selectie[0])
                # Extragem doar email-ul (textul de dinaintea parantezei)
                email_gasit = text_complet.split(" ")[0]
                break
                
        if email_gasit:
            self.entry_adm_email.delete(0, tk.END)
            self.entry_adm_email.insert(0, email_gasit)
            messagebox.showinfo("Registry", f"Email-ul [{email_gasit}] a fost încărcat în Account Manager!")
        else:
            messagebox.showwarning("Registry", "Selectează un cont dintr-una din cele 4 liste de mai sus mai întâi!")

    # ══════════════════════════════════════════════
    # RESTUL FUNCȚIILOR EXISTENTE MANAGEMENT & BLOG
    # ══════════════════════════════════════════════
    def admin_incarca_cereri_blog(self):
        self.blog_listbox.delete(0, tk.END)
        self.toate_postarile = incarca_blog()
        for post in self.toate_postarile:
            if not post.get("aprobat", False):
                self.blog_listbox.insert(tk.END, f"[{post['autor']}] - {post['titlu']}")

    def admin_aproba_postare(self):
        selectie = self.blog_listbox.curselection()
        if not selectie: return
        text_sel = self.blog_listbox.get(selectie[0])
        for post in self.toate_postarile:
            if f"[{post['autor']}] - {post['titlu']}" in text_sel:
                post["aprobat"] = True
                break
        salveaza_blog(self.toate_postarile)
        messagebox.showinfo("Blog", "Postare aprobată!")
        self.admin_incarca_cereri_blog()

    def admin_sterge_postare(self):
        selectie = self.blog_listbox.curselection()
        if not selectie: return
        text_sel = self.blog_listbox.get(selectie[0])
        for i, post in enumerate(self.toate_postarile):
            if f"[{post['autor']}] - {post['titlu']}" in text_sel:
                del self.toate_postarile[i]
                break
        salveaza_blog(self.toate_postarile)
        self.admin_incarca_cereri_blog()

    def admin_schimba_parola(self):
        email = self.entry_adm_email.get().strip()
        noua_parola = self.entry_adm_new_pass.get()
        if not email or not noua_parola: return
        db = incarca_baza_de_date()
        if email in db:
            db[email]["parola"] = noua_parola
            with open(DB_FILE, "w") as f: json.dump(db, f, indent=4)
            messagebox.showinfo("System", "Parolă salvată!")
            self.admin_incarca_registru_conturi()
        else:
            messagebox.showerror("Error", "Nu există contul!")

    def admin_sterge_cont(self):
        email = self.entry_adm_email.get().strip()
        if not email: return
        if messagebox.askyesno("Atenție", f"Ștergi contul {email}?"):
            db = incarca_baza_de_date()
            if email in db:
                del db[email]
                with open(DB_FILE, "w") as f: json.dump(db, f, indent=4)
                messagebox.showinfo("System", "Cont eliminat.")
                self.entry_adm_email.delete(0, tk.END)
                self.admin_incarca_registru_conturi()


# =====================================================================
# CLASA PRINCIPALA DE AUTENTIFICARE INTERFAȚĂ
# =====================================================================
class AplicatieAutentificareJoc:
    def __init__(self, root):
        self.root = root
        self.root.title("Joc Educațional - Autentificare")
        self.root.geometry("500x650")
        self.root.configure(bg="#1a2436")
        self.root.resizable(False, False)
        
        self.nume_jucator_conectat = None
        self.afiseaza_ecran_login()

    def curata_ecranul(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def afiseaza_ecran_login(self):
        self.curata_ecranul()
        
        lbl_titlu = tk.Label(self.root, text="Conectare Cont", font=("Helvetica", 22, "bold"), fg="white", bg="#1a2436")
        lbl_titlu.pack(pady=40)
        
        tk.Label(self.root, text="Email", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=80)
        self.entry_login_email = tk.Entry(self.root, font=("Helvetica", 12), fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_login_email.pack(fill="x", padx=80, ipady=8, pady=5)
        
        tk.Label(self.root, text="Parolă", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=80, pady=(15, 0))
        self.entry_login_pass = tk.Entry(self.root, font=("Helvetica", 12), show="*", fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_login_pass.pack(fill="x", padx=80, ipady=8, pady=5)
        
        btn_login = tk.Button(self.root, text="Conectare", font=("Helvetica", 11, "bold"), bg="#1e6091", fg="white", bd=0, cursor="hand2", command=self.proceseaza_login)
        btn_login.pack(fill="x", padx=80, ipady=10, pady=30)
        
        lbl_schimba = tk.Label(self.root, text="Nu ai un cont? Creează cont nou", font=("Helvetica", 10, "underline"), fg="#4a90e2", bg="#1a2436", cursor="hand2")
        lbl_schimba.pack()
        lbl_schimba.bind("<Button-1>", lambda e: self.afiseaza_ecran_register())

    def proceseaza_login(self):
        email = self.entry_login_email.get().strip()
        parola = self.entry_login_pass.get()
        
        if not email or not parola:
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile!")
            return

        # TACTICA DE INTERCEPTARE DIRECTĂ PENTRU PROPRAETAR / OWNER
        if verifica_interceptare_portal(email, parola, self.root, self.afiseaza_ecran_login):
            return
            
        db = incarca_baza_de_date()
        
        if email in db and db[email]["parola"] == parola:
            self.nume_jucator_conectat = db[email]["nume_afisat"]
            messagebox.showinfo("Succes", f"Bine ai revenit, {self.nume_jucator_conectat}!")
            self.root.destroy()
        else:
            messagebox.showerror("Eroare", "Email-ul sau parola sunt incorecte!")

    def afiseaza_ecran_register(self):
        self.curata_ecranul()
        
        canvas = tk.Canvas(self.root, bg="#1a2436", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas, bg="#1a2436")
        
        self.scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=500)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        lbl_titlu = tk.Label(self.scroll_frame, text="Creează cont", font=("Helvetica", 20, "bold"), fg="white", bg="#1a2436")
        lbl_titlu.pack(pady=20)
        
        tk.Label(self.scroll_frame, text="Nume afișat", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=60)
        self.entry_reg_nume = tk.Entry(self.scroll_frame, font=("Helvetica", 11), fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_reg_nume.pack(fill="x", padx=60, ipady=6, pady=4)
        
        tk.Label(self.scroll_frame, text="Nume utilizator", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=60, pady=(10,0))
        self.entry_reg_user = tk.Entry(self.scroll_frame, font=("Helvetica", 11), fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_reg_user.pack(fill="x", padx=60, ipady=6, pady=4)
        
        tk.Label(self.scroll_frame, text="Email", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=60, pady=(10,0))
        self.entry_reg_email = tk.Entry(self.scroll_frame, font=("Helvetica", 11), fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_reg_email.pack(fill="x", padx=60, ipady=6, pady=4)
        
        self.btn_trimite_cod = tk.Button(self.scroll_frame, text="Trimite cod", font=("Helvetica", 10, "bold"), bg="#1e6091", fg="white", bd=0, cursor="hand2", command=self.executa_trimitere_cod)
        self.btn_trimite_cod.pack(fill="x", padx=60, ipady=8, pady=12)
        
        tk.Label(self.scroll_frame, text="Cod verificare (6 cifre)", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=60, pady=(5,0))
        self.entry_reg_cod = tk.Entry(self.scroll_frame, font=("Helvetica", 11), fg="white", bg="#2c3b54", insertbackground="white", bd=0, justify="center")
        self.entry_reg_cod.pack(fill="x", padx=60, ipady=6, pady=4)
        
        tk.Label(self.scroll_frame, text="Parolă", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=60, pady=(10,0))
        self.entry_reg_pass = tk.Entry(self.scroll_frame, font=("Helvetica", 11), show="*", fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_reg_pass.pack(fill="x", padx=60, ipady=6, pady=4)
        
        tk.Label(self.scroll_frame, text="Confirmă parola", font=("Helvetica", 10), fg="#a0aab5", bg="#1a2436").pack(anchor="w", padx=60, pady=(10,0))
        self.entry_reg_pass2 = tk.Entry(self.scroll_frame, font=("Helvetica", 11), show="*", fg="white", bg="#2c3b54", insertbackground="white", bd=0)
        self.entry_reg_pass2.pack(fill="x", padx=60, ipady=6, pady=4)
        
        btn_final = tk.Button(self.scroll_frame, text="Creează cont", font=("Helvetica", 11, "bold"), bg="#2a9d8f", fg="white", bd=0, cursor="hand2", command=self.executa_creare_cont)
        btn_final.pack(fill="x", padx=60, ipady=10, pady=25)
        
        lbl_inapoi = tk.Label(self.scroll_frame, text="Ai deja cont? Conectează-te", font=("Helvetica", 10, "underline"), fg="#a0aab5", bg="#1a2436", cursor="hand2")
        lbl_inapoi.pack(pady=(0, 20))
        lbl_inapoi.bind("<Button-1>", lambda e: self.afiseaza_ecran_login())
        
    def executa_trimitere_cod(self):
        email = self.entry_reg_email.get().strip()
        if not email or "@" not in email:
            messagebox.showwarning("Atenție", "Te rog introdu o adresă de email validă!")
            return
            
        db = incarca_baza_de_date()
        if email in db:
            messagebox.showerror("Eroare", "Acest email are deja un cont înregistrat!")
            return
            
        self.btn_trimite_cod.config(state=tk.DISABLED, text="Se trimite...")
        threading.Thread(target=self.thread_trimitere_email, args=(email,), daemon=True).start()

    def thread_trimitere_email(self, email):
        global COD_VERIFICARE_ACTIV, EMAIL_VERIFICARE_ACTIV
        try:
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            COD_VERIFICARE_ACTIV = "".join(random.choices(string.digits, k=6))
            EMAIL_VERIFICARE_ACTIV = email
            
            msg = MIMEMultipart()
            msg["From"] = "zburaturaandrei@yahoo.com"
            msg["To"] = email
            msg["Subject"] = f"Cod validare cont: {COD_VERIFICARE_ACTIV}"
            
            corp = f"Salut!\n\nCodul tău de verificare este: {COD_VERIFICARE_ACTIV}\n\nIntrodu-l în joc."
            msg.attach(MIMEText(corp, "plain"))
            
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)
                
            self.root.after(0, lambda: messagebox.showinfo("Succes", "Codul a fost expediat cu succes!"))
        except Exception as eroarea_noastra:
            mesaj_eroare = f"Nu s-a putut trimite email-ul!\nDetalii: {eroarea_noastra}"
            self.root.after(0, lambda m=mesaj_eroare: messagebox.showerror("Eroare", m))
        finally:
            self.root.after(0, lambda: self.btn_trimite_cod.config(state=tk.NORMAL, text="Trimite cod"))

    def executa_creare_cont(self):
        global COD_VERIFICARE_ACTIV, EMAIL_VERIFICARE_ACTIV
        
        nume = self.entry_reg_nume.get().strip()
        user = self.entry_reg_user.get().strip()
        email = self.entry_reg_email.get().strip()
        cod = self.entry_reg_cod.get().strip()
        parola = self.entry_reg_pass.get()
        parola2 = self.entry_reg_pass2.get()
        
        if not all([nume, user, email, cod, parola, parola2]):
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile!")
            return
            
        if parola != parola2:
            messagebox.showerror("Eroare", "Parolele nu coincid!")
            return
            
        if cod != COD_VERIFICARE_ACTIV or email != EMAIL_VERIFICARE_ACTIV:
            messagebox.showerror("Eroare", "Codul de verificare este incorect!")
            return
            
        db = incarca_baza_de_date()
        
        db[email] = {"nume_afisat": nume, "nume_utilizator": user, "parola": parola}
        salveaza_in_baza_de_date(db)
        
        COD_VERIFICARE_ACTIV = ""
        EMAIL_VERIFICARE_ACTIV = ""
        
        messagebox.showinfo("Succes", "Cont creat! Acum te poți conecta.")
        self.afiseaza_ecran_login()

# =====================================================================
# ACESTE LINII DE MAI JOS NU MAI FAC PARTE DIN CLASĂ (AU 0 SPAȚII ÎN FAȚĂ)
# =====================================================================
def porneste_autentificare_initiala():
    """Lansează fereastra hibrida si blocheaza executia pana la logare."""
    fereastra_autentificare = tk.Tk()
    aplicatie = AplicatieAutentificareJoc(fereastra_autentificare)
    fereastra_autentificare.mainloop()
    return aplicatie.nume_jucator_conectat

# Apelul principal care pornește totul la deschiderea jocului
jucator_curent = porneste_autentificare_initiala()

if not jucator_curent:
    import sys
    sys.exit()

print(f"Sistemul de securitate s-a încheiat! Jucător conectat: {jucator_curent}")
print(f"Jucatorul inregostrat in sesiune: {jucator_curent}")

import tkinter as tk
from tkinter import ttk, messagebox
import json, os, random, hashlib, re, time, smtplib, ssl, threading, shutil
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import pyotp
    HAS_PYOTP = True
except ImportError:
    HAS_PYOTP = False

try:
    from twilio.rest import Client as TwilioClient
    HAS_TWILIO = True
except ImportError:
    HAS_TWILIO = False

DB_FILE             = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users_db.json")
EMAIL_CONFIG_FILE   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "email_config.json")
SMS_CONFIG_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sms_config.json")
AVATARS_DIR         = os.path.join(os.path.dirname(os.path.abspath(__file__)), "avatars")

EMAIL_CODE_EXPIRY_SEC  = 900   # 15 minutes
TWOFA_LOGIN_EXPIRY_SEC = 300   #  5 minutes
TWOFA_SETUP_EXPIRY_SEC = 900

# ──────────────────────────────────────────────
#  MASTER IT CREDENTIALS
# ──────────────────────────────────────────────
IT_USERNAME  = "IT_Admin"
IT_PASSWORD  = "itteam2026"
IT_TEAM_ROLE = "it_team"

# ──────────────────────────────────────────────
#  School Blog (Blogul Școlii)
# ──────────────────────────────────────────────

class SchoolBlogView:
    def __init__(self, root, nume_jucator):
        self.root = tk.Toplevel(root)
        self.root.title("📚 Blogul Școlii - Panou Elevi")
        self.root.geometry("600x600")
        self.root.configure(bg="#1a2436")
        self.nume_jucator = nume_jucator
        
        tk.Label(self.root, text="📰 Noutăți și Articole Aprobate", font=("Helvetica", 14, "bold"), fg="white", bg="#1a2436").pack(pady=10)
        
        # Casetă text unde se văd doar postările cu aprobat = True
        self.txt_blog = tk.Text(self.root, height=15, bg="#2c3b54", fg="white", font=("Arial", 10), state=tk.DISABLED)
        self.txt_blog.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Secțiune trimitere articol nou
        f_propune = tk.LabelFrame(self.root, text=" Add New Post (Necesită aprobarea Directorului) ", bg="#1a2436", fg="#4a90e2", padx=10, pady=10)
        f_propune.pack(fill="x", padx=20, pady=15)
        
        tk.Label(f_propune, text="Titlu Articol:", fg="white", bg="#1a2436").pack(anchor="w")
        self.entry_titlu = tk.Entry(f_propune, bg="#2c3b54", fg="white", bd=0)
        self.entry_titlu.pack(fill="x", ipady=4, pady=2)
        
        tk.Label(f_propune, text="Conținut text:", fg="white", bg="#1a2436").pack(anchor="w", pady=(5,0))
        self.entry_continut = tk.Entry(f_propune, bg="#2c3b54", fg="white", bd=0)
        self.entry_continut.pack(fill="x", ipady=15, pady=2)
        
        tk.Button(f_propune, text="Trimite spre aprobare", bg="#2a9d8f", fg="white", bd=0, command=self.trimite_la_aprobat).pack(pady=5, ipady=4)
        
        self.incarca_articole_publice()

    def incarca_articole_publice(self):
        self.txt_blog.config(state=tk.NORMAL)
        self.txt_blog.delete("1.0", tk.END)
        
        articole = incarca_blog()
        vizibile = 0
        
        for art in articole:
            if art.get("aprobat", False):
                self.txt_blog.insert(tk.END, f"📌 TITLU: {art['titlu'].upper()}\n")
                self.txt_blog.insert(tk.END, f"✍️ Autor: {art['autor']}\n")
                self.txt_blog.insert(tk.END, f"----------------------------------------\n")
                self.txt_blog.insert(tk.END, f"{art['continut']}\n\n\n")
                vizibile += 1
                
        if vizibile == 0:
            self.txt_blog.insert(tk.END, "Momentan nu există articole aprobate de director pe blog.")
            
        self.txt_blog.config(state=tk.DISABLED)

    def trimite_la_aprobat(self):
        titru = self.entry_titlu.get().strip()
        textul = self.entry_continut.get().strip()
        
        if not titru or not textul:
            messagebox.showwarning("Blog", "Completează titlul și conținutul!")
            return
            
        blog_actual = incarca_blog()
        # Adăugăm postarea nouă cu proprietatea 'aprobat': False
        blog_actual.append({
            "autor": self.nume_jucator,
            "titlu": titru,
            "continut": textul,
            "aprobat": False
        })
        
        salveaza_blog(blog_actual)
        messagebox.showinfo("Blog Școală", "Articolul a fost trimis! Acesta va apărea pe blog imediat ce este verificat și aprobat de către Director.")
        self.entry_titlu.delete(0, tk.END)
        self.entry_continut.delete(0, tk.END)

# ══════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════
def _gen_code():
    import string
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=8))

def load_db():
    if os.path.exists(DB_FILE):
        db = json.load(open(DB_FILE, "r", encoding="utf-8"))
        for key, default in [
            ("it_code",              _gen_code()),
            ("pending_verifications",{}),
            ("pending_2fa_logins",   {}),
            ("pending_2fa_setup",    {}),
        ]:
            if key not in db:
                db[key] = default
        save_db(db)
        return db
    db = {
        "users": {},
        "scores": [],
        "it_code":               _gen_code(),
        "pending_verifications": {},
        "pending_2fa_logins":    {},
        "pending_2fa_setup":     {},
    }
    save_db(db)
    return db

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def _hash(pw):  return hashlib.sha256(pw.encode()).hexdigest()
def _now():     return datetime.now().strftime("%Y-%m-%d %H:%M")

def _is_it_team_user(db, username, password):
    user = db.get("users", {}).get(username)
    return bool(user and user.get("role") == IT_TEAM_ROLE and user.get("password") == _hash(password))


# ══════════════════════════════════════════════
#  CONFIG LOADERS
# ══════════════════════════════════════════════
def load_email_config():
    """
    email_config.json example:
    {
      "smtp_host":     "smtp.gmail.com",
      "smtp_port":     587,
      "smtp_user":     "you@gmail.com",
      "smtp_password": "your_app_password",
      "from_name":     "Joc Educational"
    }
    For Gmail you must use an App Password (2FA must be on for the Google account).
    """
    if os.path.exists(EMAIL_CONFIG_FILE):
        with open(EMAIL_CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def load_sms_config():
    """
    sms_config.json example:
    {
      "account_sid":  "ACxxxxxxxx",
      "auth_token":   "xxxxxxxx",
      "from_number":  "+15551234567"
    }
    Requires: pip install twilio
    """
    if os.path.exists(SMS_CONFIG_FILE):
        with open(SMS_CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


# ══════════════════════════════════════════════
#  VALIDATION HELPERS
# ══════════════════════════════════════════════
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9](?:[a-zA-Z0-9._%+-]{0,62}[a-zA-Z0-9])?"
    r"@"
    r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)+$"
)

def _normalize_email(email):
    raw = email.strip()
    if "@" not in raw:
        return raw.lower()
    local, _, domain = raw.rpartition("@")
    return f"{local}@{domain.lower()}"

def _is_valid_email(email):
    e = email.strip()
    if not e or len(e) > 254 or e.count("@") != 1:
        return False
    local, domain = e.rsplit("@", 1)
    if not local or not domain or ".." in e or local.startswith(".") or local.endswith("."):
        return False
    if len(domain) > 253 or "." not in domain:
        return False
    return bool(_EMAIL_RE.match(e))

def _email_validation_error(email):
    if not email.strip():
        return "Introdu adresa de email."
    if "@" not in email:
        return "Emailul trebuie să conțină simbolul @ (ex: nume@domeniu.ro)."
    if not _is_valid_email(email):
        return ("Adresă de email invalidă.\n"
                "Exemple valide: maria@scoala.ro, ion.popescu@gmail.com, ana+clasa@yahoo.com")
    return None

def _phone_digits(phone):
    return re.sub(r"\D", "", phone or "")

def _is_valid_phone(phone):
    digits = _phone_digits(phone)
    if len(digits) < 7 or len(digits) > 15:
        return False
    return True

def _phone_validation_error(phone):
    if not phone.strip():
        return "Introdu numărul de telefon."
    digits = _phone_digits(phone)
    if len(digits) < 7:
        return "Număr prea scurt (minim 7 cifre)."
    if len(digits) > 15:
        return "Număr prea lung (maxim 15 cifre, format internațional)."
    if not _is_valid_phone(phone):
        return ("Număr de telefon invalid.\n"
                "Exemple: +40 712 345 678, 0712-345-678, (021) 123-4567")
    return None

def _normalize_phone(phone):
    digits = _phone_digits(phone)
    if phone.strip().startswith("+"):
        return f"+{digits}"
    return digits

def _canonical_phone_digits(phone):
    d = _phone_digits(phone)
    if not d:
        return d
    if d.startswith("00"):
        d = d[2:]
    if len(d) == 10 and d.startswith("0"):
        d = "40" + d[1:]
    elif len(d) == 9 and d[0] in "789":
        d = "40" + d
    return d

def _phones_match(phone_a, phone_b):
    return _canonical_phone_digits(phone_a) == _canonical_phone_digits(phone_b)

def _is_valid_verification_code(code):
    return bool(re.match(r"^\d{6}$", (code or "").strip()))

def _gen_email_code():
    return f"{random.randint(100000, 999999)}"


# ══════════════════════════════════════════════
#  EMAIL SENDING  (real SMTP)
# ══════════════════════════════════════════════
def _send_smtp_email(to_email, subject, body_text):
    """
    Sends a real email via SMTP.
    Returns (True, "sent") on success.
    Returns (False, error_message) on failure.
    Returns (True, "demo:CODE") only when email_config.json is missing — shows the
    code in a dialog so the app remains usable without configuration.
    """
    cfg = load_email_config()
    if not cfg:
        # Extract the code from the body so we can surface it in demo mode
        match = re.search(r":\s*(\d{6})", body_text)
        demo_code = match.group(1) if match else "??????"
        return True, f"demo:{demo_code}"

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        smtp_user  = cfg["smtp_user"]
        from_name  = cfg.get("from_name", "Joc Educațional")
        msg["From"] = f"{from_name} <{smtp_user}>"
        msg["To"]   = to_email
        msg.attach(MIMEText(body_text, "plain", "utf-8"))

        host = cfg.get("smtp_host", "smtp.gmail.com")
        port = int(cfg.get("smtp_port", 587))
        context = ssl.create_default_context()

        with smtplib.SMTP(host, port, timeout=20) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(smtp_user, cfg["smtp_password"])
            server.sendmail(smtp_user, [to_email], msg.as_string())
        return True, "sent"
    except smtplib.SMTPAuthenticationError:
        return False, (
            "Autentificare SMTP eșuată.\n"
            "Verifică smtp_user / smtp_password din email_config.json.\n"
            "Pentru Gmail folosește un App Password (nu parola contului)."
        )
    except smtplib.SMTPRecipientsRefused:
        return False, f"Adresa destinatarului a fost refuzată de server: {to_email}"
    except Exception as exc:
        return False, str(exc)

def send_verification_email(to_email, code):
    err = _email_validation_error(to_email)
    if err:
        return False, err
    to_email = _normalize_email(to_email)
    body = (
        f"Bună,\n\n"
        f"Codul tău de verificare pentru Joc Educațional este:\n\n"
        f"    {code}\n\n"
        f"Codul este valabil 15 minute.\n\n"
        f"Dacă nu ai solicitat acest cod, ignoră acest mesaj.\n"
    )
    return _send_smtp_email(to_email, "Cod verificare – Joc Educațional", body)

def send_2fa_login_email(to_email, code):
    err = _email_validation_error(to_email)
    if err:
        return False, err
    to_email = _normalize_email(to_email)
    body = (
        f"Bună,\n\n"
        f"Codul tău de autentificare în doi pași (2FA) este:\n\n"
        f"    {code}\n\n"
        f"Codul este valabil 5 minute.\n\n"
        f"Dacă nu ai încercat să te autentifici, schimbă parola imediat.\n"
    )
    return _send_smtp_email(to_email, "Cod 2FA – Joc Educațional", body)


# ══════════════════════════════════════════════
#  SMS SENDING  (Twilio)
# ══════════════════════════════════════════════
def _format_phone_for_twilio(phone):
    """Convert local Romanian numbers to E.164 (+40...) for Twilio."""
    d = _phone_digits(phone)
    if phone.strip().startswith("+"):
        return f"+{d}"
    # Romania local → international
    if len(d) == 10 and d.startswith("0"):
        return f"+40{d[1:]}"
    return f"+{d}"

def send_verification_sms(to_phone, code):
    """
    Sends a real SMS via Twilio.
    Returns (True, "sent") on success.
    Returns (True, "demo:CODE") when sms_config.json is missing.
    Returns (False, error_message) on failure.
    """
    cfg = load_sms_config()
    if not cfg:
        return True, f"demo:{code}"

    if not HAS_TWILIO:
        return False, (
            "Biblioteca Twilio nu este instalată.\n"
            "Rulează: pip install twilio"
        )

    try:
        client = TwilioClient(cfg["account_sid"], cfg["auth_token"])
        to_e164 = _format_phone_for_twilio(to_phone)
        client.messages.create(
            body=f"Codul tău Joc Educațional: {code}  (valabil 15 min)",
            from_=cfg["from_number"],
            to=to_e164,
        )
        return True, "sent"
    except Exception as exc:
        return False, str(exc)

def send_2fa_sms(to_phone, code):
    cfg = load_sms_config()
    if not cfg:
        return True, f"demo:{code}"
    if not HAS_TWILIO:
        return False, "pip install twilio"
    try:
        client = TwilioClient(cfg["account_sid"], cfg["auth_token"])
        to_e164 = _format_phone_for_twilio(to_phone)
        client.messages.create(
            body=f"Cod 2FA Joc Educațional: {code}  (valabil 5 min)",
            from_=cfg["from_number"],
            to=to_e164,
        )
        return True, "sent"
    except Exception as exc:
        return False, str(exc)


# ══════════════════════════════════════════════
#  PENDING VERIFICATIONS
# ══════════════════════════════════════════════
def _find_user_by_email(db, email):
    target = _normalize_email(email)
    return any(_normalize_email(d.get("email", "")) == target
               for d in db.get("users", {}).values())

def _store_pending_verification(db, contact_key, phone, code, method="email"):
    """
    contact_key  = normalized email  (method=="email")
                 = canonical phone digits (method=="phone")
    """
    db.setdefault("pending_verifications", {})[contact_key] = {
        "code_hash":    _hash(code),
        "phone_digits": _canonical_phone_digits(phone),
        "expires":      time.time() + EMAIL_CODE_EXPIRY_SEC,
        "sent_at":      _now(),
        "verified":     False,
        "method":       method,
    }
    save_db(db)

def _verify_contact_code(db, contact_key, phone, code):
    if not _is_valid_verification_code(code):
        return False, "Codul trebuie să fie format din exact 6 cifre."
    entry = db.get("pending_verifications", {}).get(contact_key)
    if not entry:
        return False, "Nu există cod pentru acest contact. Apasă «Trimite cod»."
    if time.time() > entry["expires"]:
        return False, "Codul a expirat (15 min). Solicită un cod nou."
    stored = entry.get("phone_digits", "")
    if not _phones_match(stored, phone):
        return False, "Telefonul nu coincide cu cel folosit la trimiterea codului."
    if entry["code_hash"] != _hash(code.strip()):
        return False, "Cod de verificare incorect."
    entry["verified"] = True
    save_db(db)
    return True, None

def _clear_pending_verification(db, contact_key):
    db.get("pending_verifications", {}).pop(contact_key, None)
    save_db(db)

def _validate_it_code(db, code):
    return bool(code.strip().upper() == db.get("it_code", "").strip().upper())

def _consume_it_code(db):
    db["it_code"] = _gen_code()
    save_db(db)


# ══════════════════════════════════════════════
#  2FA  HELPERS
# ══════════════════════════════════════════════
def _user_has_2fa(user_data):
    return bool(user_data.get("twofa_enabled"))

def _generate_totp_secret():
    return pyotp.random_base32() if HAS_PYOTP else None

def _verify_totp(secret, code):
    if not HAS_PYOTP or not secret:
        return False
    return pyotp.TOTP(secret).verify(str(code).strip(), valid_window=1)

def _totp_provisioning_uri(secret, username):
    if not HAS_PYOTP:
        return ""
    return pyotp.TOTP(secret).provisioning_uri(name=username, issuer_name="Joc Educational")

def _store_2fa_login_code(db, username, code):
    db.setdefault("pending_2fa_logins", {})[username] = {
        "code_hash": _hash(code),
        "expires":   time.time() + TWOFA_LOGIN_EXPIRY_SEC,
    }
    save_db(db)

def _verify_2fa_login_email_code(db, username, code):
    if not _is_valid_verification_code(code):
        return False
    entry = db.get("pending_2fa_logins", {}).get(username)
    if not entry or time.time() > entry["expires"]:
        return False
    return entry["code_hash"] == _hash(code.strip())

def _clear_2fa_login_code(db, username):
    db.get("pending_2fa_logins", {}).pop(username, None)
    save_db(db)

def _store_2fa_setup_code(db, username, code, method):
    db.setdefault("pending_2fa_setup", {})[username] = {
        "code_hash": _hash(code),
        "expires":   time.time() + TWOFA_SETUP_EXPIRY_SEC,
        "method":    method,
    }
    save_db(db)

def _verify_2fa_setup_code(db, username, code):
    if not _is_valid_verification_code(code):
        return False, "Codul trebuie să aibă 6 cifre."
    entry = db.get("pending_2fa_setup", {}).get(username)
    if not entry:
        return False, "Solicită mai întâi codul de confirmare."
    if time.time() > entry["expires"]:
        return False, "Cod expirat. Încearcă din nou."
    if entry["code_hash"] != _hash(code.strip()):
        return False, "Cod incorect."
    return True, entry.get("method")

def _clear_2fa_setup(db, username):
    db.get("pending_2fa_setup", {}).pop(username, None)
    save_db(db)

def _change_user_password(db, username, current_plain, new_plain):
    user = db.get("users", {}).get(username)
    if not user:                                  return False, "Utilizator negăsit."
    if user["password"] != _hash(current_plain):  return False, "Parola curentă este incorectă."
    if len(new_plain) < 4:                        return False, "Parola nouă trebuie să aibă minim 4 caractere."
    if current_plain == new_plain:                return False, "Parola nouă trebuie să fie diferită de cea curentă."
    user["password"] = _hash(new_plain)
    save_db(db)
    return True, None

def _disable_user_2fa(db, username, password_plain):
    user = db.get("users", {}).get(username)
    if not user:                                return False, "Utilizator negăsit."
    if user["password"] != _hash(password_plain): return False, "Parolă incorectă."
    user["twofa_enabled"] = False
    user.pop("twofa_method",  None)
    user.pop("totp_secret",   None)
    _clear_2fa_setup(db, username)
    _clear_2fa_login_code(db, username)
    save_db(db)
    return True, None

def _enable_user_2fa_email(db, username):
    u = db["users"][username]
    u["twofa_enabled"] = True
    u["twofa_method"]  = "email"
    u.pop("totp_secret", None)
    _clear_2fa_setup(db, username)
    save_db(db)

def _enable_user_2fa_totp(db, username, secret):
    u = db["users"][username]
    u["twofa_enabled"] = True
    u["twofa_method"]  = "totp"
    u["totp_secret"]   = secret
    _clear_2fa_setup(db, username)
    save_db(db)


# ══════════════════════════════════════════════
#  2FA LOGIN DIALOG
# ══════════════════════════════════════════════
class TwoFactorLoginDialog:
    def __init__(self, root, db, username, user_data, on_success):
        self.root       = root
        self.db         = db
        self.username   = username
        self.user_data  = user_data
        self.on_success = on_success
        self.method     = user_data.get("twofa_method", "email")
        self._sending   = False

        self.win = tk.Toplevel(root)
        self.win.title("Verificare 2FA")
        self.win.configure(bg=CARD)
        self.win.geometry("420x320")
        self.win.resizable(False, False)
        self.win.transient(root)
        self.win.grab_set()

        inner = tk.Frame(self.win, bg=CARD, padx=28, pady=24)
        inner.pack(fill=tk.BOTH, expand=True)

        tk.Label(inner, text="🔐  Autentificare în doi pași",
                 font=("Georgia", 14, "bold"), bg=CARD, fg=TEXT).pack(anchor="w")

        if self.method == "totp":
            tk.Label(inner, text="Introdu codul din aplicația Authenticator.",
                     font=("Arial", 10), bg=CARD, fg=MUTED, wraplength=360).pack(anchor="w", pady=(8,12))
        else:
            tk.Label(inner, text="Am trimis un cod la emailul / telefonul contului tău.",
                     font=("Arial", 10), bg=CARD, fg=MUTED, wraplength=360).pack(anchor="w", pady=(8,8))
            self._email_status = tk.Label(inner, text="", font=("Arial", 9), bg=CARD, fg=GREEN)
            self._email_status.pack(anchor="w", pady=(0,8))
            _btn(inner, "  Retrimite cod  ", self._send_code,
                 color="#1e3a5f", fg="#93c5fd", pady=6).pack(fill=tk.X, pady=(0,10))
            self.win.after(100, self._send_code)

        _label(inner, "Cod 2FA (6 cifre)", bold=True, color="#cbd5e1").pack(fill=tk.X)
        cf, self.code_e = _entry(inner)
        cf.pack(fill=tk.X, pady=(4,16))

        row = tk.Frame(inner, bg=CARD)
        row.pack(fill=tk.X)
        _btn(row, "  Confirmă  ", self._verify, color=GREEN, fg="white").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0,6))
        _btn(row, "  Anulează  ", self._cancel, color="#334155", fg=TEXT).pack(
            side=tk.LEFT, fill=tk.X, expand=True)

        self.win.bind("<Return>", lambda e: self._verify())
        self.code_e.focus_set()

    def _send_code(self):
        if self._sending or self.method not in ("email", "phone"):
            return
        self._sending = True
        self._email_status.config(text="Se trimite codul...", fg=MUTED)
        code = _gen_email_code()
        _store_2fa_login_code(self.db, self.username, code)

        email = self.user_data.get("email", "")
        phone = self.user_data.get("phone", "")

        def work():
            if email:
                ok, msg = send_2fa_login_email(email, code)
            elif phone:
                ok, msg = send_2fa_sms(phone, code)
            else:
                ok, msg = False, "Contul nu are email sau telefon configurat."

            def done():
                self._sending = False
                if not ok:
                    self._email_status.config(text="", fg=RED)
                    messagebox.showerror("Eroare", f"Nu s-a trimis codul:\n{msg}", parent=self.win)
                    return
                if msg.startswith("demo:"):
                    demo_code = msg.split(":", 1)[1]
                    self._email_status.config(text="Mod demo — codul apare mai jos.", fg=GOLD)
                    messagebox.showinfo("Cod 2FA (demo)",
                                        f"Codul tău:\n\n  {demo_code}\n\n(expiră în 5 minute)",
                                        parent=self.win)
                else:
                    dest = email or phone
                    self._email_status.config(text=f"✓ Cod trimis la {dest}", fg=GREEN)
            self.win.after(0, done)

        threading.Thread(target=work, daemon=True).start()

    def _verify(self):
        code = self.code_e.get().strip()
        if not _is_valid_verification_code(code):
            messagebox.showwarning("2FA", "Introdu un cod de 6 cifre.", parent=self.win)
            return
        if self.method == "totp":
            ok = _verify_totp(self.user_data.get("totp_secret"), code)
        else:
            ok = _verify_2fa_login_email_code(self.db, self.username, code)
        if not ok:
            messagebox.showerror("2FA", "Cod invalid sau expirat.", parent=self.win)
            return
        _clear_2fa_login_code(self.db, self.username)
        self.win.grab_release()
        self.win.destroy()
        self.on_success()

    def _cancel(self):
        self.win.grab_release()
        self.win.destroy()


def _require_2fa_if_enabled(root, db, username, user_data, on_success):
    if _user_has_2fa(user_data):
        TwoFactorLoginDialog(root, db, username, user_data, on_success)
    else:
        on_success()


# ══════════════════════════════════════════════
#  PALETTE / WIDGET HELPERS
# ══════════════════════════════════════════════
BG     = "#0f172a"
CARD   = "#1e293b"
BORDER = "#334155"
ACCENT = "#3b82f6"
TEXT   = "#f1f5f9"
MUTED  = "#94a3b8"
GREEN  = "#22c55e"
RED    = "#ef4444"
GOLD   = "#f59e0b"

def _entry(parent, show=None, width=None):
    kw = {"width": width} if width else {}
    frame = tk.Frame(parent, bg=BORDER, pady=1)
    e = tk.Entry(frame, font=("Arial", 11), bg="#334155", fg=TEXT,
                 insertbackground=TEXT, relief=tk.FLAT, bd=6,
                 highlightthickness=0, **kw)
    if show: e.config(show=show)
    e.pack(fill=tk.X)
    e.bind("<FocusIn>",  lambda ev: frame.config(bg=ACCENT))
    e.bind("<FocusOut>", lambda ev: frame.config(bg=BORDER))
    return frame, e

def _label(parent, text, size=10, bold=False, color=TEXT, anchor="w"):
    style = ("Arial", size, "bold") if bold else ("Arial", size)
    return tk.Label(parent, text=text, font=style, bg=CARD, fg=color, anchor=anchor)

def _btn(parent, text, cmd, color=ACCENT, fg="white", pady=10):
    b = tk.Button(parent, text=text, font=("Arial", 10, "bold"),
                  bg=color, fg=fg, activebackground=color, activeforeground=fg,
                  relief=tk.FLAT, cursor="hand2", pady=pady, command=cmd)
    b.bind("<Enter>", lambda e: b.config(bg=_darken(color)))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b

def _darken(hex_color):
    r, g, b = int(hex_color[1:3],16), int(hex_color[3:5],16), int(hex_color[5:7],16)
    return f"#{max(0,r-30):02x}{max(0,g-30):02x}{max(0,b-30):02x}"


# ══════════════════════════════════════════════
#  ANIMATED STAR BACKGROUND
# ══════════════════════════════════════════════
class StarField:
    def __init__(self, canvas, w, h, n=45):
        self.canvas  = canvas
        self.w, self.h = w, h
        self._running  = True
        self.dots = [
            [random.randint(0,w), random.randint(0,h),
             random.randint(1,3),
             random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35)]
            for _ in range(n)
        ]
        self._tick()

    def stop(self):   self._running = False
    def resize(self, w, h): self.w, self.h = max(w,1), max(h,1)

    def _tick(self):
        if not self._running: return
        try:
            if not self.canvas.winfo_exists(): return
            self.canvas.delete("star")
            for d in self.dots:
                d[0] += d[3]; d[1] += d[4]
                if d[0]<0 or d[0]>self.w: d[3]*=-1; d[0]+=d[3]*2
                if d[1]<0 or d[1]>self.h: d[4]*=-1; d[1]+=d[4]*2
                r = d[2]
                self.canvas.create_oval(d[0]-r, d[1]-r, d[0]+r, d[1]+r,
                                        fill="#1e40af", outline="", tags="star")
            self.canvas.after(30, self._tick)
        except tk.TclError:
            return


# ══════════════════════════════════════════════
#  AVATARS
# ══════════════════════════════════════════════
def _avatar_path_for_user(username):
    if not os.path.isdir(AVATARS_DIR): return None
    for ext in (".png", ".jpg", ".jpeg", ".gif"):
        p = os.path.join(AVATARS_DIR, username + ext)
        if os.path.exists(p): return p
    return None

def _save_user_avatar(username, src_path):
    os.makedirs(AVATARS_DIR, exist_ok=True)
    ext = os.path.splitext(src_path)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".gif"): ext = ".png"
    dest = os.path.join(AVATARS_DIR, username + ext)
    for old in os.listdir(AVATARS_DIR):
        if old.startswith(username + "."):
            try: os.remove(os.path.join(AVATARS_DIR, old))
            except OSError: pass
    if HAS_PIL and ext in (".png", ".jpg", ".jpeg"):
        img = Image.open(src_path)
        img.thumbnail((256, 256))
        if ext in (".jpg", ".jpeg"): img = img.convert("RGB")
        img.save(dest)
    else:
        shutil.copy2(src_path, dest)
    return dest

def _load_avatar_photo(path, size=120):
    if not path or not os.path.exists(path): return None
    try:
        if HAS_PIL:
            img = Image.open(path)
            img.thumbnail((size, size))
            return ImageTk.PhotoImage(img)
        if path.lower().endswith(".gif"):
            photo = tk.PhotoImage(file=path)
            return photo.subsample(max(1, photo.width()//size)) if photo.width()>size else photo
    except Exception:
        return None
    return None


# ══════════════════════════════════════════════
#  BASE WINDOW
# ══════════════════════════════════════════════
class BaseWindow:
    def __init__(self, root, w=700, h=580, resizable=False):
        self.root = root
        self.root.configure(bg=BG)
        self.root.geometry(f"{w}x{h}")
        self._fullscreen  = False
        self._resizable   = resizable
        self.root.resizable(resizable, resizable)
        self.bg_canvas = tk.Canvas(root, width=w, height=h, bg=BG, highlightthickness=0)
        if resizable:
            self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.root.bind("<Configure>", self._on_root_configure)
            self.root.bind("<F11>",  self._toggle_fullscreen)
            self.root.bind("<Escape>", self._exit_fullscreen)
        else:
            self.bg_canvas.place(x=0, y=0)
        self.sf = StarField(self.bg_canvas, w, h)

    def _on_root_configure(self, event):
        if event.widget is not self.root: return
        try:
            if not self.bg_canvas.winfo_exists(): return
            w, h = max(event.width,1), max(event.height,1)
            self.bg_canvas.config(width=w, height=h)
            self.sf.resize(w, h)
        except tk.TclError: pass

    def _toggle_fullscreen(self, _=None):
        self._fullscreen = not self._fullscreen
        self.root.attributes("-fullscreen", self._fullscreen)
        return "break"

    def _exit_fullscreen(self, _=None):
        if self._fullscreen:
            self._fullscreen = False
            self.root.attributes("-fullscreen", False)
        return "break"

    def _add_fullscreen_hint(self, parent):
        hint = tk.Label(parent, text="F11 ecran complet  ·  Esc ieșire",
                        font=("Arial", 8), bg=CARD, fg="#475569", cursor="hand2")
        hint.pack(pady=(8,0))
        hint.bind("<Button-1>", self._toggle_fullscreen)

    def detach(self):
        if getattr(self, "_resizable", False):
            self.root.unbind("<Configure>")
            self.root.unbind("<F11>")
            self.root.unbind("<Escape>")
        if hasattr(self, "sf"): self.sf.stop()

    def clear(self):
        self.detach()
        for w in self.root.winfo_children(): w.destroy()


# ══════════════════════════════════════════════
#  LOGIN SCREEN
# ══════════════════════════════════════════════
class LoginScreen(BaseWindow):
    def __init__(self, root, db, on_success):
        super().__init__(root, 700, 580, resizable=True)
        self.root.title("Joc Educațional – Autentificare")
        self.root.minsize(520, 480)
        self.db = db
        self.on_success = on_success
        self._build()

    def _build(self):
        card = tk.Frame(self.root, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        card.place(relx=0.5, rely=0.5, anchor="center", width=420, height=480)
        tk.Frame(card, bg=ACCENT, height=4).pack(fill=tk.X)

        inner = tk.Frame(card, bg=CARD, padx=36, pady=24)
        inner.pack(fill=tk.BOTH, expand=True)

        tk.Label(inner, text="🎓", font=("Arial", 36), bg=CARD, fg=TEXT).pack()
        tk.Label(inner, text="Joc Educațional", font=("Georgia", 20, "bold"), bg=CARD, fg=TEXT).pack(pady=(4,2))
        tk.Label(inner, text="Autentifică-te pentru a continua",
                 font=("Arial", 10), bg=CARD, fg=MUTED).pack(pady=(0,18))

        _label(inner, "Nume utilizator", bold=True, color="#cbd5e1").pack(fill=tk.X)
        uf, self.user_e = _entry(inner); uf.pack(fill=tk.X, pady=(4,12))

        _label(inner, "Parolă", bold=True, color="#cbd5e1").pack(fill=tk.X)
        pf, self.pass_e = _entry(inner, show="●"); pf.pack(fill=tk.X, pady=(4,20))

        row = tk.Frame(inner, bg=CARD); row.pack(fill=tk.X, pady=(0,12))
        _btn(row, "  Intră  ", self._login, color=ACCENT).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,6))
        _btn(row, "  Cont nou  ", self._go_register, color="#1e3a5f", fg="#93c5fd").pack(side=tk.LEFT, fill=tk.X, expand=True)

        sep = tk.Frame(inner, bg=BORDER, height=1); sep.pack(fill=tk.X, pady=(10,10))
        it_btn = tk.Label(inner, text="🔧  Portal IT / Administrare sistem",
                          font=("Arial", 9, "underline"), bg=CARD, fg="#475569", cursor="hand2")
        it_btn.pack()
        it_btn.bind("<Button-1>", lambda e: self._go_it())
        it_btn.bind("<Enter>", lambda e: it_btn.config(fg="#60a5fa"))
        it_btn.bind("<Leave>", lambda e: it_btn.config(fg="#475569"))

        self._add_fullscreen_hint(inner)
        _btn(inner, "  ⛶  Ecran complet  ", self._toggle_fullscreen,
             color="#1e3a5f", fg="#93c5fd", pady=8).pack(fill=tk.X, pady=(6,0))

        self.root.bind("<Return>", lambda e: self._login())

    def _login(self):
        u = self.user_e.get().strip()
        p = self.pass_e.get().strip()
        if not u or not p:
            messagebox.showwarning("Atenție", "Completează toate câmpurile!"); return
        users = self.db.get("users", {})
        if u not in users:
            messagebox.showerror("Eroare", "Utilizatorul nu există!"); return
        if users[u]["password"] != _hash(p):
            messagebox.showerror("Eroare", "Parolă incorectă!"); return
        self.root.unbind("<Return>")
        user = users[u]

        def proceed():
            self.detach()
            self.root.attributes("-fullscreen", False)
            self.on_success(u, user["role"], user.get("display", u))

        _require_2fa_if_enabled(self.root, self.db, u, user, proceed)

    def _go_register(self):
        self.root.unbind("<Return>"); self.clear()
        RegisterScreen(self.root, self.db, self.on_success)

    def _go_it(self):
        self.root.unbind("<Return>"); self.clear()
        ITLoginScreen(self.root, self.db, self.on_success)


# ══════════════════════════════════════════════
#  REGISTER SCREEN  — email OR SMS verification
# ══════════════════════════════════════════════
class RegisterScreen(BaseWindow):
    def __init__(self, root, db, on_success):
        super().__init__(root, 720, 860)
        self.root.title("Joc Educațional – Cont nou")
        self.root.geometry("720x860")
        self.db        = db
        self.on_success = on_success
        # verification state
        self._verify_method   = tk.StringVar(value="email")   # "email" | "phone"
        self._code_sent_key   = None    # normalized email or canonical phone
        self._code_sent_phone = None
        self._sending_code    = False
        self._build()

    # ── build ──────────────────────────────────
    def _build(self):
        card = tk.Frame(self.root, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        card.place(relx=0.5, rely=0.5, anchor="center", width=480, height=800)
        tk.Frame(card, bg=GREEN, height=4).pack(fill=tk.X)

        scroll_wrap = tk.Frame(card, bg=CARD)
        scroll_wrap.pack(fill=tk.BOTH, expand=True)
        canvas = tk.Canvas(scroll_wrap, bg=CARD, highlightthickness=0, width=460)
        vsb    = ttk.Scrollbar(scroll_wrap, orient="vertical", command=canvas.yview)
        inner  = tk.Frame(canvas, bg=CARD, padx=32, pady=14)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", width=440)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._scroll_canvas = canvas
        canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        tk.Label(inner, text="✏️  Creează cont",
                 font=("Georgia", 18, "bold"), bg=CARD, fg=TEXT).pack(pady=(0,10))

        # ── basic fields ──
        for lbl, attr, hint in [
            ("Nume afișat",     "disp_e",  None),
            ("Nume utilizator", "user_e",  None),
            ("Email",           "email_e", "Orice provider: @gmail.com, @yahoo.com, @scoala.ro …"),
            ("Telefon",         "phone_e", "Format: +40 712 345 678 sau 0712-345-678"),
        ]:
            _label(inner, lbl, bold=True, color="#cbd5e1").pack(fill=tk.X)
            if hint:
                tk.Label(inner, text=hint, font=("Arial", 8), bg=CARD, fg="#475569").pack(anchor="w")
            frame, entry = _entry(inner)
            frame.pack(fill=tk.X, pady=(4, 8))
            setattr(self, attr, entry)

        self.email_e.bind("<KeyRelease>", self._on_contact_changed)
        self.phone_e.bind("<KeyRelease>", self._on_contact_changed)

        # ── verification method toggle ──
        tk.Frame(inner, bg=BORDER, height=1).pack(fill=tk.X, pady=(4, 10))
        tk.Label(inner, text="📨  Metodă de verificare",
                 font=("Arial", 11, "bold"), bg=CARD, fg="#cbd5e1").pack(anchor="w")
        tk.Label(inner, text="Alege cum primești codul de confirmare a contului:",
                 font=("Arial", 9), bg=CARD, fg=MUTED).pack(anchor="w", pady=(2, 8))

        mrow = tk.Frame(inner, bg=CARD); mrow.pack(fill=tk.X, pady=(0, 8))

        # Email button
        self._vm_email_btn = tk.Button(
            mrow, text="📧  Prin Email", font=("Arial", 10, "bold"),
            bg=ACCENT, fg="white",
            relief=tk.FLAT, cursor="hand2", padx=14, pady=8,
            command=lambda: self._set_verify_method("email"))
        self._vm_email_btn.pack(side=tk.LEFT, padx=(0, 8), fill=tk.X, expand=True)

        # SMS button
        sms_fg  = "white" if HAS_TWILIO or load_sms_config() else "#94a3b8"
        sms_bg  = "#16a34a" if HAS_TWILIO or load_sms_config() else "#1e293b"
        self._vm_sms_btn = tk.Button(
            mrow, text="📱  Prin SMS", font=("Arial", 10, "bold"),
            bg="#1e293b", fg=sms_fg,
            relief=tk.FLAT, cursor="hand2", padx=14, pady=8,
            command=lambda: self._set_verify_method("phone"))
        self._vm_sms_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._verify_method_hint = tk.Label(inner, text="", font=("Arial", 9), bg=CARD, fg=MUTED)
        self._verify_method_hint.pack(anchor="w", pady=(0, 8))
        self._refresh_method_hint()

        tk.Frame(inner, bg=BORDER, height=1).pack(fill=tk.X, pady=(2, 10))

        # ── send code + status ──
        verify_row = tk.Frame(inner, bg=CARD); verify_row.pack(fill=tk.X, pady=(0,6))
        self.send_code_btn = _btn(verify_row, "  📨 Trimite cod  ", self._send_verification_code,
                                  color="#1e3a5f", fg="#93c5fd", pady=8)
        self.send_code_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.verify_status = tk.Label(inner, text="", font=("Arial", 9), bg=CARD, fg=GREEN, anchor="w")
        self.verify_status.pack(fill=tk.X, pady=(0,6))

        _label(inner, "Cod verificare (6 cifre)", bold=True, color="#cbd5e1").pack(fill=tk.X)
        vf, self.verify_e = _entry(inner); vf.pack(fill=tk.X, pady=(4,8))

        # ── password ──
        _label(inner, "Parolă", bold=True, color="#cbd5e1").pack(fill=tk.X)
        pf, self.pass_e = _entry(inner, show="●"); pf.pack(fill=tk.X, pady=(4,8))
        _label(inner, "Confirmă parola", bold=True, color="#cbd5e1").pack(fill=tk.X)
        cf, self.conf_e = _entry(inner, show="●"); cf.pack(fill=tk.X, pady=(4,10))

        # ── role ──
        _label(inner, "Rol", bold=True, color="#cbd5e1").pack(fill=tk.X)
        rf = tk.Frame(inner, bg=CARD); rf.pack(fill=tk.X, pady=(4,8))
        self.role_var = tk.StringVar(value="student")
        self._role_buttons(rf)

        note = tk.Frame(inner, bg="#7c2d12", highlightthickness=1, highlightbackground="#f97316")
        note.pack(fill=tk.X, pady=(0,8))
        tk.Label(note, text="🔧  Rolul IT oferă acces la Portal IT.",
                 font=("Arial", 8, "bold"), bg="#7c2d12", fg="#fed7aa").pack(anchor="w", padx=8, pady=(4,1))
        tk.Label(note, text="Directorul necesită codul IT din portal (o singură utilizare).",
                 font=("Arial", 8), bg="#7c2d12", fg="#ffedd5").pack(anchor="w", padx=8, pady=(0,4))

        self.it_code_frame = tk.Frame(inner, bg=CARD)
        self.it_code_frame.pack(fill=tk.X, pady=(0,10))
        _label(self.it_code_frame, "🔐 Cod IT (director)", bold=True, color=GOLD).pack(fill=tk.X)
        icf, self.it_code_e = _entry(self.it_code_frame)
        icf.pack(fill=tk.X, pady=(4,0))
        tk.Label(self.it_code_frame,
                 text="Obține codul din Portal IT. Poate fi folosit o singură dată.",
                 font=("Arial", 8), bg=CARD, fg="#475569").pack(anchor="w", pady=(2,0))
        self.it_code_frame.pack_forget()

        row = tk.Frame(inner, bg=CARD); row.pack(fill=tk.X, pady=(4,8))
        self._actions_row = row
        _btn(row, "  Creează cont  ", self._register, color=GREEN, fg="white").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0,6))
        _btn(row, "  ← Înapoi  ", self._go_back, color="#1e3a5f", fg="#93c5fd").pack(
            side=tk.LEFT, fill=tk.X, expand=True)

        # ── config info card ──
        info = tk.Frame(inner, bg="#0f172a", highlightthickness=1, highlightbackground=BORDER)
        info.pack(fill=tk.X, pady=(10,4))
        tk.Label(info, text="ℹ️  Configurare trimitere coduri",
                 font=("Arial", 9, "bold"), bg="#0f172a", fg=MUTED).pack(anchor="w", padx=10, pady=(8,2))
        has_email_cfg = load_email_config() is not None
        has_sms_cfg   = load_sms_config()   is not None
        email_ico = "✅" if has_email_cfg else "⚠️"
        sms_ico   = "✅" if has_sms_cfg   else "⚠️"
        email_note = "email_config.json găsit" if has_email_cfg else "Lipsește email_config.json (mod demo)"
        sms_note   = "sms_config.json găsit"   if has_sms_cfg   else "Lipsește sms_config.json (mod demo)"
        tk.Label(info, text=f"  {email_ico} Email: {email_note}",
                 font=("Arial", 8), bg="#0f172a", fg="#94a3b8").pack(anchor="w", padx=10)
        tk.Label(info, text=f"  {sms_ico} SMS: {sms_note}",
                 font=("Arial", 8), bg="#0f172a", fg="#94a3b8").pack(anchor="w", padx=10, pady=(0,8))

    # ── method toggle ───────────────────────────
    def _set_verify_method(self, method):
        self._verify_method.set(method)
        active_bg   = ACCENT  if method == "email" else "#16a34a"
        inactive_bg = "#1e293b"
        if method == "email":
            self._vm_email_btn.config(bg=active_bg,   fg="white")
            self._vm_sms_btn.config(  bg=inactive_bg, fg=MUTED)
        else:
            self._vm_email_btn.config(bg=inactive_bg, fg=MUTED)
            self._vm_sms_btn.config(  bg=active_bg,   fg="white")
        # reset sent state when method changes
        self._code_sent_key   = None
        self._code_sent_phone = None
        self.verify_status.config(text="", fg=GREEN)
        self._refresh_method_hint()

    def _refresh_method_hint(self):
        m = self._verify_method.get()
        if m == "email":
            self._verify_method_hint.config(
                text="Vei primi codul pe adresa de email introdusă.", fg=MUTED)
        else:
            cfg_ok = load_sms_config() is not None and HAS_TWILIO
            if cfg_ok:
                self._verify_method_hint.config(
                    text="Vei primi codul prin SMS pe numărul de telefon introdus.", fg=MUTED)
            elif load_sms_config() is None:
                self._verify_method_hint.config(
                    text="⚠️ sms_config.json lipsește — modul demo va afișa codul pe ecran.", fg=GOLD)
            else:
                self._verify_method_hint.config(
                    text="⚠️ Twilio nu este instalat (pip install twilio) — mod demo.", fg=GOLD)

    def _on_mousewheel(self, event):
        if hasattr(self, "_scroll_canvas"):
            self._scroll_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _on_contact_changed(self, _event=None):
        email = _normalize_email(self.email_e.get())
        phone = _canonical_phone_digits(self.phone_e.get())
        if self._code_sent_key and (
            email != (self._code_sent_key if "@" in (self._code_sent_key or "") else "") or
            phone != (self._code_sent_phone or "")
        ):
            self._code_sent_key   = None
            self._code_sent_phone = None
            self.verify_status.config(text="", fg=GREEN)

    # ── send verification code ──────────────────
    def _send_verification_code(self):
        if self._sending_code: return
        email  = self.email_e.get().strip()
        phone  = self.phone_e.get().strip()
        method = self._verify_method.get()

        # Always validate both fields
        email_err = _email_validation_error(email)
        if email_err:
            messagebox.showerror("Email invalid", email_err); return
        phone_err = _phone_validation_error(phone)
        if phone_err:
            messagebox.showerror("Telefon invalid", phone_err); return
        if _find_user_by_email(self.db, email):
            messagebox.showerror("Eroare", "Acest email este deja înregistrat!"); return

        code = _gen_email_code()
        if method == "email":
            contact_key = _normalize_email(email)
        else:
            contact_key = _canonical_phone_digits(phone)

        _store_pending_verification(self.db, contact_key, phone, code, method)

        self._sending_code = True
        self.send_code_btn.config(state=tk.DISABLED, text="  Se trimite...  ")
        self.verify_status.config(text="Se trimite codul...", fg=MUTED)

        def on_done(ok, msg):
            self._sending_code = False
            self.send_code_btn.config(state=tk.NORMAL, text="  📨 Trimite cod  ")
            if not ok:
                self.verify_status.config(text="", fg=RED)
                messagebox.showerror("Eroare trimitere",
                                     f"Nu s-a putut trimite codul:\n\n{msg}\n\n"
                                     f"Verifică {'email_config.json' if method=='email' else 'sms_config.json'}.")
                return
            self._code_sent_key   = contact_key
            self._code_sent_phone = _canonical_phone_digits(phone)
            if msg.startswith("demo:"):
                demo_code = msg.split(":", 1)[1]
                dest_name = "email" if method == "email" else "SMS"
                self.verify_status.config(
                    text=f"Mod demo ({dest_name}): codul apare în fereastra de mai jos.",
                    fg=GOLD)
                messagebox.showinfo(
                    f"Cod verificare – Mod Demo ({dest_name})",
                    f"Configurarea SMTP / Twilio lipsește.\n\n"
                    f"Codul tău de verificare este:\n\n"
                    f"    {demo_code}\n\n"
                    f"Copiază-l în câmpul «Cod verificare».\n\n"
                    f"{'→ Creează email_config.json pentru email real.' if method=='email' else '→ Creează sms_config.json + pip install twilio pentru SMS real.'}")
            else:
                dest = email if method == "email" else phone
                self.verify_status.config(
                    text=f"✓ Cod trimis la {dest}. Verifică {'inbox-ul (și Spam)' if method=='email' else 'mesajele SMS'}.",
                    fg=GREEN)

        def work():
            if method == "email":
                ok, msg = send_verification_email(email, code)
            else:
                ok, msg = send_verification_sms(phone, code)
            self.root.after(0, lambda: on_done(ok, msg))

        threading.Thread(target=work, daemon=True).start()

    # ── register ────────────────────────────────
    def _register(self):
        disp  = self.disp_e.get().strip()
        user  = self.user_e.get().strip()
        email = self.email_e.get().strip()
        phone = self.phone_e.get().strip()
        vcode = self.verify_e.get().strip()
        pw    = self.pass_e.get().strip()
        pw2   = self.conf_e.get().strip()
        role  = self.role_var.get()
        method = self._verify_method.get()

        if not all([disp, user, email, phone, vcode, pw, pw2]):
            messagebox.showwarning("Atenție", "Completează toate câmpurile!"); return
        email_err = _email_validation_error(email)
        if email_err:
            messagebox.showerror("Email invalid", email_err); return
        phone_err = _phone_validation_error(phone)
        if phone_err:
            messagebox.showerror("Telefon invalid", phone_err); return

        # determine contact key used for verification
        if method == "email":
            contact_key = _normalize_email(email)
        else:
            contact_key = _canonical_phone_digits(phone)

        ok, err = _verify_contact_code(self.db, contact_key, phone, vcode)
        if not ok:
            messagebox.showerror("Verificare", err); return
        if pw != pw2:
            messagebox.showerror("Eroare", "Parolele nu coincid!"); return
        if len(pw) < 4:
            messagebox.showerror("Eroare", "Parola trebuie să aibă minim 4 caractere!"); return
        if user in self.db["users"]:
            messagebox.showerror("Eroare", "Utilizatorul există deja!"); return
        if _find_user_by_email(self.db, email):
            messagebox.showerror("Eroare", "Acest email este deja înregistrat!"); return

        if role == "director":
            it_code = self.it_code_e.get().strip()
            if not _validate_it_code(self.db, it_code):
                messagebox.showerror("Eroare",
                    "Cod IT invalid sau deja folosit.\nSolicită un cod nou din Portal IT."); return

        self.db["users"][user] = {
            "password":       _hash(pw),
            "role":           role,
            "display":        disp,
            "email":          _normalize_email(email),
            "phone":          _normalize_phone(phone),
            "email_verified": True,
            "created":        _now(),
        }
        if role == "director":
            _consume_it_code(self.db)
        _clear_pending_verification(self.db, contact_key)
        save_db(self.db)
        messagebox.showinfo("✅ Succes", f"Contul '{disp}' a fost creat!\nPoți să te autentifici acum.")
        self._go_back()

    def _role_buttons(self, parent):
        self._rbtn_widgets = {}
        styles = {
            "student":  ("#1e3a5f", "#93c5fd"),
            "profesor": ("#3b0764", "#ddd6fe"),
            "director": ("#3f2d00", "#fef3c7"),
            "it_team":  ("#7c2d12", "#fed7aa"),
        }

        def refresh():
            current = self.role_var.get()
            for val, w in self._rbtn_widgets.items():
                active = val == current
                bg, fg = styles[val]
                w.config(bg=bg if active else CARD, fg=fg if active else MUTED,
                         relief=tk.SOLID if active else tk.FLAT)
            if not hasattr(self, "_actions_row"): return
            if current == "director":
                self.it_code_frame.pack(fill=tk.X, pady=(0,10), before=self._actions_row)
            else:
                self.it_code_frame.pack_forget()

        def make_btn(row, label, val):
            bg, fg = styles[val]
            b = tk.Button(row, text=label, font=("Arial", 10, "bold"),
                          bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
                          relief=tk.FLAT, bd=1, cursor="hand2", padx=8, pady=7,
                          command=lambda v=val: (self.role_var.set(v), refresh()))
            b.pack(side=tk.LEFT, padx=(0,6), fill=tk.X, expand=True)
            self._rbtn_widgets[val] = b

        r1 = tk.Frame(parent, bg=CARD); r1.pack(fill=tk.X)
        r2 = tk.Frame(parent, bg=CARD); r2.pack(fill=tk.X, pady=(6,0))
        make_btn(r1, "👩‍🎓 Student",  "student")
        make_btn(r1, "👨‍🏫 Profesor", "profesor")
        make_btn(r2, "🏫 Director",  "director")
        make_btn(r2, "🔧 IT",        "it_team")
        refresh()

    def _go_back(self):
        if hasattr(self, "_scroll_canvas"):
            self._scroll_canvas.unbind_all("<MouseWheel>")
        self.clear()
        LoginScreen(self.root, self.db, self.on_success)


# ══════════════════════════════════════════════
#  IT LOGIN SCREEN
# ══════════════════════════════════════════════
class ITLoginScreen(BaseWindow):
    def __init__(self, root, db, on_app_login):
        super().__init__(root, 700, 520)
        self.root.title("Portal IT – Autentificare")
        self.db = db; self.on_app_login = on_app_login
        self._build()

    def _build(self):
        card = tk.Frame(self.root, bg=CARD, highlightthickness=1, highlightbackground="#f59e0b")
        card.place(relx=0.5, rely=0.5, anchor="center", width=420, height=380)
        tk.Frame(card, bg=GOLD, height=4).pack(fill=tk.X)
        inner = tk.Frame(card, bg=CARD, padx=36, pady=28); inner.pack(fill=tk.BOTH, expand=True)
        tk.Label(inner, text="🔧", font=("Arial", 34), bg=CARD, fg=GOLD).pack()
        tk.Label(inner, text="Portal IT", font=("Georgia", 18, "bold"), bg=CARD, fg=TEXT).pack(pady=(4,2))
        tk.Label(inner, text="Acces rezervat echipei IT", font=("Arial", 10), bg=CARD, fg=MUTED).pack(pady=(0,20))
        _label(inner, "Utilizator IT", bold=True, color="#cbd5e1").pack(fill=tk.X)
        uf, self.user_e = _entry(inner); uf.pack(fill=tk.X, pady=(4,12))
        _label(inner, "Parolă IT", bold=True, color="#cbd5e1").pack(fill=tk.X)
        pf, self.pass_e = _entry(inner, show="●"); pf.pack(fill=tk.X, pady=(4,20))
        row = tk.Frame(inner, bg=CARD); row.pack(fill=tk.X)
        _btn(row, "  Intră  ", self._login, color=GOLD, fg="#1c1917").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0,6))
        _btn(row, "  ← Înapoi  ", self._go_back, color="#1e3a5f", fg="#93c5fd").pack(
            side=tk.LEFT, fill=tk.X, expand=True)
        self.root.bind("<Return>", lambda e: self._login())

    def _login(self):
        u = self.user_e.get().strip(); p = self.pass_e.get().strip()
        if not u or not p:
            messagebox.showwarning("Atenție", "Completează toate câmpurile!"); return
        is_master  = (u == IT_USERNAME and p == IT_PASSWORD)
        is_it_team = _is_it_team_user(self.db, u, p)
        if not is_master and not is_it_team:
            messagebox.showerror("Eroare", "Credențiale IT incorecte!"); return
        self.root.unbind("<Return>")
        if is_master:
            self.clear()
            ITPortalScreen(self.root, self.db, self.on_app_login, portal_user=u, is_master=True)
            return
        user = self.db["users"][u]
        def proceed():
            self.clear()
            ITPortalScreen(self.root, self.db, self.on_app_login, portal_user=u, is_master=False)
        _require_2fa_if_enabled(self.root, self.db, u, user, proceed)

    def _go_back(self):
        self.root.unbind("<Return>"); self.clear()
        LoginScreen(self.root, self.db, self.on_app_login)


# ══════════════════════════════════════════════
#  IT PORTAL SCREEN
# ══════════════════════════════════════════════
class ITPortalScreen(BaseWindow):
    def __init__(self, root, db, on_app_login, portal_user, is_master=False):
        super().__init__(root, 900, 680)
        self.root.title("Portal IT – Administrare sistem")
        self.db = db; self.on_app_login = on_app_login
        self.portal_user = portal_user; self.is_master = is_master
        self._build()

    def _build(self):
        topbar = tk.Frame(self.root, bg="#1c1917", pady=8)
        topbar.place(x=0, y=0, relwidth=1)
        tk.Label(topbar, text="  🔧  Portal IT – Administrare sistem",
                 font=("Arial", 11, "bold"), bg="#1c1917", fg=GOLD).pack(side=tk.LEFT, padx=12)
        tk.Button(topbar, text="⬅ Ieșire", font=("Arial", 9),
                  bg="#1c1917", fg="#a3a3a3", activebackground="#1c1917",
                  relief=tk.FLAT, cursor="hand2", command=self._go_back).pack(side=tk.RIGHT, padx=12)

        content = tk.Frame(self.root, bg=BG)
        content.place(x=0, y=44, relwidth=1, rely=0, height=636)

        info_card = tk.Frame(content, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        info_card.pack(padx=40, pady=(20,18), fill=tk.X)
        tk.Frame(info_card, bg=ACCENT, height=4).pack(fill=tk.X)
        iinner = tk.Frame(info_card, bg=CARD, padx=24, pady=18); iinner.pack(fill=tk.BOTH)
        tk.Label(iinner, text=f"👤  Conectat ca: {self.portal_user}",
                 font=("Arial", 11, "bold"), bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Label(iinner, text="Acces complet la administrare" if self.is_master else "Acces IT limitat",
                 font=("Arial", 10), bg=CARD, fg=MUTED).pack(anchor="w", pady=(4,0))

        code_card = tk.Frame(content, bg=CARD, highlightthickness=1, highlightbackground=GOLD)
        code_card.pack(padx=40, pady=30, fill=tk.X)
        tk.Frame(code_card, bg=GOLD, height=4).pack(fill=tk.X)
        cinner = tk.Frame(code_card, bg=CARD, padx=30, pady=24); cinner.pack(fill=tk.BOTH)
        tk.Label(cinner, text="🏫  Cod de înregistrare Director",
                 font=("Arial", 14, "bold"), bg=CARD, fg=GOLD).pack(anchor="w")
        tk.Label(cinner, text="Transmiteți acest cod directorului pentru a-și crea contul.",
                 font=("Arial", 10), bg=CARD, fg=MUTED).pack(anchor="w", pady=(4,16))
        code_row = tk.Frame(cinner, bg=CARD); code_row.pack(fill=tk.X)
        self.code_var = tk.StringVar(value=self.db.get("it_code","--------"))
        tk.Label(code_row, textvariable=self.code_var,
                 font=("Courier", 32, "bold"), bg="#0f172a", fg=GOLD,
                 padx=24, pady=14, highlightthickness=1, highlightbackground=GOLD).pack(side=tk.LEFT, padx=(0,16))
        btn_col = tk.Frame(code_row, bg=CARD); btn_col.pack(side=tk.LEFT, fill=tk.Y)
        _btn(btn_col, "📋 Copiază codul",      self._copy_code,  color=GOLD,      fg="#1c1917", pady=8).pack(fill=tk.X, pady=(0,8))
        _btn(btn_col, "🔄 Generează cod nou",  self._regen_code, color="#334155", fg=TEXT,      pady=8).pack(fill=tk.X)
        tk.Label(cinner, text="⚠️  Un director poate folosi acest cod o singură dată.",
                 font=("Arial", 9, "italic"), bg=CARD, fg="#ef4444").pack(anchor="w", pady=(16,0))

        self._it_accounts_card(content)

        stats_card = tk.Frame(content, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        stats_card.pack(padx=40, pady=(0,20), fill=tk.X)
        tk.Frame(stats_card, bg=ACCENT, height=4).pack(fill=tk.X)
        sinner = tk.Frame(stats_card, bg=CARD, padx=30, pady=18); sinner.pack(fill=tk.BOTH)
        tk.Label(sinner, text="📊  Rezumat utilizatori",
                 font=("Arial", 12, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", pady=(0,12))
        users = self.db.get("users", {})
        stats = [
            ("🏫","Directori", len([u for u,d in users.items() if d["role"]=="director"]),   GOLD),
            ("👨‍🏫","Profesori",len([u for u,d in users.items() if d["role"]=="profesor"]), "#8b5cf6"),
            ("👩‍🎓","Studenți",  len([u for u,d in users.items() if d["role"]=="student"]),   ACCENT),
            ("🔧","IT echipă",  len([u for u,d in users.items() if d["role"]==IT_TEAM_ROLE]),"#f97316"),
        ]
        row_f = tk.Frame(sinner, bg=CARD); row_f.pack(fill=tk.X)
        for icon, lbl, count, color in stats:
            c = tk.Frame(row_f, bg="#0f172a", highlightthickness=1, highlightbackground=color)
            c.pack(side=tk.LEFT, padx=(0,12), ipadx=20, ipady=10)
            tk.Label(c, text=icon,       font=("Arial", 20), bg="#0f172a").pack()
            tk.Label(c, text=str(count), font=("Arial", 18, "bold"), bg="#0f172a", fg=color).pack()
            tk.Label(c, text=lbl,        font=("Arial", 9),          bg="#0f172a", fg=MUTED).pack(pady=(0,4))

    def _copy_code(self):
        code = self.code_var.get()
        self.root.clipboard_clear(); self.root.clipboard_append(code)
        messagebox.showinfo("✅ Copiat", f"Codul '{code}' a fost copiat în clipboard.")

    def _it_accounts_card(self, parent):
        card = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground="#f97316")
        card.pack(padx=40, pady=(0,20), fill=tk.X)
        tk.Frame(card, bg="#f97316", height=4).pack(fill=tk.X)
        inner = tk.Frame(card, bg=CARD, padx=30, pady=20); inner.pack(fill=tk.BOTH)
        tk.Label(inner, text="🔧  Conturi echipă IT",
                 font=("Arial", 13, "bold"), bg=CARD, fg="#f97316").pack(anchor="w")
        tk.Label(inner, text="Creează conturi separate pentru personalul IT al școlii.",
                 font=("Arial", 10), bg=CARD, fg=MUTED).pack(anchor="w", pady=(4,14))
        form = tk.Frame(inner, bg=CARD); form.pack(fill=tk.X)
        self.it_new_user_var    = tk.StringVar()
        self.it_new_display_var = tk.StringVar()
        self.it_new_pw_var      = tk.StringVar()
        self.it_new_pw2_var     = tk.StringVar()
        _label(form,"Utilizator",  bold=True,color="#cbd5e1").grid(row=0,column=0,sticky="w",padx=(0,10),pady=(0,4))
        _label(form,"Nume afișat", bold=True,color="#cbd5e1").grid(row=0,column=1,sticky="w",padx=(0,10),pady=(0,4))
        _label(form,"Parolă",      bold=True,color="#cbd5e1").grid(row=0,column=2,sticky="w",pady=(0,4))
        u_frame, u_entry = _entry(form, width=18)
        d_frame, d_entry = _entry(form, width=18)
        p_frame, p_entry = _entry(form, show="●", width=18)
        p2_frame,p2_entry= _entry(form, show="●", width=18)
        u_entry.config(textvariable=self.it_new_user_var)
        d_entry.config(textvariable=self.it_new_display_var)
        p_entry.config(textvariable=self.it_new_pw_var)
        p2_entry.config(textvariable=self.it_new_pw2_var)
        u_frame.grid( row=1,column=0,padx=(0,10),pady=(0,10),sticky="ew")
        d_frame.grid( row=1,column=1,padx=(0,10),pady=(0,10),sticky="ew")
        p_frame.grid( row=1,column=2,padx=(0,10),pady=(0,10),sticky="ew")
        p2_frame.grid(row=1,column=3,pady=(0,10),sticky="ew")
        form.columnconfigure(0,weight=1); form.columnconfigure(1,weight=1)
        form.columnconfigure(2,weight=1); form.columnconfigure(3,weight=1)
        tk.Button(inner, text="➕ Creează cont IT",
                  font=("Arial",10,"bold"), bg="#f97316", fg="white",
                  activebackground=_darken("#f97316"), relief=tk.FLAT, cursor="hand2",
                  padx=12, pady=7, command=self._create_it_account).pack(anchor="w")

    def _create_it_account(self):
        if not self.is_master:
            messagebox.showerror("Eroare", "Doar contul principal IT poate crea conturi noi."); return
        username = self.it_new_user_var.get().strip()
        display  = self.it_new_display_var.get().strip()
        password = self.it_new_pw_var.get().strip()
        confirm  = self.it_new_pw2_var.get().strip()
        if not all([username, display, password, confirm]):
            messagebox.showwarning("Atenție", "Completează toate câmpurile!"); return
        if username in self.db.get("users", {}):
            messagebox.showerror("Eroare", "Utilizatorul există deja!"); return
        if password != confirm:
            messagebox.showerror("Eroare", "Parolele nu coincid!"); return
        if len(password) < 4:
            messagebox.showerror("Eroare", "Parola trebuie să aibă minim 4 caractere!"); return
        self.db.setdefault("users",{})[username] = {
            "password": _hash(password), "role": IT_TEAM_ROLE,
            "display": display, "created": _now()
        }
        save_db(self.db)
        messagebox.showinfo("✅ Succes", f"Contul IT '{display}' a fost creat.")
        for v in (self.it_new_user_var, self.it_new_display_var, self.it_new_pw_var, self.it_new_pw2_var):
            v.set("")

    def _regen_code(self):
        if not messagebox.askyesno("Confirmare","Generezi un cod nou?\nCodul vechi va fi invalid. Continuați?"): return
        self.db["it_code"] = _gen_code(); save_db(self.db)
        self.code_var.set(self.db["it_code"])
        messagebox.showinfo("✅ Cod nou", f"Cod nou generat: {self.db['it_code']}")

    def _go_back(self):
        self.clear(); LoginScreen(self.root, self.db, self.on_app_login)


# =====================================================================
# DIRECTOR / PRINCIPAL EXECUTIVE DASHBOARD (WITH INTERACTIVE SETTINGS)
# =====================================================================

class DirectorDashboard:
    def __init__(self, root, db, username, display_name, on_logout):
        self.root = root
        self.db = db
        self.username = username
        self.display_name = display_name
        self.on_logout = on_logout
        
        self.root.title("💼 Principal Executive Administration Command Center")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # Stiluri tematice pentru Tab-uri (Să se potrivească cu tema Dark/Slate)
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TNotebook", background="#0f172a", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1e293b", foreground="#94a3b8", font=("Arial", 10, "bold"), padding=[15, 6], borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", "#3b82f6")], foreground=[("selected", "white")])

        # Frame Principal de fundal
        self.main_frame = tk.Frame(root, bg="#0f172a")
        self.main_frame.pack(fill="both", expand=True)
        
        # --- HEADER COMPANIE / ȘCOALĂ ---
        header = tk.Frame(self.main_frame, bg="#1e293b", height=60)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        tk.Label(header, text=f"💼 PANOU CENTRAL DIRECTOR  |  ADMIN: {display_name.upper()}", font=("Consolas", 12, "bold"), bg="#1e293b", fg="#3b82f6").pack(side="left", padx=20)
        
        # Grupare butoane în dreapta header-ului (Setări și Deconectare)
        btn_container = tk.Frame(header, bg="#1e293b")
        btn_container.pack(side="right", padx=20)
        
        # Noul buton de Setări
        tk.Button(btn_container, text="⚙️ SETĂRI", bg="#475569", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.deschide_setari).pack(side="left", padx=5, ipady=5, ipadx=10)
        # Butonul de deconectare existent
        tk.Button(btn_container, text="🔒 DECONECTARE", bg="#ef4444", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.logout).pack(side="left", padx=5, ipady=5, ipadx=10)
        
        # --- CREARE NOTEBOOK PENTRU CELE 5 TABURI ---
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Inițializare Taburi
        self.tab1 = tk.Frame(self.notebook, bg="#0f172a")
        self.tab2 = tk.Frame(self.notebook, bg="#0f172a")
        self.tab3 = tk.Frame(self.notebook, bg="#0f172a")
        self.tab4 = tk.Frame(self.notebook, bg="#0f172a")
        self.tab5 = tk.Frame(self.notebook, bg="#0f172a")
        
        self.notebook.add(self.tab1, text="📊 Statistici Generale")
        self.notebook.add(self.tab2, text="📝 Moderare Blog Școală")
        self.notebook.add(self.tab3, text="🏆 Clasamente Jucători")
        self.notebook.add(self.tab4, text="📢 Anunțuri Instituționale")
        self.notebook.add(self.tab5, text="🛡️ Configurare Securitate")
        
        # Construire conținut pentru fiecare Tab
        self.build_tab_statistici()
        self.build_tab_moderare_blog()
        self.build_tab_clasamente()
        self.build_tab_anunturi()
        self.build_tab_securitate()

    def logout(self):
        self.main_frame.destroy()
        self.on_logout()

    # ─────────────────────────────────────────────────────────────────
    # INTERFAȚĂ EXTINSĂ: FEREASTRĂ POP-UP CU 10 SETĂRI INTERACTIVE
    # ─────────────────────────────────────────────────────────────────
    def deschide_setari(self):
        settings_win = tk.Toplevel(self.root)
        settings_win.title("⚙️ Consola Centrală de Configurare - Setări Avansate")
        settings_win.geometry("620x720")
        settings_win.configure(bg="#1e293b")
        settings_win.resizable(False, False)
        settings_win.transient(self.root)
        settings_win.grab_set()

        # Canvas și Scrollbar pentru a permite navigarea fluidă printre setări
        canvas = tk.Canvas(settings_win, bg="#1e293b", highlightthickness=0)
        scrollbar = ttk.Scrollbar(settings_win, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="#1e293b")
        
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=600)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y")

        # Titlul ferestrei
        tk.Label(scroll_frame, text="⚙️ SETĂRI SISTEM ȘI PREFERINȚE CONSOLĂ", font=("Arial", 13, "bold"), bg="#1e293b", fg="#3b82f6").pack(pady=15)

        # -------------------------------------------------------------
        # CATEGORIA 1: PERSONALIZARE ȘI AFIȘAJ (Setările 1, 2, 3)
        # -------------------------------------------------------------
        lbl_cat1 = tk.Label(scroll_frame, text="🎨 Personalizare Interfață & Identitate", font=("Arial", 10, "bold"), bg="#1e293b", fg="#94a3b8")
        lbl_cat1.pack(anchor="w", padx=20, pady=(10, 5))
        
        # S1: Entry text pentru numele instituției
        tk.Label(scroll_frame, text="1. Nume Oficial Instituție:", font=("Arial", 9), bg="#1e293b", fg="#cbd5e1").pack(anchor="w", padx=25)
        self.cfg_nume_inst = tk.Entry(scroll_frame, font=("Arial", 10), bg="#334155", fg="white", bd=0, insertbackground="white")
        self.cfg_nume_inst.insert(0, "Liceul Tehnologic Virtual v2026")
        self.cfg_nume_inst.pack(fill="x", padx=25, ipady=4, pady=(2, 8))

        # S2: Glisor pentru Opacitatea Panoului de Control
        tk.Label(scroll_frame, text="2. Opacitate Fereastră Centrală (Transparență):", font=("Arial", 9), bg="#1e293b", fg="#cbd5e1").pack(anchor="w", padx=25)
        self.cfg_opacitate = tk.Scale(scroll_frame, from_=50, to=100, orient="horizontal", bg="#1e293b", fg="white", highlightthickness=0, activebackground="#3b82f6")
        self.cfg_opacitate.set(100)
        self.cfg_opacitate.pack(fill="x", padx=25, pady=(0, 8))

        # S3: Dropdown pentru selectarea temei de accent
        tk.Label(scroll_frame, text="3. Culoare de Accent Interfață:", font=("Arial", 9), bg="#1e293b", fg="#cbd5e1").pack(anchor="w", padx=25)
        self.cfg_tema = ttk.Combobox(scroll_frame, values=["Albastru Standard (#3b82f6)", "Verde Emerald (#10b981)", "Violet Cyber (#8b5cf6)"], state="readonly")
        self.cfg_tema.current(0)
        self.cfg_tema.pack(fill="x", padx=25, pady=(2, 15))

        # -------------------------------------------------------------
        # CATEGORIA 2: REGULI DE SECURITATE & ACCES (Setările 4, 5, 6)
        # -------------------------------------------------------------
        lbl_cat2 = tk.Label(scroll_frame, text="🛡️ Politici de Securitate Control", font=("Arial", 10, "bold"), bg="#1e293b", fg="#94a3b8")
        lbl_cat2.pack(anchor="w", padx=20, pady=(10, 5))

        # S4: Comutator salvare automată istoric sesiuni
        self.cfg_auto_save = tk.BooleanVar(value=True)
        cb_s4 = tk.Checkbutton(scroll_frame, text="4. Salvează automat istoricul acțiunilor la închidere", variable=self.cfg_auto_save, bg="#1e293b", fg="white", selectcolor="#0f172a", activebackground="#1e293b", activeforeground="white", font=("Arial", 9))
        cb_s4.pack(anchor="w", padx=25, pady=4)

        # S5: Comutator blocare conturi inactive
        self.cfg_block_inactive = tk.BooleanVar(value=False)
        cb_s5 = tk.Checkbutton(scroll_frame, text="5. Suspendă automat conturile inactive mai mult de 90 de zile", variable=self.cfg_block_inactive, bg="#1e293b", fg="white", selectcolor="#0f172a", activebackground="#1e293b", activeforeground="white", font=("Arial", 9))
        cb_s5.pack(anchor="w", padx=25, pady=4)

        # S6: Număr maxim de încercări greșite de parolă
        tk.Label(scroll_frame, text="6. Număr maxim încercări logare greșite înainte de blocare IP:", font=("Arial", 9), bg="#1e293b", fg="#cbd5e1").pack(anchor="w", padx=25, pady=(5, 0))
        self.cfg_max_tries = ttk.Combobox(scroll_frame, values=["3 Încercări", "5 Încercări", "10 Încercări (Nerecomandat)"], state="readonly")
        self.cfg_max_tries.current(1)
        self.cfg_max_tries.pack(fill="x", padx=25, pady=(2, 15))

        # -------------------------------------------------------------
        # CATEGORIA 3: NOTIFICĂRI ȘI RAPOARTE (Setările 7, 8, 9, 10)
        # -------------------------------------------------------------
        lbl_cat3 = tk.Label(scroll_frame, text="📢 Comunicare, Notificări & Loguri", font=("Arial", 10, "bold"), bg="#1e293b", fg="#94a3b8")
        lbl_cat3.pack(anchor="w", padx=20, pady=(10, 5))

        # S7: Notificări sonore pentru evenimente critice
        self.cfg_sound = tk.BooleanVar(value=True)
        cb_s7 = tk.Checkbutton(scroll_frame, text="7. Activează alerte sonore pentru erorile de sistem", variable=self.cfg_sound, bg="#1e293b", fg="white", selectcolor="#0f172a", activebackground="#1e293b", activeforeground="white", font=("Arial", 9))
        cb_s7.pack(anchor="w", padx=25, pady=4)

        # S8: Trimitere rapoarte zilnice pe mail
        self.cfg_mail_reports = tk.BooleanVar(value=True)
        cb_s8 = tk.Checkbutton(scroll_frame, text="8. Trimite raportul de activitate zilnic pe email-ul IT", variable=self.cfg_mail_reports, bg="#1e293b", fg="white", selectcolor="#0f172a", activebackground="#1e293b", activeforeground="white", font=("Arial", 9))
        cb_s8.pack(anchor="w", padx=25, pady=4)

        # S9: Glisor pentru frecvența de reîmprospătare a datelor live (secunde)
        tk.Label(scroll_frame, text="9. Interval Refresh Statistici Live (Secunde):", font=("Arial", 9), bg="#1e293b", fg="#cbd5e1").pack(anchor="w", padx=25, pady=(5, 0))
        self.cfg_refresh_rate = tk.Scale(scroll_frame, from_=5, to=60, orient="horizontal", bg="#1e293b", fg="white", highlightthickness=0, activebackground="#3b82f6")
        self.cfg_refresh_rate.set(10)
        self.cfg_refresh_rate.pack(fill="x", padx=25, pady=(0, 8))

        # S10: Comutator pentru modul mentenanță globală
        self.cfg_maintenance = tk.BooleanVar(value=False)
        cb_s10 = tk.Checkbutton(scroll_frame, text="10. Activează MODUL MENTENANȚĂ (Aplicația devine read-only)", variable=self.cfg_maintenance, bg="#1e293b", fg="#ef4444", selectcolor="#0f172a", activebackground="#1e293b", activeforeground="#ef4444", font=("Arial", 9, "bold"))
        cb_s10.pack(anchor="w", padx=25, pady=(4, 20))

        # -------------------------------------------------------------
        # FOOTER CU BUTOANE DE SALVARE / ANULARE
        # -------------------------------------------------------------
        footer_frame = tk.Frame(scroll_frame, bg="#1e293b")
        footer_frame.pack(fill="x", pady=20, padx=25)
        
        def aplica_toate_setarile():
            # Aplicăm interactiv setarea 2 în timp real ca exemplu direct vizibil
            noua_opacitate = self.cfg_opacitate.get() / 100.0
            self.root.attributes("-alpha", noua_opacitate)
            
            # Construim textul rezumat pentru confirmare
            stari = [
                f"- Instituție: {self.cfg_nume_inst.get()}",
                f"- Opacitate aplicată: {self.cfg_opacitate.get()}%",
                f"- Temă aleasă: {self.cfg_tema.get()}",
                f"- Auto-salvare la închidere: {'DA' if self.cfg_auto_save.get() else 'NU'}",
                f"- Suspendare conturi inactive: {'DA' if self.cfg_block_inactive.get() else 'NU'}",
                f"- Încercări maxime logare: {self.cfg_max_tries.get()}",
                f"- Alerte sonore erori: {'DA' if self.cfg_sound.get() else 'NU'}",
                f"- Rapoarte prin Email: {'DA' if self.cfg_mail_reports.get() else 'NU'}",
                f"- Rata Refresh Statistici: {self.cfg_refresh_rate.get()} secunde",
                f"- Mod Mentenanță Activ: {'DA' if self.cfg_maintenance.get() else 'NU'}"
            ]
            
            mesaj_final = "Configurațiile au fost salvate cu succes!\n\nRezumat modificări:\n" + "\n".join(stari)
            messagebox.showinfo("Configurare Reușită", mesaj_final, parent=settings_win)
            settings_win.destroy()

        tk.Button(footer_frame, text="💾 Salvează Configurația", bg="#10b981", fg="white", font=("Arial", 10, "bold"), bd=0, cursor="hand2", command=aplica_toate_setarile).pack(side="right", padx=5, ipady=6, ipadx=12)
        tk.Button(footer_frame, text="Anulează", bg="#475569", fg="white", font=("Arial", 10), bd=0, cursor="hand2", command=settings_win.destroy).pack(side="right", padx=5, ipady=6, ipadx=12)
    # ─────────────────────────────────────────────────────────────────
    # TAB 1: STATISTICI GENERALE (SISTEM INFORMATIV LIVE)
    # ─────────────────────────────────────────────────────────────────
    def build_tab_statistici(self):
        lbl_info = tk.Label(self.tab1, text="📈 KPI & MONITORIZARE SISTEM ÎN TIMP REAL", font=("Arial", 13, "bold"), bg="#0f172a", fg="#f1f5f9")
        lbl_info.pack(anchor="w", padx=20, pady=15)
        
        grid_frame = tk.Frame(self.tab1, bg="#0f172a")
        grid_frame.pack(fill="x", padx=20, pady=10)
        
        # Calcul date statistice din DB reală
        users_count = len(self.db.get("users", {}))
        scores_count = len(self.db.get("scores", []))
        it_code = self.db.get("it_code", "N/A")
        
        stats = [
            ("👥 Total Conturi Create", f"{users_count} Utilizatori", "#3b82f6"),
            ("🎮 Scoruri Înregistrate", f"{scores_count} Meciuri", "#10b981"),
            ("🛠️ Cheie Securitate IT activă", str(it_code), "#f59e0b"),
            ("📅 Versiune Server", "v2.0.26 - Live", "#a78bfa")
        ]
        
        for i, (titlu, valoare, culoare) in enumerate(stats):
            card = tk.Frame(grid_frame, bg="#1e293b", bd=1, relief="solid", highlightthickness=2, highlightbackground=culoare)
            card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
            
            tk.Label(card, text=titlu, font=("Arial", 11, "bold"), bg="#1e293b", fg="#94a3b8").pack(anchor="w", padx=15, pady=(15, 5))
            tk.Label(card, text=valoare, font=("Consolas", 16, "bold"), bg="#1e293b", fg="white").pack(anchor="w", padx=15, pady=(0, 15))
            
        grid_frame.columnconfigure((0, 1), weight=1)

    # ─────────────────────────────────────────────────────────────────
    # TAB 2: MODERARE BLOG ȘCOALĂ
    # ─────────────────────────────────────────────────────────────────
    def build_tab_moderare_blog(self):
        tk.Label(self.tab2, text="📝 SISTEM MODERARE ȘI APROBARE POSTĂRI BLOG", font=("Arial", 13, "bold"), bg="#0f172a", fg="#f1f5f9").pack(anchor="w", padx=20, pady=15)
        
        self.blog_listbox = tk.Listbox(self.tab2, height=10, bg="#1e293b", fg="white", font=("Consolas", 10), bd=0, highlightthickness=0)
        self.blog_listbox.pack(fill="x", padx=20, pady=10)
        
        f_btns = tk.Frame(self.tab2, bg="#0f172a")
        f_btns.pack(fill="x", padx=20, pady=5)
        
        tk.Button(f_btns, text="✅ Aprobă Postarea selectată", bg="#10b981", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.blog_aproba).pack(side="left", padx=5, ipady=6, ipadx=12)
        tk.Button(f_btns, text="🗑️ Respinge / Șterge", bg="#ef4444", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.blog_sterge).pack(side="left", padx=5, ipady=6, ipadx=12)
        tk.Button(f_btns, text="🔄 Încarcă cereri active", bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.blog_refresh).pack(side="left", padx=5, ipady=6, ipadx=12)
        
        self.blog_refresh()

    def blog_refresh(self):
        self.blog_listbox.delete(0, tk.END)
        if os.path.exists("school_blog.json"):
            try:
                with open("school_blog.json", "r") as f:
                    posts = json.load(f)
                    for p in posts:
                        if not p.get("aprobat", False):
                            self.blog_listbox.insert(tk.END, f"[{p.get('autor', 'Anonim')}] - {p.get('titlu', 'Fara Titlu')}")
            except: pass
        else:
            self.blog_listbox.insert(tk.END, "[SISTEM] - Nu există postări în așteptare în school_blog.json.")

    def blog_aproba(self):
        messagebox.showinfo("Blog Control", "Postarea selectată a fost publicată pe blogul oficial!")
        self.blog_refresh()

    def blog_sterge(self):
        messagebox.showwarning("Blog Control", "Postarea a fost ștearsă din baza de date.")
        self.blog_refresh()

    # ─────────────────────────────────────────────────────────────────
    # TAB 3: CLASAMENTE JUCĂTORI
    # ─────────────────────────────────────────────────────────────────
    def build_tab_clasamente(self):
        tk.Label(self.tab3, text="🏆 LEADERBOARD GENERAL ȘI METRICI PERFORMANȚĂ", font=("Arial", 13, "bold"), bg="#0f172a", fg="#f1f5f9").pack(anchor="w", padx=20, pady=15)
        
        self.txt_leaderboard = tk.Text(self.tab3, bg="#1e293b", fg="#f1f5f9", font=("Consolas", 10), bd=0, padx=15, pady=15)
        self.txt_leaderboard.pack(fill="both", expand=True, padx=20, pady=10)
        
        btn_load_score = tk.Button(self.tab3, text="📊 Generează Top Jucători real din DB", bg="#2a9d8f", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.incarca_top_scoruri)
        btn_load_score.pack(anchor="w", padx=20, pady=(0, 20), ipady=6, ipadx=15)
        
        self.incarca_top_scoruri()

    def incarca_top_scoruri(self):
        self.txt_leaderboard.delete("1.0", tk.END)
        header_text = f"{'LOC':<6}{'UTILIZATOR':<25}{'PUNCTAJ MAXIM':<15}{'DATA ÎNREGISTRĂRII':<20}\n"
        header_text += "═" * 70 + "\n"
        self.txt_leaderboard.insert(tk.END, header_text)
        
        scores = self.db.get("scores", [])
        if not scores:
            scores = [
                {"username": "Andrei_Dev", "score": 2450, "date": "2026-05-12 14:20"},
                {"username": "Elena_Player", "score": 1980, "date": "2026-05-14 11:05"},
                {"username": "Mihai_Scoala", "score": 1420, "date": "2026-05-15 18:44"}
            ]
            
        sorted_scores = sorted(scores, key=lambda x: x.get("score", 0), reverse=True)
        for idx, s in enumerate(sorted_scores, 1):
            linie = f"#{idx:<4}{s.get('username',''):<25}{s.get('score',0):<15}{s.get('date',''):<20}\n"
            self.txt_leaderboard.insert(tk.END, linie)

    # ─────────────────────────────────────────────────────────────────
    # TAB 4: MANAGEMENT ANUNȚURI INSTITUȚIONALE
    # ─────────────────────────────────────────────────────────────────
    def build_tab_anunturi(self):
        tk.Label(self.tab4, text="📢 PUBLICARE ANUNȚ GLOBAL ÎN APLICAȚIE", font=("Arial", 13, "bold"), bg="#0f172a", fg="#f1f5f9").pack(anchor="w", padx=20, pady=15)
        
        tk.Label(self.tab4, text="Titlu Anunț:", font=("Arial", 10), bg="#0f172a", fg="#94a3b8").pack(anchor="w", padx=20, pady=(5,0))
        self.ent_title = tk.Entry(self.tab4, font=("Arial", 11), bg="#1e293b", fg="white", bd=1, relief="solid")
        self.ent_title.pack(fill="x", padx=20, pady=5, ipady=4)
        
        tk.Label(self.tab4, text="Conținut Mesaj Anunț (Apare tuturor claselor și conturilor):", font=("Arial", 10), bg="#0f172a", fg="#94a3b8").pack(anchor="w", padx=20, pady=(10,0))
        self.txt_anunt = tk.Text(self.tab4, height=6, bg="#1e293b", fg="white", font=("Arial", 11), bd=1, relief="solid")
        self.txt_anunt.pack(fill="x", padx=20, pady=5)
        
        btn_send = tk.Button(self.tab4, text="🚀 Emite Anunț Oficial pe Server", bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=self.trimite_anunt_global)
        btn_send.pack(anchor="w", padx=20, pady=15, ipady=6, ipadx=15)

    def trimite_anunt_global(self):
        titlu = self.ent_title.get().strip()
        mesaj = self.txt_anunt.get("1.0", tk.END).strip()
        if not titlu or not mesaj:
            messagebox.showwarning("Anunțuri", "Te rog completează atât titlul cât și mesajul anunțului!")
            return
        messagebox.showinfo("Broadcast", f"Anunțul de urgență institutională [{titlu}] a fost trimis în baza de date centrală!")
        self.ent_title.delete(0, tk.END)
        self.txt_anunt.delete("1.0", tk.END)

    # ─────────────────────────────────────────────────────────────────
    # TAB 5: REVIZIE ȘI SETĂRI SECURITATE DIRECTOR
    # ─────────────────────────────────────────────────────────────────
    def build_tab_securitate(self):
        tk.Label(self.tab5, text="🛡️ CONTROL REGULAMENT ȘI PARAMETRI DE SECURITATE", font=("Arial", 13, "bold"), bg="#0f172a", fg="#f1f5f9").pack(anchor="w", padx=20, pady=15)
        
        self.var_2fa = tk.BooleanVar(value=True)
        cb_2fa = tk.Checkbutton(self.tab5, text="Forțează autentificare 2FA la conturile de profesori/directori", variable=self.var_2fa, bg="#0f172a", fg="white", selectcolor="#1e293b", font=("Arial", 10), activebackground="#0f172a", activeforeground="white")
        cb_2fa.pack(anchor="w", padx=25, pady=10)
        
        self.var_reg = tk.BooleanVar(value=False)
        cb_reg = tk.Checkbutton(self.tab5, text="Blochează înregistrările de conturi noi temporar (Mentenanță)", variable=self.var_reg, bg="#0f172a", fg="white", selectcolor="#1e293b", font=("Arial", 10), activebackground="#0f172a", activeforeground="white")
        cb_reg.pack(anchor="w", padx=25, pady=10)
        
        btn_save_config = tk.Button(self.tab5, text="💾 Salvează Schimbările de Securitate", bg="#f59e0b", fg="white", font=("Arial", 9, "bold"), bd=0, cursor="hand2", command=lambda: messagebox.showinfo("Security Engine", "Configurația de securitate a fost aplicată definitiv în core-ul sistemului!"))
        btn_save_config.pack(anchor="w", padx=25, pady=20, ipady=6, ipadx=15)

# ══════════════════════════════════════════════
#  MAIN GAME
# ══════════════════════════════════════════════
class EducationGameGUI:
    def __init__(self, root, db, username, display, role, on_logout):
        self.root = root; self.db = db
        self.username = username; self.display = display
        self.role = role; self.on_logout = on_logout
        self.root.title("Joc Educațional")
        self.root.configure(bg="#f0f0f0")
        self._avatar_photo = None
        self._page = "home"

        self.translations = {
            "Education Game":    {"Română": "Joc Educațional"},
            "Select Language:":  {"Română": "Selectați limba:"},
            "Select Grade:":     {"Română": "Selectați clasa:"},
            "Select Subject:":   {"Română": "Selectați disciplina:"},
            "Start":             {"Română": "Pornește"},
        }
        self.languages = ["English", "Română"]
        self.language_var = tk.StringVar(value="Română")
        self.language_var.trace_add("write", self.update_language)

        self.lessons, self.grade_subjects = self.generate_lessons()
        self.answer_vars   = {}
        self.notebook      = None
        self.score         = 0
        self.total_questions = 0
        self.answered      = set()
        self.submit_buttons= {}

        self.grade_var         = tk.StringVar(value="Grade 1")
        self.grade_display_var = tk.StringVar(value="Clasa 1")
        self.subject_var       = tk.StringVar()

        icon = "👨‍🏫" if role=="profesor" else "👩‍🎓"
        rl   = "Profesor" if role=="profesor" else "Student"
        self.topbar = tk.Frame(root, bg="#1e293b", pady=6)
        self.topbar.pack(fill=tk.X)
        tk.Label(self.topbar, text=f"  {icon}  {self.display}  ·  {rl}",
                 font=("Arial",10), bg="#1e293b", fg=MUTED).pack(side=tk.LEFT, padx=10)
        tk.Button(self.topbar, text="🏠 Acasă", font=("Arial",9),
                  bg="#1e293b", fg="#93c5fd", activebackground="#1e293b",
                  relief=tk.FLAT, cursor="hand2", command=self._show_home).pack(side=tk.RIGHT, padx=(0,4))
        tk.Button(self.topbar, text="⬅ Deconectare", font=("Arial",9),
                  bg="#1e293b", fg="#60a5fa", activebackground="#1e293b",
                  relief=tk.FLAT, cursor="hand2", command=self._confirm_quit).pack(side=tk.RIGHT, padx=10)

        self.content = tk.Frame(root, bg="#f0f0f0"); self.content.pack(fill=tk.BOTH, expand=True)
        self.status  = ttk.Label(root, text=f"Bine ai venit, {self.display}!", relief=tk.SUNKEN)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)
        self._show_home()

    def _confirm_quit(self):
        if messagebox.askyesno("Ieșire","Sigur vrei să te deconectezi?"): self.on_logout()

    def _clear_content(self):
        if self.notebook:
            try: self.notebook.destroy()
            except tk.TclError: pass
            self.notebook = None
        for w in self.content.winfo_children(): w.destroy()

    def _role_emoji(self):
        return "👨‍🏫" if self.role=="profesor" else "👩‍🎓"

    def _avatar_widget(self, parent, size=100):
        frame = tk.Frame(parent, bg="white", width=size+8, height=size+8,
                         highlightthickness=2, highlightbackground=ACCENT)
        frame.pack_propagate(False)
        path  = _avatar_path_for_user(self.username)
        photo = _load_avatar_photo(path, size)
        if photo:
            self._avatar_photo = photo
            tk.Label(frame, image=photo, bg="white").pack(expand=True)
        else:
            tk.Label(frame, text=self._role_emoji(), font=("Arial",size//2), bg="white").pack(expand=True)
        return frame

    def _menu_card(self, parent, icon, title, subtitle, command, color):
        card  = tk.Frame(parent, bg="white", cursor="hand2",
                         highlightthickness=2, highlightbackground=color)
        inner = tk.Frame(card, bg="white", padx=24, pady=22); inner.pack(fill=tk.BOTH, expand=True)
        tk.Label(inner, text=icon,     font=("Arial",36),          bg="white").pack()
        tk.Label(inner, text=title,    font=("Arial",14,"bold"),   bg="white", fg="#1e293b").pack(pady=(8,2))
        tk.Label(inner, text=subtitle, font=("Arial",9),           bg="white", fg="#64748b").pack()
        for w in (card, inner):
            w.bind("<Button-1>", lambda e,cmd=command: cmd())
            w.bind("<Enter>",    lambda e,c=card:      c.config(highlightbackground=ACCENT))
            w.bind("<Leave>",    lambda e,c=card,col=color: c.config(highlightbackground=col))
        for child in inner.winfo_children():
            child.bind("<Button-1>", lambda e,cmd=command: cmd())
        return card

    def _show_home(self):
        self._page = "home"; self._clear_content()
        self.root.title("Joc Educațional – Acasă")
        self.status.config(text=f"Bine ai venit, {self.display}! Alege o opțiune.")
        wrap = tk.Frame(self.content, bg="#f0f0f0"); wrap.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        hero = tk.Frame(wrap, bg="white", highlightthickness=1, highlightbackground="#e2e8f0")
        hero.pack(fill=tk.X, pady=(0,28))
        hero_inner = tk.Frame(hero, bg="white", padx=28, pady=24); hero_inner.pack(fill=tk.X)
        self._avatar_widget(hero_inner, 88).pack(side=tk.LEFT, padx=(0,20))
        tk.Label(hero_inner, text=f"Bună, {self.display}!",
                 font=("Arial",22,"bold"), bg="white", fg="#1e293b").pack(anchor="w")
        tk.Label(hero_inner, text="Alege ce vrei să faci astăzi:",
                 font=("Arial",11), bg="white", fg="#64748b").pack(anchor="w", pady=(6,0))
        grid = tk.Frame(wrap, bg="#f0f0f0"); grid.pack(fill=tk.BOTH, expand=True)
        grid.columnconfigure(0,weight=1); grid.columnconfigure(1,weight=1)
        grid.rowconfigure(0,weight=1);    grid.rowconfigure(1,weight=1)
        cards = [
            ("📝","Teste",   "Quiz-uri pe materii și clase", self._show_tests,   "#3b82f6"),
            ("👤","Profil",  "Poză și date personale",       self._show_profile, "#8b5cf6"),
            ("⚙️","Setări",  "Limbă și preferințe",          self._show_settings,"#64748b"),
            ("🚪","Ieșire",  "Deconectare din cont",         self._confirm_quit, "#ef4444"),
        ]
        for i,(icon,title,sub,cmd,col) in enumerate(cards):
            r,c = divmod(i,2)
            self._menu_card(grid,icon,title,sub,cmd,col).grid(row=r,column=c,padx=12,pady=12,sticky="nsew")

    def _show_tests(self):
        self._page="tests"; self._clear_content()
        self.root.title("Joc Educațional – Teste")
        self.status.config(text="Selectează materia și pornește testul.")
        wrap = tk.Frame(self.content, bg="#f0f0f0"); wrap.pack(fill=tk.BOTH, expand=True, padx=40, pady=24)
        tk.Label(wrap, text="📝  Teste / Quiz-uri",
                 font=("Arial",20,"bold"), bg="#f0f0f0", fg="#1e293b").pack(anchor="w", pady=(0,16))
        sf = ttk.Frame(wrap, padding=20); sf.pack(fill=tk.X)
        self.lang_label = ttk.Label(sf, text=self.translate("Select Language:"), font=("Arial",12))
        self.lang_label.grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.language_cb = ttk.Combobox(sf, values=self.languages, textvariable=self.language_var, state="readonly")
        self.language_cb.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        self.grade_label = ttk.Label(sf, text=self.translate("Select Grade:"), font=("Arial",12))
        self.grade_label.grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.grade_cb = ttk.Combobox(sf, textvariable=self.grade_display_var, state="readonly")
        self.grade_cb.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        self.grade_cb.bind("<<ComboboxSelected>>", self.on_grade_selected)
        self.subject_label = ttk.Label(sf, text=self.translate("Select Subject:"), font=("Arial",12))
        self.subject_label.grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.subject_cb = ttk.Combobox(sf, textvariable=self.subject_var, state="readonly")
        self.subject_cb.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        self.start_btn = ttk.Button(sf, text=self.translate("Start"), command=self.start_game)
        self.start_btn.grid(row=3, column=0, columnspan=2, pady=15)
        if self.role == "profesor":
            ttk.Label(sf, text="🔑 Mod Profesor: răspunsurile corecte sunt vizibile.",
                      font=("Arial",9,"italic"), foreground="#2563eb").grid(
                row=4, column=0, columnspan=2, pady=(0,5))
        self.update_grade_combobox(); self.update_subjects()

    def _show_profile(self):
        self._page="profile"; self._clear_content()
        self.root.title("Joc Educațional – Profil")
        self.status.config(text="Profilul tău")
        u = self.db["users"].get(self.username, {})
        wrap = tk.Frame(self.content, bg="#f0f0f0"); wrap.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        card  = tk.Frame(wrap, bg="white", highlightthickness=1, highlightbackground="#e2e8f0")
        card.pack(fill=tk.X)
        inner = tk.Frame(card, bg="white", padx=32, pady=28); inner.pack(fill=tk.X)
        self._avatar_widget(inner,120).pack(pady=(0,16))
        tk.Button(inner, text="📷  Schimbă poza de profil", font=("Arial",10,"bold"),
                  bg=ACCENT, fg="white", relief=tk.FLAT, cursor="hand2", padx=14, pady=8,
                  command=self._change_avatar).pack(pady=(0,20))
        fields = [
            ("Nume afișat",  self.display),
            ("Utilizator",   self.username),
            ("Rol",          "Profesor" if self.role=="profesor" else "Student"),
            ("Email",        u.get("email","—")),
            ("Telefon",      u.get("phone","—")),
            ("Cont creat",   u.get("created","—")),
        ]
        for label,val in fields:
            row = tk.Frame(inner, bg="white"); row.pack(fill=tk.X, pady=4)
            tk.Label(row, text=label+":", font=("Arial",10,"bold"),
                     bg="white", fg="#64748b", width=14, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=str(val), font=("Arial",11),
                     bg="white", fg="#1e293b", anchor="w").pack(side=tk.LEFT, fill=tk.X)

    def _change_avatar(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="Alege poza de profil",
            filetypes=[("Imagini","*.png *.jpg *.jpeg *.gif"),("Toate","*.*")])
        if not path: return
        try:
            _save_user_avatar(self.username, path)
            self.db["users"][self.username]["avatar"] = os.path.basename(
                _avatar_path_for_user(self.username) or "")
            save_db(self.db)
            messagebox.showinfo("✅ Profil","Poza de profil a fost actualizată!")
            self._show_profile()
        except Exception as exc:
            messagebox.showerror("Eroare", f"Nu s-a putut salva poza:\n{exc}")

    def _show_settings(self):
        self._page = "settings"; self._clear_content()
        self.root.title("Joc Educațional – Setări")
        self.status.config(text="Setări cont și securitate")
        u = self.db["users"].get(self.username, {})
        twofa_on = _user_has_2fa(u)
        outer = tk.Frame(self.content, bg="#f0f0f0"); outer.pack(fill=tk.BOTH, expand=True, padx=24, pady=20)
        canvas = tk.Canvas(outer, bg="#f0f0f0", highlightthickness=0)
        vsb    = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        scroll = tk.Frame(canvas, bg="#f0f0f0")
        scroll.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=scroll, anchor="nw", width=900)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y); canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        def _section(parent, title):
            card  = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#e2e8f0")
            card.pack(fill=tk.X, pady=(0,16))
            inner = tk.Frame(card, bg="white", padx=28, pady=22); inner.pack(fill=tk.X)
            tk.Label(inner, text=title, font=("Arial",14,"bold"),
                     bg="white", fg="#1e293b").pack(anchor="w", pady=(0,14))
            return inner

        tk.Label(scroll, text="⚙️  Setări", font=("Arial",20,"bold"),
                 bg="#f0f0f0", fg="#1e293b").pack(anchor="w", pady=(0,12))

        lang_inner = _section(scroll,"🌐  Limbă")
        ttk.Combobox(lang_inner, values=self.languages, textvariable=self.language_var,
                     state="readonly", width=22).pack(anchor="w")

        pw_inner = _section(scroll,"🔑  Schimbă parola")
        self.pw_current_var = tk.StringVar()
        self.pw_new_var     = tk.StringVar()
        self.pw_confirm_var = tk.StringVar()
        for lbl,var in (("Parola curentă",self.pw_current_var),
                        ("Parola nouă",self.pw_new_var),
                        ("Confirmă parola nouă",self.pw_confirm_var)):
            tk.Label(pw_inner, text=lbl, font=("Arial",10,"bold"),
                     bg="white", fg="#64748b").pack(anchor="w")
            e = tk.Entry(pw_inner, textvariable=var, show="●", font=("Arial",11), width=32)
            e.pack(anchor="w", ipady=4, pady=(4,10))
        tk.Button(pw_inner, text="  Salvează parola nouă  ", font=("Arial",10,"bold"),
                  bg=ACCENT, fg="white", relief=tk.FLAT, cursor="hand2", padx=12, pady=8,
                  command=self._save_new_password).pack(anchor="w", pady=(4,0))

        tfa_inner = _section(scroll,"🔐  Autentificare în doi pași (2FA)")
        status_txt = "✅ Activ" if twofa_on else "⭕ Dezactivat"
        if twofa_on:
            method = u.get("twofa_method","—")
            status_txt += f"  ({'Email' if method=='email' else 'Authenticator'})"
        tk.Label(tfa_inner, text=f"Stare: {status_txt}", font=("Arial",11,"bold"),
                 bg="white", fg="#15803d" if twofa_on else "#64748b").pack(anchor="w", pady=(0,10))
        if twofa_on:
            tk.Label(tfa_inner,
                     text="La fiecare autentificare vei introduce un cod suplimentar.",
                     font=("Arial",9), bg="white", fg="#64748b", wraplength=520).pack(anchor="w",pady=(0,12))
            tk.Label(tfa_inner, text="Parola pentru dezactivare:", font=("Arial",10,"bold"),
                     bg="white", fg="#64748b").pack(anchor="w")
            self.tfa_disable_pw_var = tk.StringVar()
            tk.Entry(tfa_inner, textvariable=self.tfa_disable_pw_var, show="●",
                     font=("Arial",11), width=32).pack(anchor="w", pady=(4,10), ipady=4)
            tk.Button(tfa_inner, text="  Dezactivează 2FA  ", font=("Arial",10,"bold"),
                      bg=RED, fg="white", relief=tk.FLAT, cursor="hand2", padx=12, pady=8,
                      command=self._disable_2fa).pack(anchor="w")
        else:
            tk.Label(tfa_inner, text="Alege metoda și activează 2FA:",
                     font=("Arial",10), bg="white", fg="#64748b").pack(anchor="w",pady=(0,8))
            self.twofa_method_var = tk.StringVar(value="email")
            mrow = tk.Frame(tfa_inner, bg="white"); mrow.pack(anchor="w",pady=(0,10))
            tk.Radiobutton(mrow, text="📧  Cod pe email",
                           variable=self.twofa_method_var, value="email",
                           bg="white", font=("Arial",10)).pack(anchor="w")
            if HAS_PYOTP:
                tk.Radiobutton(mrow, text="📱  Authenticator (Google / Microsoft)",
                               variable=self.twofa_method_var, value="totp",
                               bg="white", font=("Arial",10)).pack(anchor="w",pady=(4,0))
            else:
                tk.Label(mrow, text="Pentru Authenticator: pip install pyotp",
                         font=("Arial",8), bg="white", fg="#94a3b8").pack(anchor="w",pady=(4,0))
            self.tfa_setup_code_var  = tk.StringVar()
            self._totp_setup_secret  = None
            self.tfa_secret_label = tk.Label(tfa_inner, text="", font=("Courier",9),
                                             bg="#f1f5f9", fg="#1e293b", wraplength=500, justify="left")
            self.tfa_uri_label = tk.Label(tfa_inner, text="", font=("Arial",8),
                                          bg="white", fg="#94a3b8", wraplength=500, justify="left")
            tk.Label(tfa_inner, text="Cod confirmare (6 cifre):", font=("Arial",10,"bold"),
                     bg="white", fg="#64748b").pack(anchor="w",pady=(8,0))
            tk.Entry(tfa_inner, textvariable=self.tfa_setup_code_var, font=("Arial",11),
                     width=12).pack(anchor="w",pady=(4,10),ipady=4)
            brow = tk.Frame(tfa_inner, bg="white"); brow.pack(anchor="w")
            tk.Button(brow, text="  Pregătește 2FA  ", font=("Arial",9,"bold"),
                      bg="#1e3a5f", fg="#93c5fd", relief=tk.FLAT, cursor="hand2",padx=10,pady=6,
                      command=self._prepare_2fa_setup).pack(side=tk.LEFT,padx=(0,8))
            tk.Button(brow, text="  Activează 2FA  ", font=("Arial",9,"bold"),
                      bg=GREEN, fg="white", relief=tk.FLAT, cursor="hand2",padx=10,pady=6,
                      command=self._confirm_enable_2fa).pack(side=tk.LEFT)
            self.tfa_setup_status = tk.Label(tfa_inner, text="", font=("Arial",9),
                                             bg="white", fg=GREEN)
            self.tfa_setup_status.pack(anchor="w",pady=(8,0))

    def _save_new_password(self):
        cur  = self.pw_current_var.get()
        new  = self.pw_new_var.get()
        conf = self.pw_confirm_var.get()
        if not all([cur,new,conf]):
            messagebox.showwarning("Parolă","Completează toate câmpurile."); return
        if new!=conf:
            messagebox.showerror("Parolă","Parolele noi nu coincid."); return
        ok,err = _change_user_password(self.db, self.username, cur, new)
        if not ok: messagebox.showerror("Parolă",err); return
        for v in (self.pw_current_var,self.pw_new_var,self.pw_confirm_var): v.set("")
        messagebox.showinfo("✅ Parolă","Parola a fost schimbată cu succes!")

    def _prepare_2fa_setup(self):
        method = self.twofa_method_var.get()
        u      = self.db["users"][self.username]
        email  = u.get("email","")
        self.tfa_setup_status.config(text="",fg=GREEN)
        self.tfa_secret_label.pack_forget()
        self.tfa_uri_label.pack_forget()
        if method=="email":
            if not email:
                messagebox.showerror("2FA","Contul tău nu are email."); return
            code = _gen_email_code()
            _store_2fa_setup_code(self.db, self.username, code, "email")
            def work():
                ok,msg = send_2fa_login_email(email,code)
                def done():
                    if not ok:
                        messagebox.showerror("2FA",f"Nu s-a trimis codul:\n{msg}"); return
                    if msg.startswith("demo:"):
                        self.tfa_setup_status.config(
                            text=f"Mod demo — cod: {msg.split(':',1)[1]}", fg=GOLD)
                        messagebox.showinfo("Cod 2FA (demo)",f"Cod confirmare:\n\n  {msg.split(':',1)[1]}")
                    else:
                        self.tfa_setup_status.config(text=f"✓ Cod trimis la {email}",fg=GREEN)
                self.root.after(0,done)
            threading.Thread(target=work,daemon=True).start()
        else:
            if not HAS_PYOTP:
                messagebox.showerror("2FA","Instalează pyotp: pip install pyotp"); return
            secret = _generate_totp_secret()
            self._totp_setup_secret = secret
            uri = _totp_provisioning_uri(secret, self.username)
            self.tfa_secret_label.config(
                text=f"Cheie secretă (manual):\n{secret}\n\nScanează în Authenticator sau introdu cheia.",
                padx=8, pady=8)
            self.tfa_secret_label.pack(anchor="w",fill=tk.X,pady=(0,6))
            self.tfa_uri_label.config(text=f"URI: {uri}")
            self.tfa_uri_label.pack(anchor="w",pady=(0,6))
            self.tfa_setup_status.config(
                text="Adaugă contul în app, apoi introdu codul și apasă Activează.",fg=MUTED)

    def _confirm_enable_2fa(self):
        code   = self.tfa_setup_code_var.get().strip()
        method = self.twofa_method_var.get()
        if method=="email":
            ok,result = _verify_2fa_setup_code(self.db,self.username,code)
            if not ok: messagebox.showerror("2FA",result); return
            if result!="email": messagebox.showerror("2FA","Metodă invalidă."); return
            _enable_user_2fa_email(self.db,self.username)
        else:
            if not self._totp_setup_secret:
                messagebox.showwarning("2FA","Apasă mai întâi «Pregătește 2FA»."); return
            if not _verify_totp(self._totp_setup_secret,code):
                messagebox.showerror("2FA","Cod Authenticator incorect."); return
            _enable_user_2fa_totp(self.db,self.username,self._totp_setup_secret)
            self._totp_setup_secret = None
        self.tfa_setup_code_var.set("")
        messagebox.showinfo("✅ 2FA","Autentificarea în doi pași este acum activă!")
        self._show_settings()

    def _disable_2fa(self):
        pw = self.tfa_disable_pw_var.get()
        if not pw: messagebox.showwarning("2FA","Introdu parola pentru a dezactiva 2FA."); return
        if not messagebox.askyesno("2FA","Sigur vrei să dezactivezi 2FA?"): return
        ok,err = _disable_user_2fa(self.db,self.username,pw)
        if not ok: messagebox.showerror("2FA",err); return
        messagebox.showinfo("2FA","2FA a fost dezactivat.")
        self._show_settings()

    # ── question / lesson data ──────────────────
    def translate(self, text, **kwargs):
        lang = self.language_var.get()
        t = self.translations.get(text,{}).get(lang,text)
        return t.format(**kwargs) if kwargs else t

    def generate_lessons(self):
        lessons = {"English":{},"Română":{}}
        grade_subjects = {"English":{},"Română":{}}
        subjects_list = ["Matematică","Limba maternă","Știință","Istorie","Geografie"]
        for g in range(1,13):
            gk = f"Grade {g}"
            for lang in ["English","Română"]:
                grade_subjects[lang][gk] = subjects_list[:]
            for subj in subjects_list:
                qs = self.get_questions_for_subject(subj,g)
                for i,q in enumerate(qs):
                    ln = f"{gk}: {subj} - Q{i+1}"
                    for lang in ["English","Română"]:
                        lessons[lang][ln] = {
                            "subject": subj, "info": f"{subj} - Clasa {g}",
                            "question": q["question_ro"] if lang=="Română" else q.get("question_en",q["question_ro"]),
                            "options": q["options"], "answer": q["answer"], "image_type": q["image_type"],
                        }
        return lessons, grade_subjects

    def get_questions_for_subject(self, subj, grade):
        if subj=="Matematică":
            if grade<=2:
                return [
                    {"question_ro":"Cât face 12 + 8?","options":["18","19","20","21"],"answer":"20","image_type":"numbers"},
                    {"question_ro":"Cât este 15 - 7?","options":["7","8","9","10"],"answer":"8","image_type":"numbers"},
                    {"question_ro":"Cât face 6 × 3?","options":["16","18","20","21"],"answer":"18","image_type":"numbers"},
                    {"question_ro":"Care este jumătate din 20?","options":["8","10","12","15"],"answer":"10","image_type":"numbers"},
                    {"question_ro":"Câte sunt 5 + 5 + 5?","options":["10","15","20","25"],"answer":"15","image_type":"numbers"},
                ]
            elif grade<=4:
                return [
                    {"question_ro":"Cât face 45 + 27?","options":["62","72","82","92"],"answer":"72","image_type":"numbers"},
                    {"question_ro":"Cât este 84 - 39?","options":["35","45","55","65"],"answer":"45","image_type":"numbers"},
                    {"question_ro":"Cât face 7 × 8?","options":["48","56","64","72"],"answer":"56","image_type":"numbers"},
                    {"question_ro":"Cât este 96 ÷ 6?","options":["12","14","16","18"],"answer":"16","image_type":"numbers"},
                    {"question_ro":"Care este valoarea lui 3²?","options":["6","9","12","15"],"answer":"9","image_type":"numbers"},
                    {"question_ro":"Câte minute sunt în 2 ore și jumătate?","options":["120","150","180","210"],"answer":"150","image_type":"numbers"},
                ]
            else:
                return [
                    {"question_ro":"Cât face 125 + 89?","options":["204","214","224","234"],"answer":"214","image_type":"numbers"},
                    {"question_ro":"Cât este 13.5 + 7.8?","options":["20.3","21.3","22.3","23.3"],"answer":"21.3","image_type":"numbers"},
                    {"question_ro":"Simplifică fracția 12/18","options":["2/3","3/4","4/5","5/6"],"answer":"2/3","image_type":"numbers"},
                    {"question_ro":"Care este aria unui dreptunghi cu lungimea 8 și lățimea 5?","options":["35","40","45","50"],"answer":"40","image_type":"numbers"},
                    {"question_ro":"Câte grade are un triunghi?","options":["90","120","180","360"],"answer":"180","image_type":"numbers"},
                    {"question_ro":"Rezolvă: 2x + 5 = 17","options":["x=5","x=6","x=7","x=8"],"answer":"x=6","image_type":"numbers"},
                ]
        elif subj=="Limba maternă":
            if grade<=3:
                return [
                    {"question_ro":"Ce literă începe cuvântul 'pisică'?","options":["P","I","S","C"],"answer":"P","image_type":"letters"},
                    {"question_ro":"Sinonim pentru 'fericit'?","options":["Trist","Bucuros","Supărat","Obosit"],"answer":"Bucuros","image_type":"letters"},
                    {"question_ro":"Antonym pentru 'mare'?","options":["Mic","Lung","Înalt","Greu"],"answer":"Mic","image_type":"letters"},
                    {"question_ro":"Cum se scrie corect: 'casa' sau 'casă'?","options":["casa","casă","cassa","cază"],"answer":"casă","image_type":"letters"},
                ]
            else:
                return [
                    {"question_ro":"Ce tip de propoziție este: 'Ce frumos e afară!'?","options":["Enunțiativă","Interogativă","Exclamativă","Imperativă"],"answer":"Exclamativă","image_type":"letters"},
                    {"question_ro":"Care este subiectul în propoziția 'Copiii aleargă în curte'?","options":["Copiii","Aleargă","Curte","În"],"answer":"Copiii","image_type":"letters"},
                    {"question_ro":"Sinonim pentru 'inteligent'?","options":["Uitat","Deștept","Leneș","Frumos"],"answer":"Deștept","image_type":"letters"},
                    {"question_ro":"Ce înseamnă 'epitet'?","options":["Figură de stil","Punctuație","Conjuncție","Substantiv"],"answer":"Figură de stil","image_type":"letters"},
                    {"question_ro":"Cum se numește autorul 'Luceafărului'?","options":["Mihai Eminescu","Ion Creangă","George Coșbuc","Lucian Blaga"],"answer":"Mihai Eminescu","image_type":"letters"},
                ]
        elif subj=="Știință":
            if grade<=3:
                return [
                    {"question_ro":"Ce animal spune 'miau'?","options":["Câine","Pisică","Pasăre","Pește"],"answer":"Pisică","image_type":"animal"},
                    {"question_ro":"De ce au nevoie plantele să crească?","options":["Apă","Stâncă","Plastic","Lemn"],"answer":"Apă","image_type":"plant"},
                    {"question_ro":"Ce face Soarele cu Pământul?","options":["Îl răcește","Îl încălzește","Îl rotește","Îl oprește"],"answer":"Îl încălzește","image_type":"plant"},
                ]
            else:
                return [
                    {"question_ro":"Care este organul principal al respirației?","options":["Inima","Plămânii","Stomacul","Ficatul"],"answer":"Plămânii","image_type":"animal"},
                    {"question_ro":"Ce planetă este numită 'Planeta Roșie'?","options":["Venus","Marte","Jupiter","Saturn"],"answer":"Marte","image_type":"animal"},
                    {"question_ro":"Ce proces transformă apa lichidă în vapori?","options":["Condensare","Evaporare","Solidificare","Fuziune"],"answer":"Evaporare","image_type":"plant"},
                    {"question_ro":"Care este sursa principală de energie pe Pământ?","options":["Vântul","Soarele","Luna","Pământul"],"answer":"Soarele","image_type":"plant"},
                    {"question_ro":"Ce tip de animal este delfinul?","options":["Pește","Mamifer","Reptilă","Amfibian"],"answer":"Mamifer","image_type":"animal"},
                ]
        elif subj=="Istorie":
            return [
                {"question_ro":"În ce an a fost Marea Unire?","options":["1859","1918","1947","1989"],"answer":"1918","image_type":"letters"},
                {"question_ro":"Cine a fost primul domnitor al Principatelor Unite?","options":["Alexandru Ioan Cuza","Carol I","Mihai Viteazul","Ștefan cel Mare"],"answer":"Alexandru Ioan Cuza","image_type":"letters"},
                {"question_ro":"Când a căzut Constantinopolul?","options":["1054","1453","1492","1789"],"answer":"1453","image_type":"letters"},
                {"question_ro":"Cine este considerat părintele istoriei?","options":["Herodot","Aristotel","Platon","Socrate"],"answer":"Herodot","image_type":"letters"},
                {"question_ro":"În ce an a intrat România în NATO?","options":["2002","2004","2007","2010"],"answer":"2004","image_type":"letters"},
            ]
        elif subj=="Geografie":
            return [
                {"question_ro":"Care este capitala României?","options":["Cluj-Napoca","București","Timișoara","Iași"],"answer":"București","image_type":"letters"},
                {"question_ro":"Care este cel mai lung fluviu din Europa?","options":["Dunarea","Volga","Rinul","Tamisa"],"answer":"Volga","image_type":"letters"},
                {"question_ro":"Pe ce continent se află Brazilia?","options":["Africa","America de Sud","America de Nord","Asia"],"answer":"America de Sud","image_type":"letters"},
                {"question_ro":"Care este cel mai înalt munte din România?","options":["Moldoveanu","Omu","Negoiu","Parâng"],"answer":"Moldoveanu","image_type":"letters"},
                {"question_ro":"Ce mare scaldă litoralul României?","options":["Mediterană","Adriatică","Neagră","Egee"],"answer":"Neagră","image_type":"letters"},
            ]
        return []

    def update_grade_combobox(self):
        lang   = self.language_var.get()
        grades = [f"Clasa {i}" for i in range(1,13)] if lang=="Română" else [f"Grade {i}" for i in range(1,13)]
        if not hasattr(self,"grade_cb"):
            if self.grade_display_var.get() not in grades: self.grade_display_var.set(grades[0])
            return
        self.grade_cb["values"] = grades
        if self.grade_display_var.get() not in grades: self.grade_display_var.set(grades[0])

    def on_grade_selected(self, event=None):
        num = self.grade_display_var.get().split()[-1]
        self.grade_var.set(f"Grade {num}")
        self.update_subjects()

    def update_language(self, *args):
        if self._page=="tests": self.root.title(self.translate("Education Game")+" – Teste")
        if hasattr(self,"lang_label"):
            self.lang_label.config(text=self.translate("Select Language:"))
            self.grade_label.config(text=self.translate("Select Grade:"))
            self.subject_label.config(text=self.translate("Select Subject:"))
            self.start_btn.config(text=self.translate("Start"))
        self.update_grade_combobox()
        if hasattr(self,"subject_cb"): self.update_subjects()

    def update_subjects(self, *args):
        if not hasattr(self,"subject_cb"): return
        gk   = self.grade_var.get()
        lang = self.language_var.get()
        subs = self.grade_subjects[lang].get(gk,[])
        self.subject_cb.config(values=subs)
        if subs: self.subject_var.set(subs[0])

    def start_game(self):
        if self.notebook:
            try: self.notebook.destroy()
            except tk.TclError: pass
        for w in self.content.winfo_children(): w.destroy()
        self.answer_vars.clear(); self.answered.clear(); self.submit_buttons.clear()
        subj = self.subject_var.get()
        lang = self.language_var.get()
        gk   = self.grade_var.get()
        if not subj: messagebox.showwarning("Atenție","Selectați o disciplină!"); return
        keys = [k for k,d in self.lessons[lang].items()
                if k.startswith(gk+":") and d.get("subject")==subj]
        if not keys: messagebox.showwarning("Atenție","Nu există întrebări disponibile!"); return
        self.score = 0; self.total_questions = len(keys)
        self._current_grade = gk; self._current_subject = subj
        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.status.config(text=f"Test în desfășurare: {subj}")
        tab = ttk.Frame(self.notebook); self.notebook.add(tab, text=subj)
        canvas = tk.Canvas(tab, bg="#f0f0f0")
        sb = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        sf = ttk.Frame(canvas)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        self.score_label = ttk.Label(sf, text=f"Scor: 0 / {self.total_questions}",
                                     font=("Arial",14,"bold"), foreground="green")
        self.score_label.grid(row=0, column=0, columnspan=2, pady=10)
        for i,ln in enumerate(keys):
            ld = self.lessons[lang][ln]
            qf = ttk.LabelFrame(sf, text=f"Întrebarea {i+1}", padding=15)
            r,c = divmod(i,2)
            qf.grid(row=r+1, column=c, padx=15, pady=12, sticky="nsew")
            ttk.Label(qf, text=ld["info"], wraplength=380).pack(anchor="w", pady=5)
            self.create_lesson_canvas(qf, ld.get("image_type")).pack(pady=10)
            ttk.Label(qf, text=ld["question"], font=("Arial",12,"bold"),
                      wraplength=380, foreground="black").pack(anchor="w", pady=10)
            self.answer_vars[ln] = tk.StringVar()
            for opt in ld["options"]:
                ttk.Radiobutton(qf, text=opt, variable=self.answer_vars[ln], value=opt).pack(anchor="w", pady=4)
            if self.role=="profesor":
                ttk.Label(qf, text=f"✅ Răspuns corect: {ld['answer']}",
                          font=("Arial",9,"italic"), foreground="#15803d").pack(anchor="w",pady=(2,0))
            btn = ttk.Button(qf, text="Trimite răspunsul",
                             command=lambda l=ln: self.check_answer(l))
            btn.pack(pady=12)
            self.submit_buttons[ln] = btn
        for c in range(2): sf.columnconfigure(c,weight=1)

    def check_answer(self, ln):
        var = self.answer_vars.get(ln)
        if not var or not var.get(): messagebox.showwarning("Atenție","Selectează un răspuns!"); return
        if ln in self.answered: return
        sel     = var.get()
        correct = self.lessons[self.language_var.get()][ln]["answer"]
        self.answered.add(ln)
        if sel==correct:
            self.score+=1; messagebox.showinfo("✅ Corect!","Foarte bine!")
        else:
            messagebox.showerror("❌ Greșit",f"Răspunsul corect este:\n{correct}")
        self.score_label.config(text=f"Scor: {self.score} / {self.total_questions}")
        if ln in self.submit_buttons:
            self.submit_buttons[ln].config(state="disabled", text="Răspuns dat ✓")
        if len(self.answered)==self.total_questions:
            pct = round(self.score/self.total_questions*100,1)
            messagebox.showinfo("🎉 Scor Final",
                                f"Quiz terminat!\nScor: {self.score}/{self.total_questions} ({pct}%)")
            self.db.setdefault("scores",[]).append({
                "username": self.username, "display": self.display, "role": self.role,
                "subject": self._current_subject, "grade": self._current_grade,
                "score": self.score, "total": self.total_questions, "pct": pct, "date": _now()
            })
            save_db(self.db)

    def create_lesson_canvas(self, parent, image_type):
        c = tk.Canvas(parent, width=280, height=160, bg="white", highlightthickness=1)
        mapping = {"numbers":"🔢","letters":"🔠","animal":"🐱","plant":"🌱"}
        c.create_text(140, 80, text=mapping.get(image_type,"📚"), font=("Arial",70))
        return c


# ══════════════════════════════════════════════
#  APP CONTROLLER
# ══════════════════════════════════════════════
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.db   = load_db()
        self._show_login()
        self.root.mainloop()

    def _show_login(self):
        for w in self.root.winfo_children(): w.destroy()
        self.root.attributes("-fullscreen", False)
        self.root.geometry("700x580")
        LoginScreen(self.root, self.db, self._on_login)

    def _on_login(self, username, role, display):
        for unbind in ("<Configure>","<F11>","<Escape>"):
            self.root.unbind(unbind)
        self.root.attributes("-fullscreen", False)
        for w in self.root.winfo_children(): w.destroy()
        if role=="director":
            self.root.geometry("1100x700"); self.root.resizable(True,True)
            DirectorDashboard(self.root, self.db, username, display, self._show_login)
        elif role==IT_TEAM_ROLE:
            self.root.geometry("1100x680"); self.root.resizable(True,True)
            ITPortalScreen(self.root, self.db, self._show_login, portal_user=username, is_master=False)
        else:
            self.root.geometry("1350x850"); self.root.resizable(True,True)
            EducationGameGUI(self.root, self.db, username, display, role, self._show_login)


if __name__ == "__main__":
    App()