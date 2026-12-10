import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys
import config_path
from PIL import Image, ImageTk
import export_file
import data_file
import config_general

class ConfigView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, background="#f3f3f3")
        self.pack(fill="both", expand=True)

        header = tk.Frame(self, background="#1764bf", padx=26, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="⚙️ Configuración", font=("Segoe UI", 30, "bold"), background="#1764bf", foreground="white",).pack(anchor="w")
        tk.Label(header, text="",font=("Segoe UI", 1), background="#1764bf", foreground="white",).pack(anchor="w", pady=(8, 0))

        body = tk.Frame(self, background="#f3f3f3", padx=20, pady=18)
        body.pack(fill="both", expand=True)

        # Estilos específicos: no modifican los controles de otras ventanas.
        style = ttk.Style(self)
        style.configure("ConfigView.TNotebook", background="#f3f3f3", borderwidth=0)
        style.configure("ConfigView.TNotebook.Tab", padding=(18, 8), font=("Segoe UI", 10),)
        style.map("ConfigView.TNotebook.Tab", foreground=[("selected", "#1764bf")],)
        self.notebook = ttk.Notebook(body, style="ConfigView.TNotebook")
        self.notebook.pack(fill="both", expand=True)

        self.path_tab = config_path.ConfigPath(self.notebook, on_close=parent.winfo_toplevel().destroy)
        self.notebook.add(self.path_tab, text="Ruta de archivos")

        self.export_tab = export_file.ExportFile(self.notebook, on_close=parent.winfo_toplevel().destroy)
        self.notebook.add(self.export_tab, text="Exportación de archivos")

        self.data_tab = data_file.DataFile(self.notebook, on_close=parent.winfo_toplevel().destroy)
        self.notebook.add(self.data_tab, text="Datos a exportar")

        self.general_tab = config_general.ConfiguradorUI(
            self.notebook,
            on_close=parent.winfo_toplevel().destroy,
        )
        self.notebook.add(
            self.general_tab,
            text="Configuración general",
        )

        # Futuras pestañas

        self._resize_job = None
        self.notebook.bind("<<NotebookTabChanged>>", self.schedule_resize, add="+")
        self.export_tab.bind("<<ConfigContentChanged>>", self.schedule_resize, add="+")
        self.data_tab.bind("<<ConfigContentChanged>>", self.schedule_resize, add="+")
        self.schedule_resize()

    def schedule_resize(self, event=None):
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after_idle(self.adjust_window_size)

    def adjust_window_size(self):
        self._resize_job = None
        window = self.winfo_toplevel()
        # Conserva la elección del usuario si maximiza o minimiza la ventana.
        if window.state() != "normal":
            return

        selected = self.notebook.select()
        if not selected:
            return
        tab = self.nametowidget(selected)
        self.update_idletasks()
        self.notebook.configure(width=tab.winfo_reqwidth(), height=tab.winfo_reqheight())
        self.update_idletasks()

        available_width = max(1, window.winfo_screenwidth() - 80)
        available_height = max(1, window.winfo_screenheight() - 100)
        width = min(max(660, self.winfo_reqwidth()), available_width)
        height = min(self.winfo_reqheight(), available_height)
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

def abrir_config_view(parent=None):
    window = tk.Toplevel(parent) if parent is not None else tk.Tk()
    window.title("Configuración")
    window.configure(background="#f3f3f3")
    set_window_icon(window)
    ConfigView(window)
    return window

if __name__ == "__main__":
    app = abrir_config_view()
    app.mainloop()