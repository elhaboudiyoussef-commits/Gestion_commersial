import customtkinter as ctk
from theme import COLORS
from views import VIEWS
from views.sidebar import Sidebar


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Gestion Commerciale")
        self.geometry("1100x650")
        self.configure(fg_color=COLORS["bg_main"])

        self.current_view = None

        self.sidebar = Sidebar(self, on_navigate=self.show_view)
        self.sidebar.pack(side="left", fill="y")

        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg_main"], corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

        self.show_view("Accueil")

    def show_view(self, view_name):
        view_class = VIEWS.get(view_name)
        if view_class is None:
            return
        if self.current_view is not None:
            self.current_view.destroy()
        self.current_view = view_class(self.content)
        self.current_view.pack(fill="both", expand=True)


if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    ctk.set_default_color_theme("green")
    app = App()
    app.mainloop()