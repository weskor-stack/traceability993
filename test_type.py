import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import conexion

class TestType(tk.Frame):
    def __init__(self, parent, on_close=None):
        super().__init__(parent, background="white", padx=22, pady=18)

        self._conexion = conexion
        self._on_close = on_close if on_close is not None else self.winfo_toplevel().destroy
        self._test_vars = {}
        self._test_names = {}
        self._test_checks = {}
        self._loaded = False
        self._admin_window = None
        self.status_var = tk.StringVar(master=self)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        tk.Label(
            self, text="Pruebas que realizará la estación", background="white",
            foreground="#202020", font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            self, text="Al seleccionar HORNO se desmarcan las demás pruebas y viceversa. "
                       "Si no seleccionas ninguna, se activará PRESSFIT al guardar.",
            background="white", foreground="#667080", font=("Segoe UI", 10),
            wraplength=560, justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(6, 12))

        list_area = tk.Frame(self, background="white")
        list_area.grid(row=3, column=0, sticky="nsew")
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
        self.options_frame.bind("<Configure>", self.update_option_area)
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(self._canvas_window, width=event.width),
        )
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.options_frame.bind("<MouseWheel>", self.on_mousewheel)

        tk.Label(
            self, textvariable=self.status_var, background="white", foreground="#667080",
            font=("Segoe UI", 10), wraplength=560, justify="left",
        ).grid(row=4, column=0, sticky="w", pady=(10, 12))

        buttons = tk.Frame(self, background="white")
        buttons.grid(row=5, column=0, sticky="ew")
        tk.Button(
            buttons, text="Administrar", command=self.open_admin, background="#1266cb",
            activebackground="#0f55aa", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=18, pady=8, cursor="hand2",
        ).pack(side="left")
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
        self.load_tests()

    def open_admin(self):
        if self._admin_window is not None and self._admin_window.winfo_exists():
            self._admin_window.lift()
            self._admin_window.focus_set()
            return

        dialog = tk.Toplevel(self)
        self._admin_window = dialog
        dialog.title("Administrar pruebas")
        dialog.configure(background="white")
        dialog.transient(self.winfo_toplevel())
        dialog.resizable(False, False)
        icon_path = Path(__file__).resolve().parent / "favicon.ico"
        dialog.iconbitmap(str(icon_path))

        form = tk.Frame(dialog, background="white", padx=22, pady=18)
        form.pack(fill="both", expand=True)
        tk.Label(
            form, text="Agregar una nueva prueba", background="white",
            foreground="#202020", font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            form, text="Nombre de la prueba", background="white",
            foreground="#202020", font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(14, 4))

        name_var = tk.StringVar(master=dialog)

        def convert_to_uppercase(*args):
            text = name_var.get()
            uppercase_text = text.upper()

            if text != uppercase_text:
                name_var.set(uppercase_text)

        name_var.trace_add("write", convert_to_uppercase)

        entry = tk.Entry(
            form,
            textvariable=name_var,
            width=36,
            font=("Segoe UI", 11),
        )
        entry.pack(fill="x")
    
        tk.Label(
            form, text="",
            background="white", foreground="#667080", font=("Segoe UI", 10),
            wraplength=360, justify="left",
        ).pack(anchor="w", pady=(10, 16))
        buttons = tk.Frame(form, background="white")
        buttons.pack(fill="x")
        tk.Button(
            buttons, text="Cancelar", command=dialog.destroy, background="#e3262d",
            activebackground="#c11e25", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=20, pady=8, cursor="hand2",
        ).pack(side="right")
        tk.Button(
            buttons, text="Guardar", command=lambda: self.save_new_test(dialog, name_var),
            background="#169b19", activebackground="#117b14", foreground="white",
            activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat",
            borderwidth=0, padx=20, pady=8, cursor="hand2",
        ).pack(side="right", padx=(0, 8))
        dialog.bind("<Return>", lambda event: self.save_new_test(dialog, name_var))
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        dialog.wait_visibility()
        dialog.grab_set()
        entry.focus_set()

    def save_new_test(self, dialog, name_var):
        name = name_var.get().strip()
        try:
            self._conexion.add_test_type(name)
        except Exception as error:
            messagebox.showerror("Error al agregar la prueba", str(error), parent=dialog)
            return

        dialog.destroy()
        self._admin_window = None
        self.load_tests()
        if self._loaded:
            messagebox.showinfo(
                "Prueba registrada", f"Se agregó '{name}' a las pruebas.", parent=self,
            )

    def update_option_area(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        height = max(44, min(self.options_frame.winfo_reqheight(), 240))
        if int(self.canvas.cget("height")) != height:
            self.canvas.configure(height=height)
            self.event_generate("<<ConfigContentChanged>>")

    def load_tests(self):
        try:
            rows = self._conexion.get_test_types()
        except Exception as error:
            self._loaded = False
            self.save_button.configure(state="disabled")
            self.status_var.set("No se pudieron cargar las pruebas. Cierra y vuelve a abrir el configurador para reintentar.")
            messagebox.showerror("Error al consultar las pruebas", str(error), parent=self)
            return

        for widget in self.options_frame.winfo_children():
            widget.destroy()
        self._test_vars.clear()
        self._test_names.clear()
        self._test_checks.clear()

        normal_count = sum(
            str(name or "").strip().upper() != "HORNO" for _, name, _ in rows
        )
        rows_per_column = max(1, (normal_count + 1) // 2)
        if normal_count and normal_count < len(rows):
            tk.Frame(self.options_frame, background="#dfe4eb", width=1).grid(
                row=0, column=2, rowspan=rows_per_column, sticky="ns", padx=(8, 16),
            )
        normal_index = 0
        horno_index = 0
        for test_id, name, status_id in rows:
            variable = tk.BooleanVar(master=self, value=status_id == 1)
            self._test_vars[test_id] = variable
            self._test_names[test_id] = str(name or "").strip().upper()
            checkbox = tk.Checkbutton(
                self.options_frame, text=name or f"Prueba {test_id}", variable=variable,
                command=lambda selected_id=test_id: self.update_selection(selected_id),
                background="white", activebackground="white",
                selectcolor="white", foreground="#202020", activeforeground="#1764bf",
                disabledforeground="#667080", font=("Segoe UI", 11), anchor="w",
                padx=6, pady=5, cursor="hand2",
            )
            self._test_checks[test_id] = checkbox
            if self._test_names[test_id] == "HORNO":
                checkbox.grid(row=horno_index, column=3, sticky="nw", padx=(0, 8), pady=2)
                horno_index += 1
            else:
                checkbox.grid(
                    row=normal_index % rows_per_column, column=normal_index // rows_per_column,
                    sticky="w", padx=(8, 24), pady=2,
                )
                normal_index += 1
            checkbox.bind("<MouseWheel>", self.on_mousewheel)

        self._loaded = bool(rows)
        self.save_button.configure(state="normal" if rows else "disabled")
        used_default = False
        if rows and not any(variable.get() for variable in self._test_vars.values()):
            pressfit_ids = [
                test_id for test_id, name in self._test_names.items() if name == "PRESSFIT"
            ]
            if len(pressfit_ids) == 1:
                self._test_vars[pressfit_ids[0]].set(True)
                used_default = True

        self.update_selection()
        if used_default:
            self.status_var.set("PRESSFIT preseleccionado. Pulsa Guardar para conservarlo.")
        self.canvas.yview_moveto(0)
        self.after_idle(self.update_option_area)

    def update_selection(self, selected_id=None):
        if selected_id is not None and self._test_vars[selected_id].get():
            is_horno = self._test_names[selected_id] == "HORNO"
            for test_id, variable in self._test_vars.items():
                if test_id != selected_id and (is_horno or self._test_names[test_id] == "HORNO"):
                    variable.set(False)

        selected = {test_id for test_id, var in self._test_vars.items() if var.get()}
        horno_selected = any(self._test_names[test_id] == "HORNO" for test_id in selected)

        if not self._test_vars:
            message = "No hay tipos de prueba registrados en test_type."
        elif horno_selected and len(selected) > 1:
            message = "HORNO está combinado con otras pruebas. Desmarca las opciones incompatibles antes de guardar."
        elif horno_selected:
            message = "HORNO seleccionado. Al marcar otra prueba se desmarcará HORNO."
        elif selected:
            message = "Puedes combinar pruebas. Al marcar HORNO se desmarcarán las demás."
        else:
            message = "Sin selección. Puedes elegir una prueba; al guardar se activará PRESSFIT por defecto."
        self.status_var.set(message)

    def save(self):
        if not self._loaded:
            return
        selected_ids = [test_id for test_id, var in self._test_vars.items() if var.get()]
        try:
            self._conexion.save_test_types(selected_ids)
        except Exception as error:
            self.status_var.set("Los cambios no se guardaron. Puedes corregirlos o reintentar.")
            messagebox.showerror("Error al guardar las pruebas", str(error), parent=self)
            return
        messagebox.showinfo(
            "Configuración guardada",
            "Las pruebas de la estación se guardaron correctamente."
            if selected_ids else "No seleccionaste pruebas. Se activó PRESSFIT de forma predeterminada.",
            parent=self,
        )
        self.load_tests()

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
