"""Main dashboard for Adeeb Management System."""
import tkinter as tk
from tkinter import ttk

from app.ui.people_manager import PeopleManagerWindow


class AdeebApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Adeeb Management System")
        self.geometry("1050x680")
        self.minsize(850, 550)
        self.configure(bg="#f3f5f8")
        self._build_layout()

    def _build_layout(self) -> None:
        header = tk.Frame(self, bg="#142b4a", height=82)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header, text="ADEEB MANAGEMENT SYSTEM", bg="#142b4a",
            fg="white", font=("Segoe UI", 19, "bold")
        ).pack(side="left", padx=24, pady=20)
        tk.Label(
            header, text="Offline Desktop Application", bg="#142b4a",
            fg="#d8e2ef", font=("Segoe UI", 10)
        ).pack(side="right", padx=24)

        body = tk.Frame(self, bg="#f3f5f8")
        body.pack(fill="both", expand=True, padx=24, pady=24)
        tk.Label(
            body, text="Dashboard", bg="#f3f5f8", fg="#172b45",
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", pady=(0, 16))

        modules = [
            ("Students", "Student records, admission and photos", "students"),
            ("Parents / Guardians", "Guardian contacts and relationships", "guardians"),
            ("Teachers", "Teacher records and photos", "teachers"),
        ]
        cards = tk.Frame(body, bg="#f3f5f8")
        cards.pack(fill="x")
        for title, description, kind in modules:
            card = tk.Frame(
                cards, bg="white", highlightthickness=1,
                highlightbackground="#dce3ec", padx=18, pady=18
            )
            card.pack(side="left", fill="both", expand=True, padx=6, pady=6)
            tk.Label(
                card, text=title, bg="white", fg="#142b4a",
                font=("Segoe UI", 13, "bold")
            ).pack(anchor="w")
            tk.Label(
                card, text=description, bg="white", fg="#65758b",
                font=("Segoe UI", 9), wraplength=190, justify="left"
            ).pack(anchor="w", pady=(8, 12))
            ttk.Button(
                card, text="Open Management",
                command=lambda selected=kind: PeopleManagerWindow(self, selected)
            ).pack(anchor="w")

        tk.Label(
            body, text="Other modules will be added in the next development stages.",
            bg="#f3f5f8", fg="#65758b", font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(24, 0))


def run_app() -> None:
    app = AdeebApp()
    app.mainloop()
