import customtkinter as ctk

from config.widgets.custom_tabview import CustomTabView
from config.tabs.tab_general import TabGeneral
from config.tabs.tab_materiales import TabMateriales
from config.tabs.tab_modelos import TabModelos


class ConfiguracionWindow(ctk.CTkToplevel):
    """Ventana principal de configuración con pestañas personalizadas."""

    def __init__(self, master=None, on_model_change=None):
        super().__init__(master)
        self.title("Configuración")
        self.geometry("700x500")
        self.resizable(False, False)

        # ---------- Barra inferior con botón Cerrar ----------
        # Se empaqueta PRIMERO con side="bottom" para reservar el espacio
        frame_cerrar = ctk.CTkFrame(self, fg_color="transparent")
        frame_cerrar.pack(fill="x", side="bottom", padx=15, pady=(0, 15))

        self.btn_cerrar = ctk.CTkButton(
            frame_cerrar,
            text="Cerrar",
            width=130,
            fg_color="gray40",
            hover_color="gray30",
            command=self._cerrar,
        )
        self.btn_cerrar.pack(side="right")

        # ---------- Pestañas ----------
        self.tabview = CustomTabView(self)
        self.tabview.pack(fill="both", expand=True, padx=15, pady=(15, 5))

        self.tabview.add("General", TabGeneral)
        self.tabview.add("Materiales", TabMateriales)
        self.tabview.add("Modelos", TabModelos, on_model_change=on_model_change)
        self.tabview.select("General")

        # ---------- Modal ----------
        self.transient(master)
        self.lift()
        self.focus_force()
        self.after(200, self._set_icon)
        self.after(250, self.grab_set)

    # ------------------------------------------------------------------
    def _set_icon(self):
        try:
            self.iconbitmap("favicon.ico")
        except Exception:
            pass

    # ------------------------------------------------------------------
    def _cerrar(self):
        """Cierra la ventana liberando el grab."""
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    # ------------------------------------------------------------------
    def get_modo(self) -> str:
        tab = self.tabview.get_widget("General")
        return tab.get_modo() if tab else "Online"