import customtkinter as ctk


class CustomTabView(ctk.CTkFrame):
    """TabView con apariencia de pestañas reales.

    - Barra de pestañas arriba (botones que cambian de color al seleccionarse)
    - Línea separadora debajo
    - Área de contenido (un frame por pestaña)
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        # ----- Barra de pestañas -----
        self.tab_bar = ctk.CTkFrame(
            self, fg_color="transparent", height=52
        )
        self.tab_bar.pack(fill="x", side="top")
        self.tab_bar.pack_propagate(False)

        # ----- Línea separadora -----
        self.separator = ctk.CTkFrame(
            self, height=1, fg_color=("#c8c8c8", "#3a3a3a")
        )
        self.separator.pack(fill="x", side="top")

        # ----- Contenido -----
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, side="top", pady=(10, 0))

        self._tabs = {}
        self._current = None

    # ------------------------------------------------------------------
    def add(self, name, tab_class, **tab_kwargs):
        """Agrega una pestaña.
        - name: texto del botón (también identificador interno)
        - tab_class: clase que se instanciará dentro de la pestaña
        - tab_kwargs: argumentos que se pasarán a tab_class (ej. on_model_change)
        """
        btn = ctk.CTkButton(
            self.tab_bar,
            text=name,
            width=170,
            height=40,
            corner_radius=8,
            fg_color="transparent",
            text_color=("#555555", "#aaaaaa"),
            hover_color=("#e0e0e0", "#2a2a2a"),
            font=ctk.CTkFont(size=14, weight="bold"),
            command=lambda n=name: self.select(n),
        )
        btn.pack(side="left", padx=(0, 6), pady=6)

        frame = ctk.CTkFrame(self.content, fg_color="transparent")
        widget = tab_class(frame, **tab_kwargs)
        widget.pack(fill="both", expand=True)

        self._tabs[name] = {"button": btn, "frame": frame, "widget": widget}

    # ------------------------------------------------------------------
    def select(self, name):
        for tab_name, data in self._tabs.items():
            if tab_name == name:
                data["button"].configure(
                    fg_color=("#1f618d", "#1f618d"),
                    text_color="white",
                    hover_color=("#2874a6", "#2874a6"),
                )
                data["frame"].pack(fill="both", expand=True)
            else:
                data["button"].configure(
                    fg_color="transparent",
                    text_color=("#555555", "#aaaaaa"),
                    hover_color=("#e0e0e0", "#2a2a2a"),
                )
                data["frame"].pack_forget()
        self._current = name

    # ------------------------------------------------------------------
    def get_widget(self, name):
        """Devuelve el widget (clase de la pestaña) por nombre."""
        if name in self._tabs:
            return self._tabs[name]["widget"]
        return None