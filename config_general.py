"""Pestaña de configuración general. Las consultas pertenecen a conexion.py."""

import tkinter as tk
from tkinter import messagebox
import conexion


class ConfiguradorUI(tk.Frame):
    def __init__(self, parent, on_close=None):
        super().__init__(parent, background="white", padx=22, pady=18)
        self._conexion = conexion
        self._on_close = (
            on_close if on_close is not None else self.winfo_toplevel().destroy
        )
        self._loaded = False
        self.status_var = tk.StringVar(master=self)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        tk.Label(
            self, text="Configuración general", background="white",
            foreground="#202020", font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            self, text="Todos los campos son opcionales. Pulsa Guardar para conservar los cambios.",
            background="white", foreground="#667080", font=("Segoe UI", 10),
            wraplength=560, justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(6, 16))

        inner = tk.Frame(self, background="white")
        inner.grid(row=2, column=0, sticky="nsew")
        inner.columnconfigure(0, weight=1, uniform="config_general")
        inner.columnconfigure(1, weight=1, uniform="config_general")

        # Se conservan los nombres de controles del formulario anterior.
        self._entries = {}
        campos = (
            ("program_name", "PROGRAM NAME + VERSION"),
            ("machine_id", "MACHINE ID"),
            ("process_name", "PROCESS NAME"),
            ("operator_id", "OPERATOR"),
            ("workstation_id", "STATION"),
            ("product", "PRODUCT"),
            ("shop_order", "WORK ORDER"),
        )
        for index, (attribute, label) in enumerate(campos):
            row = (index // 2) * 2
            column = index % 2
            padx = (0, 9) if column == 0 else (9, 0)
            tk.Label(
                inner, text=label, background="white", foreground="#00479E",
                font=("Segoe UI", 9, "bold"),
            ).grid(row=row, column=column, sticky="w", padx=padx)
            entry = tk.Entry(
                inner, background="white", foreground="#202020",
                font=("Consolas", 10), relief="solid", borderwidth=1,
                highlightthickness=1, highlightbackground="#c5cbd3",
                highlightcolor="#1764bf",
            )
            entry.grid(
                row=row + 1, column=column, sticky="ew", padx=padx,
                ipady=6, pady=(4, 16),
            )
            setattr(self, attribute, entry)
            self._entries[attribute] = entry

        tk.Label(
            self, textvariable=self.status_var, background="white",
            foreground="#667080", font=("Segoe UI", 10),
            wraplength=560, justify="left",
        ).grid(row=3, column=0, sticky="w", pady=(0, 12))

        buttons = tk.Frame(self, background="white")
        buttons.grid(row=4, column=0, sticky="ew")
        tk.Button(
            buttons, text="Cancelar", command=self.cancelar,
            background="#e3262d", activebackground="#c11e25",
            foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        ).pack(side="right")
        self.save_button = tk.Button(
            buttons, text="Guardar", command=self.guardar,
            background="#169b19", activebackground="#117b14",
            foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        )
        self.save_button.pack(side="right", padx=(0, 8))
        self.cargar()

    def cargar(self):
        try:
            datos = self._conexion.configurador()
            if datos is None:
                datos = (None,) * 7
            if not isinstance(datos, (tuple, list)) or len(datos) != 7:
                raise ValueError("No se pudo leer la configuración general.")

            # Orden devuelto por conexion.configurador().
            machine_id, process_name, operator, station, product, shop_order, program = datos
            valores = (
                (self.machine_id, machine_id),
                (self.process_name, process_name),
                (self.operator_id, operator),
                (self.workstation_id, station),
                (self.product, product),
                (self.shop_order, shop_order),
                (self.program_name, program),
            )
            for entry, value in valores:
                entry.delete(0, tk.END)
                if value is not None:
                    entry.insert(0, str(value))

        except Exception as error:
            self._loaded = False
            self.save_button.configure(state="disabled")
            self.status_var.set("No se pudo cargar la configuración. Cierra y vuelve a abrir para reintentar.")
            messagebox.showerror("Error al cargar la configuración", str(error), parent=self)
            return

        self._loaded = True
        self.save_button.configure(state="normal")
        self.status_var.set("Configuración cargada. Puedes dejar campos vacíos.")

    def guardar(self):
        if not self._loaded:
            return
        try:
            self._conexion.update_configurator(
                program_name_version=self.program_name.get().strip(),
                machine_id=self.machine_id.get().strip(),
                process_name=self.process_name.get().strip(),
                operator=self.operator_id.get().strip(),
                station=self.workstation_id.get().strip(),
                product=self.product.get().strip(),
                shop_order=self.shop_order.get().strip(),
            )
        except Exception as error:
            self.status_var.set("Los cambios no se guardaron. Puedes corregirlos o reintentar.")
            messagebox.showerror("Error al guardar la configuración", str(error), parent=self)
            return

        messagebox.showinfo(
            "Configuración guardada", "La configuración se guardó correctamente.",
            parent=self,
        )
        self._on_close()

    def cancelar(self):
        """Cierra el formulario sin guardar los cambios."""
        self._on_close()
