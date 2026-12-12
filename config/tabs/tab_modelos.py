import customtkinter as ctk
from tkinter import messagebox
import conexion


class TabModelos(ctk.CTkFrame):
    """Pestaña 3: Configuración de modelos."""

    def __init__(self, master, on_model_change=None):
        super().__init__(master, fg_color="transparent")
        self.on_model_change = on_model_change

        # ---------- Título ----------
        ctk.CTkLabel(
            self,
            text="Configuración de modelos",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(10, 15))

        # ---------- Formulario ----------
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            form, text="Nombre del modelo:",
            font=ctk.CTkFont(size=13),
        ).grid(row=0, column=0, padx=15, pady=10, sticky="w")
        self.entry_nombre = ctk.CTkEntry(form, width=260)
        self.entry_nombre.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(
            form, text="Cantidad de material:",
            font=ctk.CTkFont(size=13),
        ).grid(row=1, column=0, padx=15, pady=10, sticky="w")
        self.entry_cantidad = ctk.CTkEntry(form, width=260)
        self.entry_cantidad.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        self.btn_guardar = ctk.CTkButton(
            form, text="Guardar", width=130, command=self._guardar
        )
        self.btn_guardar.grid(row=0, column=2, rowspan=2, padx=15, pady=10)

        # Enter para guardar
        self.entry_nombre.bind("<Return>", lambda e: self._guardar())
        self.entry_cantidad.bind("<Return>", lambda e: self._guardar())

        # ---------- Lista ----------
        ctk.CTkLabel(
            self,
            text="Modelos registrados (doble clic para habilitar):",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(5, 5))

        self.frame_lista = ctk.CTkScrollableFrame(self, height=220)
        self.frame_lista.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        # Cargar al iniciar
        self._cargar_lista()

    # ------------------------------------------------------------------
    def _guardar(self):
        nombre = self.entry_nombre.get().strip()
        cantidad = self.entry_cantidad.get().strip()

        try:
            conexion.save_modelo(nombre, cantidad)
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))
            return

        self.entry_nombre.delete(0, "end")
        self.entry_cantidad.delete(0, "end")
        self.entry_nombre.focus_set()
        self._cargar_lista()

        # Notificar a Traceability que el modelo activo cambió
        if self.on_model_change:
            try:
                self.on_model_change()
            except Exception:
                pass

        messagebox.showinfo(
            "Éxito",
            "Modelo registrado y habilitado.\n"
            "Los modelos anteriores se deshabilitaron automáticamente.",
        )

    # ------------------------------------------------------------------
    def _cargar_lista(self):
        # Limpiar widgets anteriores
        for w in self.frame_lista.winfo_children():
            w.destroy()

        try:
            rows = conexion.get_modelos()
        except Exception as e:
            ctk.CTkLabel(
                self.frame_lista, text=f"Error: {e}", text_color="red"
            ).pack(pady=10)
            return

        if not rows:
            ctk.CTkLabel(
                self.frame_lista, text="No hay modelos registrados."
            ).pack(pady=10)
            return

        # ---------- Encabezado ----------
        header = ctk.CTkFrame(
            self.frame_lista, fg_color="#1f618d", corner_radius=4
        )
        header.pack(fill="x", padx=2, pady=(0, 4))
        for txt, w in [("Modelo", 260), ("Cantidad", 110), ("Estado", 140)]:
            ctk.CTkLabel(
                header, text=txt, width=w, text_color="white",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).pack(side="left", padx=4, pady=4)

        # ---------- Filas ----------
        for model_id, name, quantity, status_id in rows:
            habilitado = (status_id == 1)

            row = ctk.CTkFrame(
                self.frame_lista,
                corner_radius=4,
                fg_color=("#d4e9d4", "#1e3a1e") if habilitado else "transparent",
            )
            row.pack(fill="x", padx=2, pady=2)

            lbl_nombre = ctk.CTkLabel(
                row, text=str(name or ""), width=260, anchor="w"
            )
            lbl_nombre.pack(side="left", padx=4, pady=4)

            lbl_qty = ctk.CTkLabel(
                row, text=str(quantity), width=110, anchor="w"
            )
            lbl_qty.pack(side="left", padx=4, pady=4)

            lbl_estado = ctk.CTkLabel(
                row,
                text="Habilitado" if habilitado else "Deshabilitado",
                width=140, anchor="w",
                text_color="green" if habilitado else "orange",
                font=ctk.CTkFont(size=12, weight="bold"),
            )
            lbl_estado.pack(side="left", padx=4, pady=4)

            # Doble clic en cualquier parte de la fila → habilitar
            for widget in (row, lbl_nombre, lbl_qty, lbl_estado):
                widget.bind(
                    "<Double-Button-1>",
                    lambda e, mid=model_id: self._habilitar(mid),
                )
                widget.configure(cursor="hand2")

    # ------------------------------------------------------------------
    def _habilitar(self, model_id):
        try:
            conexion.activate_modelo(model_id)
        except Exception as e:
            messagebox.showerror("Error al habilitar", str(e))
            return

        self._cargar_lista()

        # Notificar a Traceability que el modelo activo cambió
        if self.on_model_change:
            try:
                self.on_model_change()
            except Exception:
                pass