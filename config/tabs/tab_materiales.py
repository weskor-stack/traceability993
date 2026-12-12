import customtkinter as ctk
from tkinter import messagebox
import conexion


class TabMateriales(ctk.CTkFrame):
    """Pestaña 2: Configuración de materiales / paquetes."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        # ---------- Título ----------
        ctk.CTkLabel(
            self,
            text="Configuración de materiales",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(10, 15))

        # ---------- Formulario ----------
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            form, text="Número de serie del paquete:",
            font=ctk.CTkFont(size=13),
        ).grid(row=0, column=0, padx=15, pady=10, sticky="w")
        self.entry_serie = ctk.CTkEntry(form, width=260)
        self.entry_serie.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(
            form, text="Cantidad:",
            font=ctk.CTkFont(size=13),
        ).grid(row=1, column=0, padx=15, pady=10, sticky="w")
        self.entry_cantidad = ctk.CTkEntry(form, width=260)
        self.entry_cantidad.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        self.btn_guardar = ctk.CTkButton(
            form, text="Guardar", width=130, command=self._guardar
        )
        self.btn_guardar.grid(row=0, column=2, rowspan=2, padx=15, pady=10)

        # Permitir Enter para guardar
        self.entry_serie.bind("<Return>", lambda e: self._guardar())
        self.entry_cantidad.bind("<Return>", lambda e: self._guardar())

        # ---------- Lista ----------
        ctk.CTkLabel(
            self, text="Materiales registrados:",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(5, 5))

        self.frame_lista = ctk.CTkScrollableFrame(self, height=230)
        self.frame_lista.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self._cargar_lista()

    # ------------------------------------------------------------------
    def _guardar(self):
        serie = self.entry_serie.get().strip()
        cantidad = self.entry_cantidad.get().strip()

        try:
            conexion.save_material(serie, cantidad)
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))
            return

        self.entry_serie.delete(0, "end")
        self.entry_cantidad.delete(0, "end")
        self.entry_serie.focus_set()
        self._cargar_lista()
        messagebox.showinfo("Éxito", "Material registrado correctamente.")

    # ------------------------------------------------------------------
    def _cargar_lista(self):
        for w in self.frame_lista.winfo_children():
            w.destroy()

        try:
            rows = conexion.get_materiales()
        except Exception as e:
            ctk.CTkLabel(
                self.frame_lista, text=f"Error: {e}", text_color="red"
            ).pack(pady=10)
            return

        if not rows:
            ctk.CTkLabel(
                self.frame_lista, text="No hay materiales registrados."
            ).pack(pady=10)
            return

        # Encabezado (3 columnas: Serie, Cantidad, Estado)
        header = ctk.CTkFrame(self.frame_lista, fg_color="#1f618d", corner_radius=4)
        header.pack(fill="x", padx=2, pady=(0, 4))
        for txt, w in [("Serie", 260), ("Cantidad", 110), ("Estado", 140)]:
            ctk.CTkLabel(
                header, text=txt, width=w, text_color="white",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).pack(side="left", padx=4, pady=4)

        # Filas
        for material_id, serie, package_number, qty, status_id in rows:
            row = ctk.CTkFrame(self.frame_lista, corner_radius=4)
            row.pack(fill="x", padx=2, pady=2)

            ctk.CTkLabel(row, text=str(serie or ""), width=260, anchor="w"
                         ).pack(side="left", padx=4, pady=4)
            ctk.CTkLabel(row, text=str(qty), width=110, anchor="w"
                         ).pack(side="left", padx=4, pady=4)

            habilitado = (status_id == 1)
            ctk.CTkLabel(
                row,
                text="Habilitado" if habilitado else "Deshabilitado",
                width=140, anchor="w",
                text_color="green" if habilitado else "orange",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).pack(side="left", padx=4, pady=4)