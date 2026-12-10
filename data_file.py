import tkinter as tk
from tkinter import messagebox
import conexion

class DataFile(tk.Frame):
    FIELDS = (
        ("value", "Value"),
        ("low_limit", "Low limit"),
        ("high_limit", "High limit"),
        ("data_type", "Data type"),
        ("unit", "Unit"),
        ("result", "Result"),
        ("compoperator", "Compoperator"),
        ("test_time", "Test time"),
        ("metadata", "Metadata"),
        ("description", "Descripción"),
        ("defect_code", "Defect code"),
    )

    def __init__(self, parent, on_close=None):
        super().__init__(parent, background="white", padx=22, pady=18)
        self._conexion = conexion
        self._on_close = on_close if on_close is not None else self.winfo_toplevel().destroy
        self._field_vars = {}
        self._field_checks = {}
        self._loaded = False
        self.status_var = tk.StringVar(master=self)
        self.selection_mode = tk.StringVar(master=self, value="selection")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        tk.Label(self, text="Datos a mostrar en los archivos", background="white",foreground="#202020", font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(self, text="Selecciona los datos a exportar. Si no marcas ninguno, se guardarán todos.",background="white", foreground="#667080", font=("Segoe UI", 10),
            wraplength=560, justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(6, 12))

        modes = tk.Frame(self, background="white")
        modes.grid(row=2, column=0, sticky="w", pady=(0, 12))
        for value, label in (("all", "Todos"), ("selection", "Selección")):
            tk.Radiobutton(
                modes, text=label, variable=self.selection_mode, value=value,
                command=self.change_mode, background="white", activebackground="white",
                foreground="#202020", activeforeground="#1764bf", selectcolor="white",
                font=("Segoe UI", 10), cursor="hand2",
            ).pack(anchor="w", pady=2)

        list_area = tk.Frame(self, background="white")
        list_area.grid(row=3, column=0, sticky="nsew")
        list_area.rowconfigure(0, weight=1)
        list_area.columnconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            list_area, background="white", highlightthickness=0, height=240,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar = tk.Scrollbar(list_area, orient="vertical", command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.options_frame = tk.Frame(self.canvas, background="white")
        for column_index in range(3):
            self.options_frame.columnconfigure(column_index, weight=1)
        self._canvas_window = self.canvas.create_window(
            (0, 0), window=self.options_frame, anchor="nw",
        )
        self.options_frame.bind("<Configure>", self.update_option_area)
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(self._canvas_window, width=event.width),
        )
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.options_frame.bind("<MouseWheel>", self.on_mousewheel)

        rows_per_column = max(1, (len(self.FIELDS) + 2) // 3)
        for index, (column, label) in enumerate(self.FIELDS):
            variable = tk.BooleanVar(master=self)
            self._field_vars[column] = variable
            checkbox = tk.Checkbutton(
                self.options_frame, text=label, variable=variable,
                background="white", activebackground="white", selectcolor="white",
                foreground="#202020", activeforeground="#1764bf",
                disabledforeground="#667080",
                font=("Segoe UI", 11), anchor="w", padx=6, pady=5, cursor="hand2",
            )
            self._field_checks[column] = checkbox
            checkbox.grid(
                row=index % rows_per_column, column=index // rows_per_column,
                sticky="w", padx=(8, 16), pady=2,
            )
            checkbox.bind("<MouseWheel>", self.on_mousewheel)
            checkbox.bind(
                "<Double-Button-1>",
                lambda event, selected=column, name=label: self.select_only_field(selected, name),
            )

        tk.Label(
            self, textvariable=self.status_var, background="white", foreground="#667080",
            font=("Segoe UI", 10), wraplength=560, justify="left",
        ).grid(row=4, column=0, sticky="w", pady=(10, 12))

        buttons = tk.Frame(self, background="white")
        buttons.grid(row=5, column=0, sticky="ew")
        # tk.Button(
        #     buttons, text="Recargar", command=self.load_data, background="#1266cb",
        #     activebackground="#0f55aa", foreground="white", activeforeground="white",
        #     font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
        #     padx=18, pady=8, cursor="hand2",
        # ).pack(side="left")
        tk.Button(
            buttons, text="Cancelar", command=self._cancel, background="#e3262d",
            activebackground="#c11e25", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        ).pack(side="right")
        self.save_button = tk.Button(
            buttons, text="Guardar", command=self.save, background="#169b19",
            activebackground="#117b14", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        )
        self.save_button.pack(side="right", padx=(0, 8))
        self.load_data()

    def change_mode(self, update_status=True):
        select_all = self.selection_mode.get() == "all"
        for column, variable in self._field_vars.items():
            if select_all:
                variable.set(True)
            elif update_status:
                variable.set(False)
            self._field_checks[column].configure(
                state="disabled" if select_all else "normal"
            )
        if update_status:
            self.status_var.set(
                "Todos los datos están seleccionados. Pulsa Guardar para conservarlos."
                if select_all else "Selección habilitada. Puedes marcar o desmarcar datos."
            )

    def update_option_area(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        height = max(44, min(self.options_frame.winfo_reqheight(), 240))
        if int(self.canvas.cget("height")) != height:
            self.canvas.configure(height=height)
            self.event_generate("<<ConfigContentChanged>>")

    def load_data(self):
        try:
            selected = set(self._conexion.get_data_file())
        except Exception as error:
            self._loaded = False
            self.save_button.configure(state="disabled")
            self.status_var.set("No se pudo cargar la configuración. Pulsa Recargar para reintentar.")
            messagebox.showerror("Error al consultar los datos", str(error), parent=self)
            return
        for column, variable in self._field_vars.items():
            variable.set(column in selected)
        all_selected = all(variable.get() for variable in self._field_vars.values())
        self.selection_mode.set("all" if all_selected else "selection")
        self.change_mode(update_status=False)
        self._loaded = True
        self.save_button.configure(state="normal")
        self.status_var.set(
            "Configuración cargada. Todos los datos están seleccionados."
            if all_selected else "Configuración cargada. Puedes seleccionar varios datos."
        )
        self.after_idle(self.update_option_area)

    def save(self):
        if not self._loaded:
            return
        selected = [column for column, variable in self._field_vars.items() if variable.get()]
        try:
            self._conexion.save_data_file(selected)
        except Exception as error:
            self.status_var.set("Los cambios no se guardaron. Puedes corregirlos o reintentar.")
            messagebox.showerror("Error al guardar los datos", str(error), parent=self)
            return
        messagebox.showinfo(
            "Configuración guardada",
            "Los datos a exportar se guardaron correctamente."
            if selected else "No seleccionaste datos. Se guardaron todos los campos.",
            parent=self,
        )
        self.load_data()

    def select_only_field(self, selected, name):
        if self.selection_mode.get() == "all":
            return "break"
        for column, variable in self._field_vars.items():
            variable.set(column == selected)
        self.status_var.set(f"Se seleccionó únicamente '{name}'. Pulsa Guardar para conservarlo.")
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
