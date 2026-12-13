"""CRUD screens for students, guardians and teachers."""
from __future__ import annotations

import shutil
import sqlite3
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app.database import PROJECT_ROOT, get_connection

PHOTO_DIR = PROJECT_ROOT / "data" / "photos"
IMAGE_TYPES = [("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*.*")]

# Field metadata: (database column, label, widget type)
CONFIG = {
    "students": {
        "title": "Students",
        "table": "students",
        "pk": "student_id",
        "columns": ["student_id", "admission_no", "first_name", "last_name",
                    "father_name", "gender", "date_of_birth", "guardian_id",
                    "address", "photo_path"],
        "display": ["ID", "Admission No.", "First Name", "Last Name",
                    "Father Name", "Gender", "Date of Birth", "Guardian",
                    "Address", "Photo"],
        "search": ["admission_no", "first_name", "last_name", "father_name"],
        "fields": [
            ("admission_no", "Admission number", "entry"),
            ("first_name", "First name", "entry"),
            ("last_name", "Last name", "entry"),
            ("father_name", "Father name", "entry"),
            ("gender", "Gender", "gender"),
            ("date_of_birth", "Date of birth (YYYY-MM-DD)", "entry"),
            ("guardian_id", "Parent / guardian", "guardian"),
            ("address", "Address", "entry"),
            ("photo_path", "Photo", "photo"),
        ],
        "required": ["admission_no", "first_name", "father_name"],
    },
    "guardians": {
        "title": "Parents / Guardians",
        "table": "guardians",
        "pk": "guardian_id",
        "columns": ["guardian_id", "full_name", "phone", "relationship", "notes"],
        "display": ["ID", "Full Name", "Phone", "Relationship", "Notes"],
        "search": ["full_name", "phone", "relationship"],
        "fields": [
            ("full_name", "Full name", "entry"),
            ("phone", "Phone", "entry"),
            ("relationship", "Relationship to student", "entry"),
            ("notes", "Notes", "entry"),
        ],
        "required": ["full_name"],
    },
    "teachers": {
        "title": "Teachers",
        "table": "teachers",
        "pk": "teacher_id",
        "columns": ["teacher_id", "full_name", "phone", "email", "hire_date", "photo_path"],
        "display": ["ID", "Full Name", "Phone", "Email", "Hire Date", "Photo"],
        "search": ["full_name", "phone", "email"],
        "fields": [
            ("full_name", "Full name", "entry"),
            ("phone", "Phone", "entry"),
            ("email", "Email", "entry"),
            ("hire_date", "Hire date (YYYY-MM-DD)", "entry"),
            ("photo_path", "Photo", "photo"),
        ],
        "required": ["full_name"],
    },
}


class PersonForm(tk.Toplevel):
    """Add/edit dialog shared by the three people modules."""

    def __init__(self, parent, kind: str, record=None):
        super().__init__(parent)
        self.kind = kind
        self.config_data = CONFIG[kind]
        self.record = dict(record) if record else {}
        self.result = None
        self.variables = {}
        self.guardian_options = {}
        self.title(("Edit " if record else "Add ") + self.config_data["title"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        outer = ttk.Frame(self, padding=18)
        outer.pack(fill="both", expand=True)
        for row, (field, label, widget_type) in enumerate(self.config_data["fields"]):
            ttk.Label(outer, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=6)
            value = self.record.get(field)
            if widget_type == "gender":
                var = tk.StringVar(value=value or "")
                widget = ttk.Combobox(outer, textvariable=var,
                                      values=["", "Male", "Female"], state="readonly", width=32)
            elif widget_type == "guardian":
                var = tk.StringVar()
                widget = ttk.Combobox(outer, textvariable=var, state="readonly", width=32)
                self._load_guardians(widget, var, value)
            elif widget_type == "photo":
                var = tk.StringVar(value=value or "")
                holder = ttk.Frame(outer)
                holder.grid(row=row, column=1, sticky="ew", pady=6)
                ttk.Entry(holder, textvariable=var, width=25, state="readonly").pack(side="left")
                ttk.Button(holder, text="Browse...", command=lambda v=var: self._choose_photo(v)).pack(side="left", padx=5)
                self.variables[field] = var
                continue
            else:
                var = tk.StringVar(value=value or "")
                widget = ttk.Entry(outer, textvariable=var, width=35)
            widget.grid(row=row, column=1, sticky="ew", pady=6)
            self.variables[field] = var

        actions = ttk.Frame(outer)
        actions.grid(row=len(self.config_data["fields"]), column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(actions, text="Save", command=self._save).pack(side="left", padx=5)
        ttk.Button(actions, text="Cancel", command=self.destroy).pack(side="left", padx=5)
        self.bind("<Return>", lambda _event: self._save())
        self.update_idletasks()
        self.geometry(f"+{parent.winfo_rootx() + 80}+{parent.winfo_rooty() + 60}")

    def _load_guardians(self, widget, variable, selected_id):
        with get_connection() as con:
            rows = con.execute(
                "SELECT guardian_id, full_name, phone FROM guardians ORDER BY full_name"
            ).fetchall()
        labels = ["— No guardian selected —"]
        self.guardian_options = {"— No guardian selected —": None}
        for row in rows:
            label = f'{row["full_name"]} | {row["phone"] or "No phone"} | ID {row["guardian_id"]}'
            labels.append(label)
            self.guardian_options[label] = row["guardian_id"]
            if row["guardian_id"] == selected_id:
                variable.set(label)
        if not variable.get():
            variable.set(labels[0])
        widget["values"] = labels

    def _choose_photo(self, variable):
        selected = filedialog.askopenfilename(parent=self, title="Choose a photo", filetypes=IMAGE_TYPES)
        if not selected:
            return
        source = Path(selected)
        PHOTO_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid.uuid4().hex}{source.suffix.lower()}"
        destination = PHOTO_DIR / safe_name
        try:
            shutil.copy2(source, destination)
            variable.set(str(destination.relative_to(PROJECT_ROOT)))
        except OSError as exc:
            messagebox.showerror("Photo error", f"Could not copy the photo:\n{exc}", parent=self)

    def _save(self):
        values = {}
        for field, _label, widget_type in self.config_data["fields"]:
            raw = self.variables[field].get().strip()
            if widget_type == "guardian":
                raw = self.guardian_options.get(raw)
            elif widget_type == "photo" and raw:
                raw = raw
            elif raw == "":
                raw = None
            values[field] = raw

        missing = [field for field in self.config_data["required"] if not values.get(field)]
        if missing:
            messagebox.showwarning("Required fields", "Please fill in all required fields.", parent=self)
            return

        if self.kind == "students":
            gender = values.get("gender")
            if gender not in (None, "", "Male", "Female"):
                messagebox.showwarning("Invalid gender", "Choose Male or Female.", parent=self)
                return
            dob = values.get("date_of_birth")
            if dob and len(dob) != 10:
                messagebox.showwarning("Date format", "Use YYYY-MM-DD for date of birth.", parent=self)
                return

        self.result = values
        self.destroy()


class PeopleManagerWindow(tk.Toplevel):
    """Searchable CRUD window for one people category."""

    def __init__(self, parent, kind: str):
        super().__init__(parent)
        self.kind = kind
        self.config_data = CONFIG[kind]
        self.title(f'Adeeb Management System - {self.config_data["title"]}')
        self.geometry("1180x650")
        self.minsize(900, 500)
        self._build()
        self.refresh()

    def _build(self):
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)

        top = ttk.Frame(root)
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text=self.config_data["title"], font=("Segoe UI", 18, "bold")).pack(side="left")
        self.search_var = tk.StringVar()
        search = ttk.Entry(top, textvariable=self.search_var, width=34)
        search.pack(side="right", padx=(8, 0))
        ttk.Button(top, text="Search", command=self.refresh).pack(side="right")
        ttk.Button(top, text="Clear", command=self._clear_search).pack(side="right", padx=6)
        search.bind("<Return>", lambda _event: self.refresh())
        self.search_var.trace_add("write", lambda *_args: self.refresh())

        toolbar = ttk.Frame(root)
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Button(toolbar, text="Add New", command=self.add_record).pack(side="left", padx=(0, 6))
        ttk.Button(toolbar, text="Edit Selected", command=self.edit_record).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Delete Selected", command=self.delete_record).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Refresh", command=self.refresh).pack(side="left", padx=6)

        table_frame = ttk.Frame(root)
        table_frame.pack(fill="both", expand=True)
        columns = self.config_data["columns"]
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        for column, heading in zip(columns, self.config_data["display"]):
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=125, minwidth=85, anchor="w")
        self.tree.column(columns[0], width=55, minwidth=50, stretch=False)
        ybar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        xbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", lambda _event: self.edit_record())

        self.status_var = tk.StringVar()
        ttk.Label(root, textvariable=self.status_var).pack(anchor="w", pady=(8, 0))

    def _clear_search(self):
        self.search_var.set("")
        self.refresh()

    def refresh(self):
        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)

        cfg = self.config_data
        sql = f'SELECT {", ".join(cfg["columns"])} FROM {cfg["table"]}'
        params = []
        query = self.search_var.get().strip() if hasattr(self, "search_var") else ""
        if query:
            clauses = [f"{field} LIKE ?" for field in cfg["search"]]
            sql += " WHERE " + " OR ".join(clauses)
            params = [f"%{query}%"] * len(clauses)
        sql += f' ORDER BY {cfg["pk"]} DESC'

        try:
            with get_connection() as con:
                rows = con.execute(sql, params).fetchall()
            for row in rows:
                values = []
                for column in cfg["columns"]:
                    value = row[column]
                    if column == "guardian_id" and value:
                        with get_connection() as con:
                            guardian = con.execute(
                                "SELECT full_name FROM guardians WHERE guardian_id = ?", (value,)
                            ).fetchone()
                        value = guardian["full_name"] if guardian else f"ID {value}"
                    elif column == "photo_path" and value:
                        value = Path(value).name
                    values.append("" if value is None else value)
                self.tree.insert("", "end", iid=str(row[cfg["pk"]]), values=values)
            self.status_var.set(f"{len(rows)} record(s) found.")
        except sqlite3.Error as exc:
            messagebox.showerror("Database error", str(exc), parent=self)

    def _selected_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select a record", "Please select a record first.", parent=self)
            return None
        return int(selected[0])

    def _load_record(self, record_id):
        cfg = self.config_data
        with get_connection() as con:
            return con.execute(
                f'SELECT * FROM {cfg["table"]} WHERE {cfg["pk"]} = ?', (record_id,)
            ).fetchone()

    def add_record(self):
        form = PersonForm(self, self.kind)
        self.wait_window(form)
        if form.result is not None:
            self._write_record(form.result)

    def edit_record(self):
        record_id = self._selected_id()
        if record_id is None:
            return
        row = self._load_record(record_id)
        if row is None:
            self.refresh()
            return
        form = PersonForm(self, self.kind, row)
        self.wait_window(form)
        if form.result is not None:
            self._write_record(form.result, record_id)

    def _write_record(self, values, record_id=None):
        cfg = self.config_data
        fields = list(values.keys())
        try:
            with get_connection() as con:
                if record_id is None:
                    placeholders = ", ".join("?" for _ in fields)
                    sql = f'INSERT INTO {cfg["table"]} ({", ".join(fields)}) VALUES ({placeholders})'
                    con.execute(sql, [values[field] for field in fields])
                    message = "Record added successfully."
                else:
                    assignments = ", ".join(f"{field} = ?" for field in fields)
                    sql = f'UPDATE {cfg["table"]} SET {assignments} WHERE {cfg["pk"]} = ?'
                    con.execute(sql, [values[field] for field in fields] + [record_id])
                    message = "Record updated successfully."
            messagebox.showinfo("Saved", message, parent=self)
            self.refresh()
        except sqlite3.IntegrityError as exc:
            messagebox.showerror(
                "Could not save",
                "The record could not be saved. Check for duplicate admission number "
                "or related records.\n\n" + str(exc),
                parent=self,
            )
        except sqlite3.Error as exc:
            messagebox.showerror("Database error", str(exc), parent=self)

    def delete_record(self):
        record_id = self._selected_id()
        if record_id is None:
            return
        if not messagebox.askyesno(
            "Confirm delete", "Are you sure you want to delete this record?",
            parent=self
        ):
            return
        cfg = self.config_data
        try:
            with get_connection() as con:
                con.execute(
                    f'DELETE FROM {cfg["table"]} WHERE {cfg["pk"]} = ?', (record_id,)
                )
            self.refresh()
            messagebox.showinfo("Deleted", "Record deleted successfully.", parent=self)
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Cannot delete",
                "This record is linked to other records. Remove or reassign those links first.",
                parent=self,
            )
        except sqlite3.Error as exc:
            messagebox.showerror("Database error", str(exc), parent=self)
