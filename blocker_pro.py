import tkinter as tk
from tkinter import ttk, messagebox
import os
import shutil
import json
from pathlib import Path

SOCIAL_NETWORKS = {
    "Facebook": {"domain": ["facebook.com", "www.facebook.com"], "color": "#1877f2"},
    "YouTube": {"domain": ["youtube.com", "www.youtube.com"], "color": "#ff0000"},
    "WhatsApp": {"domain": ["web.whatsapp.com"], "color": "#25d366"},
    "Instagram": {"domain": ["instagram.com", "www.instagram.com"], "color": "#e4405f"},
    "TikTok": {"domain": ["tiktok.com", "www.tiktok.com"], "color": "#000000"},
    "Telegram": {"domain": ["web.telegram.org"], "color": "#0088cc"},
    "Twitter/X": {"domain": ["twitter.com", "www.twitter.com", "x.com", "www.x.com"], "color": "#000000"}
}

ICON_PATH = "icono.ico"
HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"
TEMP_HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts.temp"
CONFIG_PATH = "estado_redes.json"
USER_NETWORKS_PATH = "redes_usuario.json"

def cargar_redes_usuario():
    if not os.path.exists(USER_NETWORKS_PATH):
        return {}
    try:
        with open(USER_NETWORKS_PATH, "r") as f:
            return json.load(f)
    except Exception:
        return {}

def guardar_redes_usuario(nuevas_redes):
    try:
        with open(USER_NETWORKS_PATH, "w") as f:
            json.dump(nuevas_redes, f, indent=4)
    except Exception as e:
        print(f"Error guardando redes usuario: {e}")

class BlockerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BLOCKER PRO")

        ancho_ventana = 350
        alto_ventana = 500
        self.centrar_ventana(self.root, ancho_ventana, alto_ventana)

        self.root.resizable(False, False)

        # Cargar redes de usuario y añadir a las redes fijas
        self.redes_usuario = cargar_redes_usuario()
        SOCIAL_NETWORKS.update(self.redes_usuario)

        self.style = ttk.Style()
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TLabel", background="#f0f0f0", font=("Arial", 10))

        title_frame = ttk.Frame(root)
        title_frame.pack(pady=10)
        tk.Label(
            title_frame,
            text="BLOCKER PRO",
            font=("Arial", 24, "bold"),
            fg="#333333",
            bg="#f0f0f0"
        ).pack()

        tk.Label(
            root,
            text="Selecciona las redes sociales a bloquear:",
            font=("Arial", 10),
            fg="#333333",
            bg="#f0f0f0"
        ).pack(pady=10)

        self.networks_frame = tk.Frame(root, bg="#f0f0f0")
        self.networks_frame.pack(pady=10, padx=10, fill="both")

        self.check_vars = {}

        self.render_network_checkboxes()

        # Botón para agregar nueva red social
        btn_agregar = tk.Button(root, text="Agregar Red Social", command=self.abrir_ventana_agregar)
        btn_agregar.pack(pady=10)

        self.message_panel = tk.Text(
            root,
            height=8,
            width=60,
            state="disabled",
            bg="#ffffff",
            font=("Arial", 9)
        )
        self.message_panel.pack(pady=10, padx=10)

        self.check_admin_permissions()
        self.load_selected_networks()

    def centrar_ventana(self, ventana, ancho, alto):
        pantalla_ancho = ventana.winfo_screenwidth()
        pantalla_alto = ventana.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

    def render_network_checkboxes(self):
        # Limpiar frame antes de crear
        for widget in self.networks_frame.winfo_children():
            widget.destroy()

        for idx, (network, data) in enumerate(SOCIAL_NETWORKS.items()):
            self.check_vars[network] = tk.BooleanVar()
            chk = tk.Checkbutton(
                self.networks_frame,
                text=network,
                variable=self.check_vars[network],
                fg=data["color"],
                font=("Arial", 10),
                bg="#f0f0f0",
                activebackground="#f0f0f0",
                command=lambda n=network: [self.toggle_network(n), self.save_selected_networks()]
            )
            chk.grid(row=idx, column=0, sticky="w", pady=5, padx=10)

    def abrir_ventana_agregar(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Agregar Red Social")
        ancho = 300
        alto = 150
        self.centrar_ventana(ventana, ancho, alto)
        ventana.grab_set()

        tk.Label(ventana, text="Título:").pack(pady=(10, 0))
        titulo_entry = tk.Entry(ventana, width=40)
        titulo_entry.pack(pady=5)

        tk.Label(ventana, text="URL (dominio):").pack()
        url_entry = tk.Entry(ventana, width=40)
        url_entry.pack(pady=5)

        def guardar():
            titulo = titulo_entry.get().strip()
            url = url_entry.get().strip()
            if not titulo or not url:
                messagebox.showerror("Error", "Ambos campos son obligatorios.")
                return
            # Guardar nueva red
            nueva_red = {titulo: {"domain": [url], "color": "#555555"}}
            # Actualizar dict y archivo
            SOCIAL_NETWORKS.update(nueva_red)
            self.redes_usuario.update(nueva_red)
            guardar_redes_usuario(self.redes_usuario)
            # Refrescar checkbox
            self.render_network_checkboxes()
            ventana.destroy()
            self.log_message(f"Red social '{titulo}' agregada correctamente.", "green")

        btn_guardar = tk.Button(ventana, text="Guardar", command=guardar)
        btn_guardar.pack(pady=10)

    # Las demás funciones (toggle_network, block_domains, unblock_domains, check_admin_permissions, save_selected_networks, load_selected_networks, log_message) las mantienes igual a como las tenías.

    def log_message(self, message, color="black"):
        self.message_panel.config(state="normal")
        self.message_panel.insert("end", message + "\n", color)
        self.message_panel.tag_config(color, foreground=color)
        self.message_panel.see("end")
        self.message_panel.config(state="disabled")

    def toggle_network(self, network):
        domains = SOCIAL_NETWORKS[network]["domain"]
        if self.check_vars[network].get():
            self.block_domains(domains, network)
        else:
            self.unblock_domains(domains, network)

    def block_domains(self, domains, network_name):
        try:
            with open(HOSTS_PATH, 'r') as file:
                original_content = file.readlines()

            new_content = [line for line in original_content if not any(domain in line for domain in domains)]
            new_content.append(f"\n# --- {network_name} bloqueado por BLOCKER PRO ---\n")
            for domain in domains:
                new_content.append(f"127.0.0.1 {domain}\n")

            with open(TEMP_HOSTS_PATH, 'w') as file:
                file.writelines(new_content)

            shutil.copy(TEMP_HOSTS_PATH, HOSTS_PATH)
            self.log_message(f"✓ {network_name} bloqueado correctamente.", "red")
        except PermissionError:
            self.log_message("✗ Error: Ejecuta como Administrador.", "red")
            messagebox.showerror("Error", "Debes ejecutar el programa como Administrador")
        except Exception as e:
            self.log_message(f"✗ Error: {str(e)}", "red")

    def unblock_domains(self, domains, network_name):
        try:
            with open(HOSTS_PATH, 'r') as file:
                lines = file.readlines()

            new_lines = [line for line in lines if not any(domain in line for domain in domains)]

            with open(TEMP_HOSTS_PATH, 'w') as file:
                file.writelines(new_lines)

            shutil.copy(TEMP_HOSTS_PATH, HOSTS_PATH)
            self.log_message(f"✓ {network_name} desbloqueado correctamente.", "green")
        except PermissionError:
            self.log_message("✗ Error: Ejecuta como Administrador.", "red")
        except Exception as e:
            self.log_message(f"✗ Error: {str(e)}", "red")

    def check_admin_permissions(self):
        try:
            with open(HOSTS_PATH, 'a') as file:
                pass
        except PermissionError:
            self.log_message("¡ADVERTENCIA! Ejecuta como Administrador.", "red")
            messagebox.showwarning("Permisos", "El programa requiere permisos de administrador")

    def save_selected_networks(self):
        selected = [network for network, var in self.check_vars.items() if var.get()]
        try:
            with open(CONFIG_PATH, 'w') as f:
                json.dump(selected, f)
        except Exception as e:
            self.log_message(f"Error al guardar configuración: {str(e)}", "red")

    def load_selected_networks(self):
        if not os.path.exists(CONFIG_PATH):
            return
        try:
            with open(CONFIG_PATH, 'r') as f:
                selected = json.load(f)
                for network in selected:
                    if network in self.check_vars:
                        self.check_vars[network].set(True)
                        self.block_domains(SOCIAL_NETWORKS[network]["domain"], network)
        except Exception as e:
            self.log_message(f"Error al cargar configuración: {str(e)}", "red")


if __name__ == "__main__":
    root = tk.Tk()
    app = BlockerApp(root)
    root.mainloop()
