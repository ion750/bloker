import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import winreg
import subprocess
import sys
import ctypes
from pathlib import Path

# Verifică și cere automat drepturi de Administrator
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    if not is_admin():
        # Re-lansează aplicația cu drepturi de Administrator
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, 
                "runas", 
                sys.executable,  # Folosește executabilul curent (.exe)
                " ".join(sys.argv), 
                None, 
                1
            )
        except:
            pass
        sys.exit()

# Apelează funcția la pornire
run_as_admin()

# Culori Dark Mode personalizate
COLORS = {
    'bg_main': '#4e3b4d',           # Fundal principal - violet închis
    'bg_sidebar': '#524354',        # Fundal meniu lateral - violet-roz
    'accent': '#436F74',            # Accent - verde-albastru/teal
    'input_bg': '#2d2d2f',          # Fundal input - gri închis
    'text_primary': '#a09aa2',      # Text principal - gri deschis
    'text_white': '#ffffff',        # Text alb
    'hover': '#5a737a'              # Hover pentru butoane
}

class BlockerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Blocker")
        self.root.geometry("1200x700")
        self.root.configure(bg=COLORS['bg_main'])
        
        # Datele aplicației
        self.blocked_sites = []
        self.blocked_apps = []
        self.load_data()
        
        # Starea meniului (deschis/închis)
        self.menu_open = True
        
        # Crearea interfeței
        self.create_ui()
        
    def create_ui(self):
        # Container principal
        self.main_container = tk.Frame(self.root, bg=COLORS['bg_main'])
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Meniu lateral (20% lățime)
        self.create_sidebar(self.main_container)
        
        # Zona principală (80% lățime)
        self.create_main_area(self.main_container)
        
    def toggle_menu(self):
        """Deschide/închide meniul lateral"""
        if self.menu_open:
            # Închide meniul - doar iconițe centrate
            self.sidebar.config(width=70)
            self.logo_label.pack_forget()
            self.toggle_btn.config(text="☰")
            for btn in self.menu_buttons:
                btn.config(text=btn.original_icon, padx=0, anchor="center")
            self.menu_open = False
        else:
            # Deschide meniul - text complet aliniat stânga
            self.sidebar.config(width=240)
            self.logo_label.pack(side=tk.LEFT, padx=20, pady=15)
            self.toggle_btn.config(text="◀")
            for btn in self.menu_buttons:
                btn.config(text=btn.original_text, padx=20, anchor="w")
            self.menu_open = True
        
    def create_sidebar(self, parent):
        self.sidebar = tk.Frame(parent, bg=COLORS['bg_sidebar'], width=240)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        # Header cu logo și buton collapse
        header = tk.Frame(self.sidebar, bg=COLORS['accent'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        self.logo_label = tk.Label(header, text="Blocker", font=("Arial", 18, "bold"),
                             bg=COLORS['accent'], fg=COLORS['text_white'])
        self.logo_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        # Buton toggle meniu
        self.toggle_btn = tk.Button(header, text="◀", font=("Arial", 14, "bold"),
                                    bg=COLORS['accent'], fg=COLORS['text_white'],
                                    relief=tk.FLAT, cursor="hand2",
                                    command=self.toggle_menu)
        self.toggle_btn.pack(side=tk.RIGHT, padx=10)
        
        # Meniu de navigare
        nav_frame = tk.Frame(self.sidebar, bg=COLORS['bg_sidebar'])
        nav_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # Butoane meniu
        self.menu_buttons = []
        self.menu_buttons.append(self.create_menu_button(nav_frame, "📊 Dashboard", "📊", self.show_dashboard, active=True))
        self.menu_buttons.append(self.create_menu_button(nav_frame, "💻 Aplicații", "💻", self.show_apps))
        self.menu_buttons.append(self.create_menu_button(nav_frame, "📜 Istoric", "📜", self.show_history))
        self.menu_buttons.append(self.create_menu_button(nav_frame, "⏰ Programare", "⏰", self.show_schedule))
        self.menu_buttons.append(self.create_menu_button(nav_frame, "⚙️ Setări", "⚙️", self.show_settings))
        
    def create_menu_button(self, parent, text, icon, command, active=False):
        bg_color = COLORS['bg_sidebar'] if not active else COLORS['bg_sidebar']
        
        btn = tk.Button(parent, text=text, font=("Arial", 11),
                       bg=bg_color, fg=COLORS['text_primary'],
                       activebackground=COLORS['hover'],
                       activeforeground=COLORS['text_white'],
                       relief=tk.FLAT, cursor="hand2",
                       anchor="w", padx=20, pady=15,
                       command=command)
        btn.pack(fill=tk.X, padx=5, pady=3)
        
        # Salvează textul și iconița originală
        btn.original_text = text
        btn.original_icon = icon
        
        # Hover effects
        btn.bind("<Enter>", lambda e: btn.config(bg=COLORS['hover']))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
        
        return btn
        
    def create_main_area(self, parent):
        self.main_area = tk.Frame(parent, bg=COLORS['bg_main'])
        self.main_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Afișare dashboard implicit
        self.show_dashboard()
        
    def clear_main_area(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()
            
    def show_dashboard(self):
        self.clear_main_area()
        
        # Container central pentru elementele de acțiune
        center_frame = tk.Frame(self.main_area, bg=COLORS['bg_main'])
        center_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Titlu
        title = tk.Label(center_frame, text="Blochează Site-uri Web", 
                        font=("Arial", 24, "bold"),
                        bg=COLORS['bg_main'], fg=COLORS['text_white'])
        title.pack(pady=(0, 40))
        
        # Input pentru URL
        input_frame = tk.Frame(center_frame, bg=COLORS['input_bg'], height=50)
        input_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.url_entry = tk.Entry(input_frame, font=("Arial", 14),
                                  bg=COLORS['input_bg'], fg=COLORS['text_white'],
                                  insertbackground=COLORS['text_white'],
                                  relief=tk.FLAT, bd=10)
        self.url_entry.pack(fill=tk.BOTH, expand=True)
        self.url_entry.insert(0, "Introdu URL-ul site-ului...")
        self.url_entry.bind("<FocusIn>", self.clear_placeholder)
        self.url_entry.bind("<FocusOut>", self.restore_placeholder)
        
        # Container pentru butoane
        button_frame = tk.Frame(center_frame, bg=COLORS['bg_main'])
        button_frame.pack(pady=30)
        
        # Buton Block
        block_btn = tk.Button(button_frame, text="Blochează", 
                             font=("Arial", 14, "bold"),
                             bg=COLORS['text_primary'], fg=COLORS['bg_main'],
                             activebackground=COLORS['hover'],
                             activeforeground=COLORS['text_white'],
                             relief=tk.FLAT, cursor="hand2",
                             padx=40, pady=15,
                             command=self.block_site)
        block_btn.pack(side=tk.LEFT, padx=15)
        
        # Buton Unblock
        unblock_btn = tk.Button(button_frame, text="Deblochează",
                               font=("Arial", 14, "bold"),
                               bg=COLORS['text_primary'], fg=COLORS['bg_main'],
                               activebackground=COLORS['hover'],
                               activeforeground=COLORS['text_white'],
                               relief=tk.FLAT, cursor="hand2",
                               padx=40, pady=15,
                               command=self.unblock_site)
        unblock_btn.pack(side=tk.LEFT, padx=15)
        
        # Lista site-urilor blocate
        list_frame = tk.Frame(center_frame, bg=COLORS['bg_main'])
        list_frame.pack(pady=30, fill=tk.BOTH)
        
        list_label = tk.Label(list_frame, text="Site-uri Blocate:", 
                             font=("Arial", 12, "bold"),
                             bg=COLORS['bg_main'], fg=COLORS['text_primary'])
        list_label.pack(anchor="w")
        
        # Listbox pentru site-uri blocate
        self.sites_listbox = tk.Listbox(list_frame, font=("Arial", 11),
                                       bg=COLORS['input_bg'], fg=COLORS['text_white'],
                                       selectbackground=COLORS['accent'],
                                       relief=tk.FLAT, bd=5, height=8, width=60)
        self.sites_listbox.pack(pady=10)
        
        self.refresh_sites_list()
        
    def show_apps(self):
        self.clear_main_area()
        
        # Titlu
        title = tk.Label(self.main_area, text="Aplicații Instalate", 
                        font=("Arial", 24, "bold"),
                        bg=COLORS['bg_main'], fg=COLORS['text_white'])
        title.pack(pady=30)
        
        # Container cu scroll pentru aplicații
        canvas_frame = tk.Frame(self.main_area, bg=COLORS['bg_main'])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        canvas = tk.Canvas(canvas_frame, bg=COLORS['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['bg_main'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Activează scroll cu mouse wheel / touchpad
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Obținere aplicații instalate
        apps = self.get_installed_apps()
        
        # Afișare aplicații cu butoane
        for app_name, app_path in apps:
            self.create_app_row(scrollable_frame, app_name, app_path)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def create_app_row(self, parent, app_name, app_path):
        row = tk.Frame(parent, bg=COLORS['input_bg'], height=60)
        row.pack(fill=tk.X, pady=5, padx=10)
        
        # Nume aplicație
        name_label = tk.Label(row, text=app_name, font=("Arial", 12),
                             bg=COLORS['input_bg'], fg=COLORS['text_white'],
                             anchor="w")
        name_label.pack(side=tk.LEFT, padx=20, fill=tk.X, expand=True)
        
        # Verifică dacă aplicația este blocată
        is_blocked = app_path in self.blocked_apps
        
        if is_blocked:
            # Buton Deblochează
            btn = tk.Button(row, text="Deblochează", font=("Arial", 10, "bold"),
                           bg=COLORS['accent'], fg=COLORS['text_white'],
                           relief=tk.FLAT, cursor="hand2",
                           padx=20, pady=10,
                           command=lambda p=app_path: self.unblock_app(p))
            btn.pack(side=tk.RIGHT, padx=20, pady=10)
        else:
            # Buton Blochează
            btn = tk.Button(row, text="Blochează", font=("Arial", 10, "bold"),
                           bg=COLORS['text_primary'], fg=COLORS['bg_main'],
                           relief=tk.FLAT, cursor="hand2",
                           padx=20, pady=10,
                           command=lambda p=app_path: self.block_app(p))
            btn.pack(side=tk.RIGHT, padx=20, pady=10)
    
    def get_blocked_sites_from_firewall(self):
        """Citește site-urile blocate din Windows Firewall"""
        blocked_sites = []
        try:
            cmd = 'netsh advfirewall firewall show rule name=all'
            result = subprocess.run(cmd, shell=True, capture_output=True, 
                                  text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            
            lines = result.stdout.split('\n')
            current_rule = None
            
            for line in lines:
                if line.startswith('Rule Name:') and 'Blocker_Site_' in line:
                    # Extrage numele site-ului din numele regulii
                    rule_name = line.split('Blocker_Site_')[1].strip()
                    site_name = rule_name.replace('_', '.')
                    if site_name not in blocked_sites:
                        blocked_sites.append(site_name)
        except:
            pass
        return blocked_sites
    
    def get_blocked_sites_from_hosts(self):
        """Citește site-urile blocate din fișierul hosts"""
        blocked_sites = []
        try:
            hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
            with open(hosts_path, 'r') as file:
                lines = file.readlines()
                
            for line in lines:
                line = line.strip()
                # Ignoră comentariile și liniile goale
                if line and not line.startswith('#'):
                    parts = line.split()
                    if len(parts) >= 2 and parts[0] == '127.0.0.1':
                        domain = parts[1]
                        # Ignoră localhost
                        if domain not in ['localhost'] and domain not in blocked_sites:
                            blocked_sites.append(domain)
        except:
            pass
        return blocked_sites
    
    def get_blocked_apps_from_firewall(self):
        """Citește aplicațiile blocate din Windows Firewall"""
        blocked_apps = []
        try:
            cmd = 'netsh advfirewall firewall show rule name=all'
            result = subprocess.run(cmd, shell=True, capture_output=True, 
                                  text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            
            lines = result.stdout.split('\n')
            current_rule = None
            current_program = None
            
            for line in lines:
                if line.startswith('Rule Name:') and 'Blocker_' in line and 'Blocker_Site_' not in line:
                    current_rule = line.split(':')[1].strip()
                elif line.startswith('Program:') and current_rule:
                    program = line.split('Program:')[1].strip()
                    if program and program not in blocked_apps:
                        blocked_apps.append(program)
                    current_rule = None
        except:
            pass
        return blocked_apps
    
    def show_history(self):
        self.clear_main_area()
        
        # Titlu
        title = tk.Label(self.main_area, text="Istoric - Site-uri și Aplicații Blocate", 
                        font=("Arial", 24, "bold"),
                        bg=COLORS['bg_main'], fg=COLORS['text_white'])
        title.pack(pady=30)
        
        # Container principal
        content_frame = tk.Frame(self.main_area, bg=COLORS['bg_main'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        # Secțiunea Site-uri Firewall
        firewall_sites_label = tk.Label(content_frame, text="🔥 Site-uri blocate în Firewall:", 
                                        font=("Arial", 16, "bold"),
                                        bg=COLORS['bg_main'], fg=COLORS['accent'])
        firewall_sites_label.pack(anchor="w", pady=(0, 10))
        
        firewall_sites = self.get_blocked_sites_from_firewall()
        if firewall_sites:
            firewall_list = tk.Listbox(content_frame, font=("Arial", 11),
                                      bg=COLORS['input_bg'], fg=COLORS['text_white'],
                                      selectbackground=COLORS['accent'],
                                      relief=tk.FLAT, bd=5, height=6)
            firewall_list.pack(fill=tk.X, pady=(0, 20))
            for site in firewall_sites:
                firewall_list.insert(tk.END, f"  🔒 {site}")
        else:
            no_sites = tk.Label(content_frame, text="  Nu există site-uri blocate în Firewall", 
                               font=("Arial", 11), bg=COLORS['bg_main'], fg=COLORS['text_primary'])
            no_sites.pack(anchor="w", pady=(0, 20))
        
        # Secțiunea Site-uri Hosts
        hosts_sites_label = tk.Label(content_frame, text="📄 Site-uri blocate în Hosts:", 
                                     font=("Arial", 16, "bold"),
                                     bg=COLORS['bg_main'], fg=COLORS['accent'])
        hosts_sites_label.pack(anchor="w", pady=(0, 10))
        
        hosts_sites = self.get_blocked_sites_from_hosts()
        if hosts_sites:
            hosts_list = tk.Listbox(content_frame, font=("Arial", 11),
                                   bg=COLORS['input_bg'], fg=COLORS['text_white'],
                                   selectbackground=COLORS['accent'],
                                   relief=tk.FLAT, bd=5, height=6)
            hosts_list.pack(fill=tk.X, pady=(0, 20))
            for site in hosts_sites:
                hosts_list.insert(tk.END, f"  🚫 {site}")
        else:
            no_hosts = tk.Label(content_frame, text="  Nu există site-uri blocate în Hosts", 
                               font=("Arial", 11), bg=COLORS['bg_main'], fg=COLORS['text_primary'])
            no_hosts.pack(anchor="w", pady=(0, 20))
        
        # Secțiunea Aplicații Firewall
        apps_label = tk.Label(content_frame, text="💻 Aplicații blocate în Firewall:", 
                             font=("Arial", 16, "bold"),
                             bg=COLORS['bg_main'], fg=COLORS['accent'])
        apps_label.pack(anchor="w", pady=(0, 10))
        
        blocked_apps = self.get_blocked_apps_from_firewall()
        if blocked_apps:
            apps_list = tk.Listbox(content_frame, font=("Arial", 10),
                                  bg=COLORS['input_bg'], fg=COLORS['text_white'],
                                  selectbackground=COLORS['accent'],
                                  relief=tk.FLAT, bd=5, height=8)
            apps_list.pack(fill=tk.X)
            for app in blocked_apps:
                app_name = os.path.basename(app)
                apps_list.insert(tk.END, f"  🔒 {app_name}")
        else:
            no_apps = tk.Label(content_frame, text="  Nu există aplicații blocate în Firewall", 
                              font=("Arial", 11), bg=COLORS['bg_main'], fg=COLORS['text_primary'])
            no_apps.pack(anchor="w")
        
    def show_schedule(self):
        self.clear_main_area()
        label = tk.Label(self.main_area, text="Programare - În curând", 
                        font=("Arial", 24),
                        bg=COLORS['bg_main'], fg=COLORS['text_primary'])
        label.pack(pady=100)
        
    def show_settings(self):
        self.clear_main_area()
        label = tk.Label(self.main_area, text="Setări - În curând", 
                        font=("Arial", 24),
                        bg=COLORS['bg_main'], fg=COLORS['text_primary'])
        label.pack(pady=100)
    
    def clear_placeholder(self, event):
        if self.url_entry.get() == "Introdu URL-ul site-ului...":
            self.url_entry.delete(0, tk.END)
            self.url_entry.config(fg=COLORS['text_white'])
    
    def restore_placeholder(self, event):
        if not self.url_entry.get():
            self.url_entry.insert(0, "Introdu URL-ul site-ului...")
            self.url_entry.config(fg=COLORS['text_primary'])
    
    def flush_dns(self):
        """Golește cache-ul DNS pentru aplicare imediată"""
        try:
            subprocess.run("ipconfig /flushdns", shell=True, check=True, 
                         capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        except:
            pass
    
    def get_all_ips_from_domain(self, domain):
        """Obține toate IP-urile posibile pentru un domeniu"""
        ips = set()
        try:
            import socket
            # IP-ul principal
            result = socket.getaddrinfo(domain, None)
            for item in result:
                ip = item[4][0]
                if ':' not in ip:  # Doar IPv4
                    ips.add(ip)
            
            # Încearcă și cu www
            if not domain.startswith('www.'):
                www_domain = f"www.{domain}"
                result_www = socket.getaddrinfo(www_domain, None)
                for item in result_www:
                    ip = item[4][0]
                    if ':' not in ip:
                        ips.add(ip)
        except:
            pass
        return list(ips)
    
    def block_domain_firewall(self, domain):
        """Blochează domeniul prin Windows Firewall - toate IP-urile"""
        try:
            # Obține toate IP-urile
            ips = self.get_all_ips_from_domain(domain)
            
            if ips:
                # Creează o singură regulă cu toate IP-urile
                ip_list = ",".join(ips)
                rule_name = f"Blocker_Site_{domain.replace('.', '_')}"
                
                # Șterge regula veche dacă există
                subprocess.run(f'netsh advfirewall firewall delete rule name="{rule_name}"', 
                             shell=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                
                # Adaugă regula nouă cu toate IP-urile
                cmd = f'netsh advfirewall firewall add rule name="{rule_name}" dir=out action=block remoteip={ip_list}'
                subprocess.run(cmd, shell=True, check=True, capture_output=True, 
                             creationflags=subprocess.CREATE_NO_WINDOW)
            
            # PLUS: Adaugă în hosts file pentru backup (unele apps citesc hosts)
            hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
            try:
                with open(hosts_path, 'r') as file:
                    content = file.read()
                
                if domain not in content:
                    with open(hosts_path, 'a') as file:
                        file.write(f"\n127.0.0.1 {domain}\n")
                        file.write(f"127.0.0.1 www.{domain}\n")
            except:
                pass
                
        except Exception as e:
            print(f"Eroare blocare: {e}")
    
    def unblock_domain_firewall(self, domain):
        """Deblochează domeniul din Windows Firewall"""
        try:
            rule_name = f"Blocker_Site_{domain.replace('.', '_')}"
            cmd = f'netsh advfirewall firewall delete rule name="{rule_name}"'
            subprocess.run(cmd, shell=True, capture_output=True, 
                         creationflags=subprocess.CREATE_NO_WINDOW)
            
            # Șterge și din hosts file
            hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
            try:
                with open(hosts_path, 'r') as file:
                    lines = file.readlines()
                
                with open(hosts_path, 'w') as file:
                    for line in lines:
                        if domain not in line:
                            file.write(line)
            except:
                pass
        except:
            pass
    
    def close_browsers(self):
        """Închide toate browser-ele pentru aplicare imediată"""
        browsers = ["chrome.exe", "firefox.exe", "msedge.exe", "opera.exe", "brave.exe", "iexplore.exe"]
        for browser in browsers:
            try:
                subprocess.run(f"taskkill /F /IM {browser}", shell=True, 
                             capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
            except:
                pass
    
    def block_site(self):
        url = self.url_entry.get().strip()
        
        if not url or url == "Introdu URL-ul site-ului...":
            messagebox.showwarning("Avertisment", "Te rog introdu un URL valid!")
            return
        
        # Curăță URL-ul
        url = url.replace("http://", "").replace("https://", "").replace("www.", "").split('/')[0]
        
        if url in self.blocked_sites:
            messagebox.showinfo("Info", "Site-ul este deja blocat!")
            return
        
        try:
            # Blochează prin Windows Firewall - instant, fără restart browser
            self.block_domain_firewall(url)
            
            # Golește cache-ul DNS pentru aplicare imediată
            self.flush_dns()
            
            self.blocked_sites.append(url)
            self.save_data()
            self.refresh_sites_list()
            self.url_entry.delete(0, tk.END)
            
        except PermissionError:
            messagebox.showerror("Eroare", "Rulează aplicația ca Administrator!")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la blocarea site-ului: {str(e)}")
    
    def unblock_site(self):
        url = self.url_entry.get().strip()
        
        if not url or url == "Introdu URL-ul site-ului...":
            messagebox.showwarning("Avertisment", "Te rog introdu un URL valid!")
            return
        
        url = url.replace("http://", "").replace("https://", "").replace("www.", "").split('/')[0]
        
        if url not in self.blocked_sites:
            messagebox.showinfo("Info", "Site-ul nu este blocat!")
            return
        
        try:
            # Deblochează din Windows Firewall - instant, fără restart browser
            self.unblock_domain_firewall(url)
            
            # Golește cache-ul DNS pentru aplicare imediată
            self.flush_dns()
            
            self.blocked_sites.remove(url)
            self.save_data()
            self.refresh_sites_list()
            self.url_entry.delete(0, tk.END)
            
        except PermissionError:
            messagebox.showerror("Eroare", "Rulează aplicația ca Administrator!")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la deblocarea site-ului: {str(e)}")
    
    def refresh_sites_list(self):
        self.sites_listbox.delete(0, tk.END)
        for site in self.blocked_sites:
            self.sites_listbox.insert(tk.END, f"  🚫 {site}")
    
    def get_installed_apps(self):
        apps = {}  # Folosim dict pentru a evita duplicate
        
        # 1. Caută în Registry (HKEY_LOCAL_MACHINE)
        registry_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
        ]
        
        for hkey, path in registry_paths:
            try:
                key = winreg.OpenKey(hkey, path)
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        subkey_name = winreg.EnumKey(key, i)
                        subkey = winreg.OpenKey(key, subkey_name)
                        try:
                            name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                            exe_path = None
                            
                            # Încearcă să găsească executabilul
                            try:
                                # Încearcă DisplayIcon (de obicei conține .exe)
                                icon = winreg.QueryValueEx(subkey, "DisplayIcon")[0]
                                if icon and ".exe" in icon.lower():
                                    exe_path = icon.split(',')[0].strip('"')
                            except:
                                pass
                            
                            if not exe_path:
                                try:
                                    # Încearcă InstallLocation + cautare .exe
                                    location = winreg.QueryValueEx(subkey, "InstallLocation")[0]
                                    if location and os.path.exists(location):
                                        # Caută primul .exe din folder
                                        for file in os.listdir(location):
                                            if file.endswith('.exe'):
                                                exe_path = os.path.join(location, file)
                                                break
                                except:
                                    pass
                            
                            if not exe_path:
                                try:
                                    # Încearcă UninstallString (poate conține path la .exe)
                                    uninstall = winreg.QueryValueEx(subkey, "UninstallString")[0]
                                    if uninstall and ".exe" in uninstall.lower():
                                        exe_path = uninstall.split('"')[1] if '"' in uninstall else uninstall.split()[0]
                                except:
                                    pass
                            
                            if exe_path and os.path.exists(exe_path) and name:
                                apps[name] = exe_path
                                
                        except:
                            pass
                        winreg.CloseKey(subkey)
                    except:
                        continue
                winreg.CloseKey(key)
            except:
                continue
        
        # 2. Caută în Program Files
        program_files_paths = [
            r"C:\Program Files",
            r"C:\Program Files (x86)"
        ]
        
        for pf_path in program_files_paths:
            if os.path.exists(pf_path):
                try:
                    for folder in os.listdir(pf_path):
                        folder_path = os.path.join(pf_path, folder)
                        if os.path.isdir(folder_path):
                            # Caută .exe în folder principal
                            try:
                                for file in os.listdir(folder_path):
                                    if file.endswith('.exe'):
                                        exe_path = os.path.join(folder_path, file)
                                        app_name = file.replace('.exe', '')
                                        if app_name not in apps:
                                            apps[app_name] = exe_path
                                        break
                            except:
                                pass
                except:
                    pass
        
        # 3. Caută aplicații comune în AppData
        appdata_path = os.path.expanduser(r"~\AppData\Local")
        if os.path.exists(appdata_path):
            try:
                for folder in os.listdir(appdata_path):
                    folder_path = os.path.join(appdata_path, folder)
                    if os.path.isdir(folder_path):
                        try:
                            for file in os.listdir(folder_path):
                                if file.endswith('.exe'):
                                    exe_path = os.path.join(folder_path, file)
                                    app_name = file.replace('.exe', '')
                                    if app_name not in apps and os.path.getsize(exe_path) > 100000:  # Doar .exe > 100KB
                                        apps[app_name] = exe_path
                                    break
                        except:
                            pass
            except:
                pass
        
        # Convertește în listă și sortează
        apps_list = [(name, path) for name, path in apps.items()]
        apps_list.sort(key=lambda x: x[0].lower())
        
        return apps_list
    
    def kill_process(self, exe_path):
        """Închide procesul aplicației dacă rulează"""
        try:
            exe_name = os.path.basename(exe_path)
            subprocess.run(f"taskkill /F /IM {exe_name}", shell=True, 
                         capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        except:
            pass
    
    def block_app(self, app_path):
        try:
            # Verifică dacă app_path este direct un .exe sau un folder
            if app_path.endswith('.exe') and os.path.exists(app_path):
                exe_files = [Path(app_path)]
            else:
                # Caută .exe în folder
                exe_files = []
                if os.path.isdir(app_path):
                    for file in os.listdir(app_path):
                        if file.endswith('.exe'):
                            exe_files.append(Path(os.path.join(app_path, file)))
                            break
            
            if not exe_files:
                messagebox.showwarning("Avertisment", "Nu s-au găsit fișiere executabile!")
                return
            
            # Blochează fiecare .exe găsit - Firewall blochează instant, fără restart
            for exe in exe_files[:3]:  # Limitează la primele 3 exe
                rule_name = f"Blocker_{exe.stem}"
                cmd = f'netsh advfirewall firewall add rule name="{rule_name}" dir=out program="{exe}" action=block'
                # Ascunde fereastra CMD
                subprocess.run(cmd, shell=True, check=True, capture_output=True, 
                             creationflags=subprocess.CREATE_NO_WINDOW)
            
            self.blocked_apps.append(app_path)
            self.save_data()
            self.show_apps()  # Refresh
            
        except subprocess.CalledProcessError:
            messagebox.showerror("Eroare", "Rulează aplicația ca Administrator!")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la blocarea aplicației: {str(e)}")
    
    def unblock_app(self, app_path):
        try:
            # Verifică dacă app_path este direct un .exe sau un folder
            if app_path.endswith('.exe') and os.path.exists(app_path):
                exe_files = [Path(app_path)]
            else:
                # Caută .exe în folder
                exe_files = []
                if os.path.isdir(app_path):
                    for file in os.listdir(app_path):
                        if file.endswith('.exe'):
                            exe_files.append(Path(os.path.join(app_path, file)))
                            break
            
            for exe in exe_files[:3]:
                rule_name = f"Blocker_{exe.stem}"
                cmd = f'netsh advfirewall firewall delete rule name="{rule_name}"'
                # Ascunde fereastra CMD
                subprocess.run(cmd, shell=True, check=True, capture_output=True,
                             creationflags=subprocess.CREATE_NO_WINDOW)
            
            if app_path in self.blocked_apps:
                self.blocked_apps.remove(app_path)
            self.save_data()
            self.show_apps()  # Refresh
            # NU mai afișează mesaj de succes
            
        except subprocess.CalledProcessError:
            messagebox.showerror("Eroare", "Rulează aplicația ca Administrator!")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la deblocarea aplicației: {str(e)}")
    
    def load_data(self):
        try:
            if os.path.exists("blocker_data.json"):
                with open("blocker_data.json", 'r') as f:
                    data = json.load(f)
                    self.blocked_sites = data.get('sites', [])
                    self.blocked_apps = data.get('apps', [])
        except:
            pass
    
    def save_data(self):
        try:
            data = {
                'sites': self.blocked_sites,
                'apps': self.blocked_apps
            }
            with open("blocker_data.json", 'w') as f:
                json.dump(data, f, indent=2)
        except:
            pass

if __name__ == "__main__":
    root = tk.Tk()
    app = BlockerApp(root)
    root.mainloop()
