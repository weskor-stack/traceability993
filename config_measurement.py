"""Configuración de mediciones. Todas las consultas se realizan en conexion.py."""

import tkinter as tk
from tkinter import ttk, messagebox
from collections import Counter


class ConfigMeasurement(tk.Frame):
    EDITABLE_COLUMNS = ("key", "name", "description")
    COLUMNS = (*EDITABLE_COLUMNS, "test_type")

    def __init__(self, parent, on_close=None):
        super().__init__(parent, background="white", padx=22, pady=18)
        import conexion

        self._conexion = conexion
        self._on_close = on_close if on_close is not None else self.winfo_toplevel().destroy
        self._loaded = False
        self._test_types_loaded = False
        self._horno_active = False
        self._rows = {}
        self._original_rows = {}
        self._measurement_test_type_names = {}
        self._measurement_test_type_ids = {}
        self._editor = None
        self._editing_cell = None
        self._editor_var = None
        self._editor_trace = None
        self._editor_test_type_ids = {}
        self._editor_original_text = ""
        self._editor_type_selection_changed = False
        self._finishing_edit = False
        self.status_var = tk.StringVar(master=self)
        self.key_var = tk.StringVar(master=self)
        self.name_var = tk.StringVar(master=self)
        self.description_var = tk.StringVar(master=self)
        self.test_type_var = tk.StringVar(master=self)
        self._test_type_ids = {}
        self.search_var = tk.StringVar(master=self)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        heading = tk.Frame(self, background="white")
        heading.grid(row=0, column=0, sticky="ew")
        tk.Label(
            heading, text="Configuración de mediciones", background="white",
            foreground="#202020", font=("Segoe UI", 11, "bold"),
        ).pack(side="left")
        search_area = tk.Frame(heading, background="white")
        search_area.pack(side="right", padx=(20, 0))
        tk.Label(
            search_area, text="Buscar:", background="white", foreground="#667080",
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(0, 6))
        self.search_entry = ttk.Entry(
            search_area, textvariable=self.search_var, width=22, font=("Segoe UI", 10),
        )
        self.search_entry.pack(side="left")
        self.clear_search_button = tk.Button(
            search_area, text="×", command=lambda: self.search_var.set(""),
            background="white", activebackground="#f3f3f3", foreground="#667080",
            font=("Segoe UI", 11), relief="flat", borderwidth=0, padx=6, cursor="hand2",
        )
        self.clear_search_button.pack(side="left", padx=(4, 0))
        tk.Label(
            self, text="Para editar un registro, "
                       "haz doble clic en una celda: el cambio se guarda al pulsar Enter o salir del campo.",
            background="white", foreground="#667080", font=("Segoe UI", 10),
            wraplength=640, justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(6, 12))

        form = tk.Frame(
            self, background="#f5f8fc", padx=16, pady=14,
            highlightthickness=1, highlightbackground="#e0e8f2",
        )
        form.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(2, weight=2)
        form.columnconfigure(3, weight=1)
        tk.Label(
            form, text="Agregar medición", background="#f5f8fc", foreground="#294562",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))
        self._form_entries = []
        for column, (label, variable, width) in enumerate((
            ("Identificador *", self.key_var, 12),
            ("Nombre *", self.name_var, 23),
            ("Descripción", self.description_var, 30),
        )):
            gap = (0, 14)
            tk.Label(
                form, text=label, background="#f5f8fc", foreground="#52677f",
                font=("Segoe UI", 10),
            ).grid(row=1, column=column, sticky="w", padx=gap, pady=(0, 6))
            entry = ttk.Entry(
                form, textvariable=variable, font=("Segoe UI", 10), width=width,
                style="ConfigMeasurement.TEntry",
            )
            entry.grid(row=2, column=column, sticky="ew", padx=gap)
            self._form_entries.append(entry)
        tk.Label(
            form, text="Tipo de prueba *", background="#f5f8fc", foreground="#52677f",
            font=("Segoe UI", 10),
        ).grid(row=1, column=3, sticky="w", pady=(0, 6))
        self.test_type_combo = ttk.Combobox(
            form, textvariable=self.test_type_var, state="readonly", width=18,
            font=("Segoe UI", 10), postcommand=self.load_active_test_types,
            style="ConfigMeasurement.TCombobox",
        )
        self.test_type_combo.grid(row=2, column=3, sticky="ew")
        tk.Label(
            form, text="* Campos obligatorios", background="#f5f8fc", foreground="#7a8ba0",
            font=("Segoe UI", 9),
        ).grid(row=3, column=0, columnspan=4, sticky="w", pady=(10, 0))

        table_area = tk.Frame(self, background="white")
        table_area.grid(row=3, column=0, sticky="nsew")
        table_area.columnconfigure(0, weight=1)
        table_area.rowconfigure(0, weight=1)
        style = ttk.Style(self)
        style.configure("ConfigMeasurement.TEntry", padding=(8, 7), foreground="#203650")
        style.configure("ConfigMeasurement.TCombobox", padding=(8, 7))
        style.configure("ConfigMeasurement.Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("ConfigMeasurement.Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.tree = ttk.Treeview(
            table_area, columns=self.COLUMNS, show="headings", selectmode="browse",
            style="ConfigMeasurement.Treeview", height=8,
        )
        for column, title, width in (
            ("key", "Identificador", 130),
            ("name", "Nombre", 190),
            ("description", "Descripción", 320),
            ("test_type", "Tipo de prueba", 180),
        ):
            self.tree.heading(column, text=title)
            self.tree.column(column, width=width, minwidth=80, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(table_area, orient="vertical", command=self.scroll_y)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(table_area, orient="horizontal", command=self.scroll_x)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.bind("<Double-Button-1>", self.edit_cell)
        self.tree.bind("<<TreeviewSelect>>", self.selection_changed)
        self.tree.bind("<MouseWheel>", self.finish_edit_for_event, add="+")
        self.tree.bind("<Configure>", self.finish_edit_for_event, add="+")

        tk.Label(
            self, textvariable=self.status_var, background="white", foreground="#667080",
            font=("Segoe UI", 10), wraplength=640, justify="left",
        ).grid(row=4, column=0, sticky="w", pady=(10, 12))
        buttons = tk.Frame(self, background="white")
        buttons.grid(row=5, column=0, sticky="ew")
        self.delete_button = tk.Button(
            buttons, text="Eliminar", command=self.delete_selected, state="disabled",
            background="#e3262d", activebackground="#c11e25", foreground="white",
            activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat",
            borderwidth=0, padx=18, pady=8, cursor="hand2",
        )
        self.delete_button.pack(side="left")
        tk.Button(
            buttons, text="Cancelar", command=self._cancel, background="#e3262d",
            activebackground="#c11e25", foreground="white", activeforeground="white",
            font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0,
            padx=24, pady=8, cursor="hand2",
        ).pack(side="right")
        self.save_button = tk.Button(
            buttons, text="Guardar", command=self.save, state="disabled",
            background="#169b19", activebackground="#117b14", foreground="white",
            activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat",
            borderwidth=0, padx=24, pady=8, cursor="hand2",
        )
        self.save_button.pack(side="right", padx=(0, 8))
        for variable in (self.key_var, self.name_var, self.description_var):
            variable.trace_add("write", lambda *args, field=variable: self.form_changed(field))
        self.test_type_var.trace_add("write", self.update_buttons)
        self.search_var.trace_add("write", self.filter_measurements)
        self.bind("<Map>", self.refresh_configuration, add="+")
        self.refresh_configuration()

    def uppercase_text(self, variable):
        text = variable.get()
        uppercase = text.upper()
        if text != uppercase:
            variable.set(uppercase)

    def form_changed(self, variable):
        self.uppercase_text(variable)
        self.update_buttons()

    def refresh_configuration(self, event=None):
        if event is not None and event.widget is not self:
            return
        self.finish_edit(cancel=True)
        if self.load_active_test_types(reload_measurements=False):
            self.load_measurements()

    def clear_measurements(self):
        self.finish_edit(cancel=True)
        self._loaded = False
        self._rows.clear()
        self._original_rows.clear()
        self._measurement_test_type_names.clear()
        self._measurement_test_type_ids.clear()
        self.render_measurements()

    def load_active_test_types(self, event=None, reload_measurements=True):
        if event is not None and event.widget is not self:
            return False
        selected_id = self._test_type_ids.get(self.test_type_var.get())
        was_horno_active = self._horno_active
        were_test_types_loaded = self._test_types_loaded
        try:
            rows = self._conexion.get_active_test_types()
        except Exception as error:
            self._test_types_loaded = False
            self._test_type_ids.clear()
            self.test_type_combo.configure(values=())
            self.test_type_var.set("")
            self.clear_measurements()
            self.status_var.set("No se pudieron cargar los tipos de prueba activos. Vuelve a abrir la lista para reintentar.")
            messagebox.showerror("Error al consultar los tipos de prueba", str(error), parent=self)
            return False

        self._test_types_loaded = True
        self._horno_active = any(str(name or "").strip().upper() == "HORNO" for test_id, name in rows)
        labels = [str(name or f"Prueba {test_id}") for test_id, name in rows]
        counts = Counter(labels)
        self._test_type_ids = {
            (f"{label} ({test_id})" if counts[label] > 1 else label): test_id
            for (test_id, name), label in zip(rows, labels)
        }
        self.test_type_combo.configure(values=tuple(self._test_type_ids))
        self.test_type_var.set(next(
            (label for label, test_id in self._test_type_ids.items() if test_id == selected_id),
            "",
        ))
        if self._horno_active:
            self.clear_measurements()
        elif reload_measurements and (was_horno_active or not were_test_types_loaded):
            self.load_measurements()
        self.update_buttons()
        return True

    def load_measurements(self):
        self.finish_edit(cancel=True)
        if self._horno_active or not self._test_types_loaded:
            self.clear_measurements()
            return
        try:
            rows = self._conexion.get_measurements()
            measurements = [
                (measurement_id, key, name, description, test_type_name, test_type_id)
                for measurement_id, key, name, description, test_type_name, test_type_id in rows
            ]
        except Exception as error:
            self.clear_measurements()
            self.status_var.set("No se pudieron cargar las mediciones. Vuelve a abrir el configurador para reintentar.")
            messagebox.showerror("Error al consultar las mediciones", str(error), parent=self)
            return

        self._rows.clear()
        self._original_rows.clear()
        self._measurement_test_type_names.clear()
        self._measurement_test_type_ids.clear()
        for measurement_id, key, name, description, test_type_name, test_type_id in measurements:
            values = (key or "", name or "", description or "")
            self._rows[measurement_id] = values
            self._original_rows[measurement_id] = values
            self._measurement_test_type_names[measurement_id] = test_type_name or "Sin asignar"
            self._measurement_test_type_ids[measurement_id] = test_type_id
        self._loaded = True
        self.render_measurements()
        self.after_idle(lambda: self.event_generate("<<ConfigContentChanged>>"))

    def filter_measurements(self, *args):
        self.uppercase_text(self.search_var)
        if not self.finish_edit():
            return
        if self._loaded:
            self.render_measurements()

    def render_measurements(self):
        selection = self.tree.selection()
        query = self.search_var.get().strip().casefold()
        for item in self.tree.get_children():
            self.tree.delete(item)
        if not self._horno_active and self._test_types_loaded:
            for measurement_id, values in self._rows.items():
                display_values = (*values, self._measurement_test_type_names[measurement_id])
                if not query or any(query in str(value).casefold() for value in display_values):
                    self.tree.insert("", "end", iid=str(measurement_id), values=display_values)
        for item in selection:
            if self.tree.exists(item):
                self.tree.selection_set(item)
        self.update_buttons()

    def pending_changes(self):
        return [
            (measurement_id, *values)
            for measurement_id, values in self._rows.items()
            if values != self._original_rows[measurement_id]
        ]

    def update_buttons(self, *args):
        enabled = self._test_types_loaded and not self._horno_active
        for entry in self._form_entries:
            entry.configure(state="normal" if enabled else "disabled")
        self.test_type_combo.configure(state="readonly" if enabled else "disabled")
        self.search_entry.configure(state="normal" if enabled else "disabled")
        self.clear_search_button.configure(state="normal" if enabled else "disabled")
        form_values = (self.key_var.get().strip(), self.name_var.get().strip(),
                       self.description_var.get().strip())
        selected_test_type = self._test_type_ids.get(self.test_type_var.get())
        complete_form = bool(form_values[0] and form_values[1] and selected_test_type is not None)
        incomplete_form = any(form_values) and not complete_form
        pending = self.pending_changes()
        can_save = enabled and self._loaded and not incomplete_form and (complete_form or bool(pending))
        self.save_button.configure(state="normal" if can_save else "disabled")
        self.delete_button.configure(
            state="normal" if enabled and self._loaded and self.tree.selection() else "disabled"
        )
        if self._horno_active:
            self.status_var.set("HORNO está activo. La configuración de mediciones está deshabilitada.")
        elif self._loaded:
            if incomplete_form:
                message = "Completa Identificador, Nombre y Tipo de prueba para agregar la nueva medición."
            elif pending or complete_form:
                message = "Hay cambios pendientes. Pulsa Guardar para conservarlos."
            elif not self._test_type_ids:
                message = "No hay tipos de prueba activos. Activa y guarda una prueba en la pestaña Tipos de prueba."
            else:
                message = f"{len(self._rows)} mediciones disponibles."
            if self.search_var.get().strip():
                message = f"{len(self.tree.get_children())} de {len(self._rows)} mediciones visibles. " + message
            self.status_var.set(message)

    def selection_changed(self, event=None):
        if self._editor is not None and str(self._editing_cell[0]) not in self.tree.selection():
            if not self.finish_edit():
                return
        self.update_buttons()

    def finish_edit_for_event(self, event=None):
        if not self.finish_edit():
            return "break"

    def scroll_y(self, *args):
        if not self.finish_edit():
            return
        self.tree.yview(*args)

    def scroll_x(self, *args):
        if not self.finish_edit():
            return
        self.tree.xview(*args)

    def edit_cell(self, event):
        if self._horno_active or not self._test_types_loaded or not self._loaded:
            return
        if self.tree.identify_region(event.x, event.y) != "cell":
            return
        if not self.finish_edit():
            return "break"
        item = self.tree.identify_row(event.y)
        column = self.tree.identify_column(event.x)
        if not item or not column:
            return
        index = int(column[1:]) - 1
        bounds = self.tree.bbox(item, column)
        if not bounds or index not in range(len(self.COLUMNS)):
            return "break"
        type_column = index == self.COLUMNS.index("test_type")
        if type_column:
            if not self.load_active_test_types() or self._horno_active or not self._loaded:
                return "break"
            if not self._test_type_ids:
                self.status_var.set("Activa y guarda un tipo de prueba antes de cambiar la asociación.")
                return "break"
        self.tree.selection_set(item)
        self.tree.focus(item)
        self._editing_cell = (int(item), index)
        self._editor_type_selection_changed = False
        if type_column:
            self._editor_test_type_ids = dict(self._test_type_ids)
            current_id = self._measurement_test_type_ids[int(item)]
            self._editor_original_text = next(
                (label for label, test_id in self._editor_test_type_ids.items() if test_id == current_id),
                self._measurement_test_type_names[int(item)],
            )
            self._editor_var = tk.StringVar(master=self, value=self._editor_original_text)
            self._editor_trace = None
            self._editor = ttk.Combobox(
                self.tree, textvariable=self._editor_var, state="readonly",
                values=tuple(self._editor_test_type_ids), font=("Segoe UI", 10),
            )
            self._editor.bind("<<ComboboxSelected>>", self.test_type_selected)
            self._editor.bind("<FocusOut>", self.type_editor_focus_out)
        else:
            self._editor_var = tk.StringVar(master=self, value=self._rows[int(item)][index].upper())
            self._editor_trace = self._editor_var.trace_add(
                "write", lambda *args: self.uppercase_text(self._editor_var),
            )
            self._editor = ttk.Entry(self.tree, textvariable=self._editor_var, font=("Segoe UI", 10))
            self._editor.select_range(0, "end")
            self._editor.bind("<FocusOut>", lambda event: self.finish_edit())
        self._editor.place(x=bounds[0], y=bounds[1], width=bounds[2], height=bounds[3])
        self._editor.focus_set()
        self._editor.bind("<Return>", self.finish_edit_key)
        self._editor.bind("<Escape>", self.finish_edit_key)
        if type_column:
            self.after_idle(lambda editor=self._editor: self.open_type_dropdown(editor))
        return "break"

    def open_type_dropdown(self, editor):
        if self._editor is editor and editor.winfo_exists() and not self._horno_active:
            editor.focus_set()
            editor.tk.call("ttk::combobox::Post", str(editor))

    def test_type_selected(self, event=None):
        if self._editor is not None:
            self._editor_type_selection_changed = True
            self.finish_edit()

    def type_editor_focus_out(self, event=None):
        editor = self._editor
        self.after_idle(lambda: self.finish_type_focus_out(editor))

    def finish_type_focus_out(self, editor):
        if editor is None or self._editor is not editor or not editor.winfo_exists():
            return
        # El menú del desplegable recibe el foco al abrirse: todavía no hay que cerrarlo.
        if editor.instate(("pressed",)):
            return
        focus_path = str(self.tk.call("focus"))
        if focus_path == str(editor) or focus_path.startswith(str(editor) + "."):
            return
        self.finish_edit()

    def finish_edit_key(self, event):
        self.finish_edit(cancel=event.keysym == "Escape")
        return "break"

    def finish_edit(self, cancel=False):
        if self._editor is None:
            return True
        if self._finishing_edit:
            return False
        self._finishing_edit = True
        try:
            editor = self._editor
            measurement_id, index = self._editing_cell
            saved = False
            if self._horno_active or measurement_id not in self._rows:
                cancel = True
            if not cancel:
                try:
                    if index == self.COLUMNS.index("test_type"):
                        changed = self._editor_type_selection_changed or editor.get() != self._editor_original_text
                        if changed:
                            test_type_id = self._editor_test_type_ids.get(editor.get())
                            if test_type_id is None:
                                raise ValueError("Selecciona un tipo de prueba activo de la lista.")
                            if test_type_id != self._measurement_test_type_ids[measurement_id]:
                                name = self._conexion.update_measurement_test_type(measurement_id, test_type_id)
                                self._measurement_test_type_ids[measurement_id] = test_type_id
                                self._measurement_test_type_names[measurement_id] = name
                                saved = True
                    else:
                        values = list(self._rows[measurement_id])
                        values[index] = editor.get()
                        values = tuple(value.strip().upper() for value in values)
                        if values != self._original_rows[measurement_id]:
                            self._conexion.save_measurements([(measurement_id, *values)])
                            self._original_rows[measurement_id] = values
                            saved = True
                        self._rows[measurement_id] = values
                except Exception as error:
                    self.status_var.set("El cambio no se guardó. Corrígelo o vuelve a intentarlo con Enter.")
                    messagebox.showerror("Error al actualizar la medición", str(error), parent=self)
                    if self._editor is editor and editor.winfo_exists():
                        self.tree.selection_set(str(measurement_id))
                        editor.focus_set()
                    return False
                self.tree.item(
                    str(measurement_id),
                    values=(*self._rows[measurement_id], self._measurement_test_type_names[measurement_id]),
                )

            self._editor = self._editing_cell = None
            if self._editor_trace is not None:
                self._editor_var.trace_remove("write", self._editor_trace)
            self._editor_var = self._editor_trace = None
            self._editor_test_type_ids.clear()
            self._editor_original_text = ""
            self._editor_type_selection_changed = False
            editor.destroy()
            self.tree.selection_remove(str(measurement_id))
            if self.search_var.get().strip():
                self.render_measurements()
            else:
                self.update_buttons()
            if saved:
                self.status_var.set("Medición actualizada automáticamente en la base de datos.")
            return True
        finally:
            self._finishing_edit = False

    def save(self):
        if not self.load_active_test_types() or self._horno_active:
            return
        if not self.finish_edit():
            return
        if not self._loaded:
            return
        new_values = (self.key_var.get().strip(), self.name_var.get().strip(),
                      self.description_var.get().strip())
        new_measurement = new_values if any(new_values) else None
        changes = self.pending_changes()
        if not changes and new_measurement is None:
            return
        test_type_id = self._test_type_ids.get(self.test_type_var.get())
        try:
            self._conexion.save_measurements(
                changes, new_measurement, test_type_id=test_type_id,
            )
        except Exception as error:
            self.status_var.set("Los cambios no se guardaron. Puedes corregirlos o reintentar.")
            messagebox.showerror("Error al guardar las mediciones", str(error), parent=self)
            return
        for variable in (self.key_var, self.name_var, self.description_var):
            variable.set("")
        self.test_type_var.set("")
        self.load_measurements()
        messagebox.showinfo("Configuración guardada", "Las mediciones se guardaron correctamente.", parent=self)

    def delete_selected(self):
        if not self.load_active_test_types() or self._horno_active:
            return
        if not self.finish_edit():
            return
        selection = self.tree.selection()
        if not self._loaded or not selection:
            return
        item = selection[0]
        measurement_id = int(item)
        key, name, _ = self._rows[measurement_id]
        if not messagebox.askyesno(
            "Eliminar medición", f"¿Deseas eliminar la medición '{key} - {name}'?", parent=self,
        ):
            return
        try:
            self._conexion.delete_measurement(measurement_id)
        except Exception as error:
            messagebox.showerror("Error al eliminar la medición", str(error), parent=self)
            return
        self.tree.delete(item)
        self._rows.pop(measurement_id)
        self._original_rows.pop(measurement_id)
        self._measurement_test_type_names.pop(measurement_id)
        self._measurement_test_type_ids.pop(measurement_id)
        self.render_measurements()

    def _cancel(self):
        self.finish_edit(cancel=True)
        self._on_close()
