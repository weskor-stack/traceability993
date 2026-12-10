import tkinter as tk
from tkinter import messagebox
import conexion

class ExportFile(tk.Frame):
    def __init__(self, parent, on_close=None):
        super().__init__(parent, background="white", padx=22, pady=18)
        
        self._conexion = conexion
        self._on_close = on_close if on_close is not None else self.winfo_toplevel().destroy
        self._format_vars = {}
        self._loaded = False
        self.status_var = tk.StringVar(master=self)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        tk.Label(self, text="Tipos de archivo a generar", background="white",foreground="#202020", font=("Segoe UI", 11, "bold"),        ).grid(row=0, column=0, sticky="w")
        tk.Label(self, text="Puedes elegir varios formatos. Si no marcas ninguno, se activará JSON al guardar.", background="white", foreground="#667080", font=("Segoe UI", 10),
            wraplength=560, justify="left",).grid(row=1, column=0, sticky="w", pady=(6, 12))

        list_area = tk.Frame(self, background="white")
        list_area.grid(row=2, column=0, sticky="nsew")
        list_area.rowconfigure(0, weight=1)
        list_area.columnconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            list_area, background="white", highlightthickness=0, height=130,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar = tk.Scrollbar(list_area, orient="vertical", command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.options_frame = tk.Frame(self.canvas, background="white")
        self.options_frame.columnconfigure(0, weight=1)
        self.options_frame.columnconfigure(1, weight=1)
        self._canvas_window = self.canvas.create_window(
            (0, 0), window=self.options_frame, anchor="nw",
        )
        self.options_frame.bind(
            "<Configure>", self.update_option_area,
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(self._canvas_window, width=event.width),
        )
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.options_frame.bind("<MouseWheel>", self.on_mousewheel)

        tk.Label(
            self, textvariable=self.status_var, background="white", foreground="#667080",
            font=("Segoe UI", 10), wraplength=560, justify="left",
        ).grid(row=3, column=0, sticky="w", pady=(10, 12))

        buttons = tk.Frame(self, background="white")
        buttons.grid(row=4, column=0, sticky="ew")
        # tk.Button(buttons, text="Recargar", command=self.load_formats, background="#1266cb",
        #     activebackground="#0f55aa", foreground="white", activeforeground="white",
        #     font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
        #     padx=18, pady=8, cursor="hand2",
        # ).pack(side="left")
        tk.Button(buttons, text="Cancelar", command=self._cancel, background="#e3262d",
            activebackground="#c11e25", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        ).pack(side="right")
        self.save_button = tk.Button(buttons, text="Guardar", command=self.save, background="#169b19",
            activebackground="#117b14", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        )
        self.save_button.pack(side="right", padx=(0, 8))
        self.load_formats()

    def update_option_area(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        height = max(44, min(self.options_frame.winfo_reqheight(), 240))
        if int(self.canvas.cget("height")) != height:
            self.canvas.configure(height=height)
            self.event_generate("<<ConfigContentChanged>>")

    def load_formats(self):
        try:
            rows = self._conexion.get_export_files()
        except Exception as error:
            self._loaded = False
            self.save_button.configure(state="disabled")
            self.status_var.set("No se pudieron cargar los formatos. Pulsa Recargar para reintentar.")
            messagebox.showerror("Error al consultar los formatos", str(error), parent=self)
            return

        for widget in self.options_frame.winfo_children():
            widget.destroy()
        self._format_vars.clear()
        rows_per_column = max(1, (len(rows) + 1) // 2)
        for index, (file_id, file_key, name, status_id) in enumerate(rows):
            variable = tk.BooleanVar(master=self, value=status_id == 1)
            self._format_vars[file_id] = variable
            checkbox = tk.Checkbutton(
                self.options_frame, text=name or file_key or str(file_id), variable=variable,
                background="white", activebackground="white", selectcolor="white",
                foreground="#202020", activeforeground="#1764bf",
                font=("Segoe UI", 11), anchor="w", padx=6, pady=5, cursor="hand2",
            )
            checkbox.bind("<MouseWheel>", self.on_mousewheel)
            checkbox.bind("<Double-Button-1>",lambda event, selected_id=file_id, selected_name=name:self.select_only_format(selected_id, selected_name),)
            checkbox.grid(row=index % rows_per_column, column=index 
            //rows_per_column, sticky="w", padx=(8, 24), pady=2,
            )

        self._loaded = bool(rows)
        if not any(variable.get() for variable in self._format_vars.values()):
            for file_id, file_key, name, status_id in rows:
                is_json = (
                    str(file_key or "").strip().upper() == "JSON_EXPORT"
                    or str(name or "").strip().upper() == "JSON"
                )

                if is_json:
                    self._format_vars[file_id].set(True)
                    break
        self.save_button.configure(state="normal" if rows else "disabled")
        self.status_var.set(
            f"{len(rows)} formatos disponibles."
            if rows else "No hay tipos de archivo registrados en export_file."
        )
        self.canvas.yview_moveto(0)
        self.after_idle(self.update_option_area)

    def save(self):
        if not self._loaded:
            return
        selected_ids = [file_id for file_id, variable in self._format_vars.items() if variable.get()]
        try:
            self._conexion.save_export_files(selected_ids)
        except Exception as error:
            self.status_var.set("Los cambios no se guardaron. Puedes corregirlos o reintentar.")
            messagebox.showerror("Error al guardar los formatos", str(error), parent=self)
            return
        messagebox.showinfo(
            "Configuración guardada",
            "Los formatos de archivo se guardaron correctamente."
            if selected_ids else "No seleccionaste formatos. Se activó JSON de forma predeterminada.",
            parent=self,
        )
        self.load_formats()

    def select_only_format(self, selected_id, selected_name):
        for file_id, variable in self._format_vars.items():
            variable.set(file_id == selected_id)

        self.status_var.set(f"Se seleccionó únicamente el formato '{selected_name}'. " "Pulsa Guardar para conservarlo.")
        return "break"

    def on_mousewheel(self, event):
        first, last = self.canvas.yview()

        if first <= 0 and last >= 1:
            return "break"

        if event.delta > 0:
            self.canvas.yview_scroll(-1, "units")
        elif event.delta < 0:
            self.canvas.yview_scroll(1, "units")

        return "break"

    def _cancel(self):
        self._on_close()
