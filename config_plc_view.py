import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys
import test_type
from PIL import Image, ImageTk
import config_measurement

class ConfigPLCView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, background="#f3f3f3")
        self.pack(fill="both", expand=True)

        header = tk.Frame(self, background="#1764bf", padx=26, pady=20)
        header.pack(fill="x")
        tk.Label(
            header, text="⚙️ Configuración de pruebas", font=("Segoe UI", 28, "bold"),
            background="#1764bf", foreground="white",
        ).pack(anchor="w")

        # tk.Label(
        #     header, text="Configuración de las pruebas de la estación.",
        #     font=("Segoe UI", 10), background="#1764bf", foreground="white",
        # ).pack(anchor="w", pady=(8, 0))

        body = tk.Frame(self, background="#f3f3f3", padx=20, pady=18)
        body.pack(fill="both", expand=True)
        style = ttk.Style(self)
        style.configure("ConfigPLC.TNotebook", background="#f3f3f3", borderwidth=0)
        style.configure("ConfigPLC.TNotebook.Tab", padding=(18, 8), font=("Segoe UI", 10))
        style.map("ConfigPLC.TNotebook.Tab", foreground=[("selected", "#1764bf")])
        self.notebook = ttk.Notebook(body, style="ConfigPLC.TNotebook")
        self.notebook.pack(fill="both", expand=True)
        self.test_panel = test_type.TestType(
            self.notebook, on_close=parent.winfo_toplevel().destroy,
        )
        self.notebook.add(self.test_panel, text="Tipos de prueba")
        self.measurement_panel = config_measurement.ConfigMeasurement(
            self.notebook, on_close=parent.winfo_toplevel().destroy,
        )
        self.notebook.add(self.measurement_panel, text="Mediciones")

        self._resize_job = None
        self.notebook.bind("<<NotebookTabChanged>>", self.schedule_resize, add="+")
        self.test_panel.bind("<<ConfigContentChanged>>", self.schedule_resize, add="+")
        self.measurement_panel.bind("<<ConfigContentChanged>>", self.schedule_resize, add="+")
        self.schedule_resize()

    def schedule_resize(self, event=None):
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after_idle(self.adjust_window_size)

    def adjust_window_size(self):
        self._resize_job = None
        window = self.winfo_toplevel()
        if window.state() != "normal":
            return
        selected = self.notebook.select()
        if not selected:
            return
        panel = self.nametowidget(selected)
        self.update_idletasks()
        self.notebook.configure(width=panel.winfo_reqwidth(), height=panel.winfo_reqheight())
        self.update_idletasks()

        width = min(max(660, self.winfo_reqwidth()), max(1, window.winfo_screenwidth() - 80))
        height = min(self.winfo_reqheight(), max(1, window.winfo_screenheight() - 50))
        window.minsize(width, height)
        window.geometry(f"{width}x{height}")

def set_window_icon(window):
    candidates = [Path(__file__).resolve().parent / "favicon.ico"]
    if getattr(sys, "frozen", False):
        candidates.append(Path(sys.executable).resolve().parent / "favicon.ico")
    icon_path = next((path for path in candidates if path.is_file()), None)
    if icon_path is None:
        return
    try:
        window.iconbitmap(str(icon_path))
    except tk.TclError:
        try:
            with Image.open(icon_path) as source:
                window._config_icon = ImageTk.PhotoImage(source.copy(), master=window)
            window.iconphoto(True, window._config_icon)
        except (ImportError, OSError, tk.TclError):
            pass

def abrir_config_plc_view(parent=None):
    """Abre el configurador solo o como ventana secundaria de una aplicación."""
    window = tk.Toplevel(parent) if parent is not None else tk.Tk()
    window.title("Configuración PLC")
    window.configure(background="#f3f3f3")
    set_window_icon(window)
    ConfigPLCView(window)
    return window

if __name__ == "__main__":
    app = abrir_config_plc_view()
    app.mainloop()
