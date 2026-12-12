import customtkinter as ctk
from tkinter import messagebox
import conexion


class TabGeneral(ctk.CTkFrame):
    """Pestaña con la selección de modo Online / Offline."""

    # Mapeos entre modo textual y el id en BD
    _STATUS_POR_MODO = {"Online": 1, "Offline": 2}
    _MODO_POR_STATUS = {1: "Online", 2: "Offline"}

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        # ---- Cargar estado actual desde la BD ----
        try:
            current_status = conexion.get_production_status()
        except Exception:
            current_status = 1  # fallback Online

        self._saved_modo = self._MODO_POR_STATUS.get(current_status, "Online")
        self.modo_var = ctk.StringVar(value=self._saved_modo)

        # ---------- Título ----------
        ctk.CTkLabel(
            self,
            text="Modo de operación",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=20, pady=(10, 20))

        # ---------- Contenedor de radiobuttons ----------
        frame_rb = ctk.CTkFrame(self)
        frame_rb.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(
            frame_rb,
            text="Seleccione el modo",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", padx=15, pady=(10, 8))

        ctk.CTkRadioButton(
            frame_rb, text="Online",
            variable=self.modo_var, value="Online",
            command=self._al_cambiar_modo,
        ).pack(anchor="w", padx=15, pady=5)

        ctk.CTkRadioButton(
            frame_rb, text="Offline",
            variable=self.modo_var, value="Offline",
            command=self._al_cambiar_modo,
        ).pack(anchor="w", padx=15, pady=(5, 15))

        # ---------- Etiqueta de estado ----------
        self.lbl_estado = ctk.CTkLabel(
            self,
            text=f"Modo actual: {self._saved_modo}",
            text_color="green" if self._saved_modo == "Online" else "orange",
            font=ctk.CTkFont(size=13),
        )
        self.lbl_estado.pack(anchor="w", padx=20, pady=10)

        # ---------- Botones Aceptar / Cancelar ----------
        frame_botones = ctk.CTkFrame(self, fg_color="transparent")
        frame_botones.pack(side="bottom", fill="x", padx=20, pady=(10, 20))

        self.btn_aceptar = ctk.CTkButton(
            frame_botones, text="Aceptar", width=130,
            command=self._aceptar,
        )
        self.btn_aceptar.pack(side="right", padx=(10, 0))

        self.btn_cancelar = ctk.CTkButton(
            frame_botones, text="Cancelar", width=130,
            fg_color="gray40", hover_color="gray30",
            command=self._cancelar,
        )
        self.btn_cancelar.pack(side="right")

    # ------------------------------------------------------------------
    def _al_cambiar_modo(self):
        modo = self.modo_var.get()
        self.lbl_estado.configure(
            text=f"Modo actual: {modo}",
            text_color="green" if modo == "Online" else "orange",
        )

    # ------------------------------------------------------------------
    def _aceptar(self):
        """Guarda el modo seleccionado en la tabla configurador."""
        modo = self.modo_var.get()
        status_id = self._STATUS_POR_MODO[modo]

        try:
            conexion.save_production_status(status_id)
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))
            return

        self._saved_modo = modo
        self.lbl_estado.configure(
            text=f"Modo actual: {modo} (guardado)",
            text_color="green" if modo == "Online" else "orange",
        )
        messagebox.showinfo("Éxito", f"Modo guardado: {modo}")

    # ------------------------------------------------------------------
    def _cancelar(self):
        """Revierte el radio al último valor guardado."""
        self.modo_var.set(self._saved_modo)
        self._al_cambiar_modo()

        # --------------------------------------------------------------
        # Si en el futuro quieres que "Cancelar" cierre TODA la ventana:
        #   self.winfo_toplevel().destroy()
        # (Borra el bloque anterior y descomenta esta línea)
        # --------------------------------------------------------------

    # ------------------------------------------------------------------
    def get_modo(self) -> str:
        """Devuelve 'Online' u 'Offline'."""
        return self.modo_var.get()