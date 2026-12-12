import customtkinter as ctk
import os
import sys
import tkinter as tk

from views.sidebar import Sidebar
from views import VIEWS
from theme import COLORS


# Get absolute path to resource, works for dev and for PyInstaller
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gestion Commerciale")
        self.geometry("1200x800")
        self.minsize(1000, 600)

        # Set window icon
        try:
            icon_path = resource_path("icon.png")
            self.iconphoto(True, tk.PhotoImage(file=icon_path))
        except Exception as e:
            print(f"Icon not found: {e}")

        # Set layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Build sidebar
        self.sidebar = Sidebar(self, on_navigate=self.show_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # Build content area
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew")

        self.current_view = None
        self.show_view("Accueil")

    def show_view(self, view_name):
        # Destroy current view if exists
        if self.current_view:
            self.current_view.destroy()

        # Load new view
        view_class = VIEWS.get(view_name)
        if view_class:
            self.current_view = view_class(self.content_frame)
            self.current_view.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = App()
    app.mainloop()