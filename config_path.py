import os
import tkinter as tk
from tkinter import filedialog, messagebox
import conexion

class ConfigPath(tk.Frame):
    def __init__(self, parent, on_close=None):
        super().__init__(parent, background="white", padx=22, pady=22)
        self._on_close = on_close if on_close is not None else self.winfo_toplevel().destroy
        self._conexion = conexion
        self.saved_path = ""
        self._loaded = False
        self.path_var = tk.StringVar(master=self)
        self.status_var = tk.StringVar(master=self)
        self.columnconfigure(0, weight=1)

        tk.Label(
            self, text="Carpeta donde se guardarán los archivos:",
            background="white", foreground="#202020", font=("Segoe UI", 11, "bold"),
        ).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )
        self.path_entry = tk.Entry(
            self, textvariable=self.path_var, font=("Segoe UI", 10),
            background="white", foreground="#202020", relief="flat",
            highlightthickness=1, highlightbackground="#b9c2cd",
            highlightcolor="#1764bf", insertbackground="#202020",
        )
        self.path_entry.grid(row=1, column=0, sticky="ew", ipady=8)
        self.path_entry.configure(state="readonly",readonlybackground="white",)
        
        self.path_entry.bind("<Button-1>", lambda event: self.browse())
        tk.Button(
            self, text="Examinar…", command=self.browse,
            background="#1266cb", activebackground="#0f55aa",
            foreground="white", activeforeground="white", relief="flat",
            borderwidth=0, cursor="hand2", font=("Segoe UI", 10, "bold"),
            padx=18, pady=8,
        ).grid(
            row=1, column=1, padx=(10, 0)
        )
        tk.Label(
            self, textvariable=self.status_var, wraplength=560, justify="left",
            background="white", foreground="#667080", font=("Segoe UI", 10),
        ).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(10, 16)
        )

        buttons = tk.Frame(self, background="white")
        buttons.grid(row=3, column=0, columnspan=2, sticky="e")
        self.save_button = tk.Button(
            buttons, text="Guardar", command=self.save,
            background="#169b19", activebackground="#117b14",
            foreground="white", activeforeground="white", relief="flat",
            borderwidth=0, cursor="hand2", font=("Segoe UI", 10, "bold"),
            padx=24, pady=8,
        )
        self.save_button.pack(side="left", padx=(0, 8))
        tk.Button(
            buttons, text="Cancelar", command=self.save,
            background="#e3262d", activebackground="#c11e25",
            foreground="white", activeforeground="white", relief="flat",
            borderwidth=0, cursor="hand2", font=("Segoe UI", 10, "bold"),
            padx=24, pady=8,
        ).pack(side="left")

        self.load_path()

    def load_path(self):
        try:
            saved = self._conexion.get_address()
        except Exception:
            self._loaded = False
            self.save_button.configure(state="normal")
            self.status_var.set(
                "No se pudo cargar la ruta. Puedes seleccionar una carpeta e intentar guardar."
            )
            messagebox.showerror(
                "No se pudo cargar la ruta",
                "No fue posible recuperar la configuración. Intenta nuevamente.",
                parent=self,
            )
            return

        self.saved_path = saved or ""
        self.path_var.set(self.saved_path)
        self._loaded = True
        self.save_button.configure(state="normal")
        self.status_var.set(
            "Ruta actual guardada."
            if self.saved_path else "Todavía no hay una ruta configurada."
        )

    def browse(self):
        current = os.path.expanduser(self.path_var.get().strip())
        options = {"parent": self, "title": "Seleccionar carpeta de destino", "mustexist": True}
        if os.path.isdir(current):
            options["initialdir"] = current
        selected = filedialog.askdirectory(**options)
        if selected:
            self.path_var.set(selected)
            self.status_var.set("Ruta seleccionada. Pulsa Guardar para conservarla.")

    def save(self):
        path = os.path.expanduser(self.path_var.get().strip())
        if not path:
            messagebox.showwarning("Ruta requerida", "Selecciona o escribe una carpeta.", parent=self)
            self.path_entry.focus_set()
            return
        if not os.path.isdir(path):
            messagebox.showwarning("Ruta no válida", "La carpeta indicada no existe.", parent=self)
            self.path_entry.focus_set()
            return

        try:
            self._conexion.save_address(path)
        except Exception:
            self.status_var.set("La ruta no se guardó. Puedes corregirla o reintentar.")
            messagebox.showerror(
                "No se pudo guardar la ruta",
                "No fue posible guardar la configuración. Intenta nuevamente o contacta a soporte.",
                parent=self,
            )
            return

        self.saved_path = path
        self._loaded = True
        self.path_var.set(path)
        self.status_var.set("Ruta guardada correctamente.")
        messagebox.showinfo(
            "Guardado exitoso", "La ruta se guardó correctamente.", parent=self
        )

    def cancel(self):
        self._on_close()
