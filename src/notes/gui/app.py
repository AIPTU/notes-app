"""
Main application window and controller.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
from notes.config.config import Config
from notes.storage.storage import Storage
from notes.core.note_manager import NoteManager
from notes.core.search_engine import SearchEngine
from notes.core.import_export import ImportExport
from notes.gui.theme import COLORS, get_fonts
from notes.gui.widgets.sidebar import Sidebar
from notes.gui.widgets.editor import Editor
from notes.gui.widgets.note_card import NoteCard
from notes.gui.dialogs.statistics import StatisticsDialog


class NotesApp:
    """Main application class."""

    def __init__(self, root):
        self.root = root
        self.root.title("Notes")
        self.root.geometry("1400x800")
        self.root.minsize(1200, 700)
        self.root.configure(bg=COLORS["bg_primary"])

        self.colors = COLORS
        self.fonts = get_fonts()

        # Initialize components
        self.config = Config()
        self.storage = Storage(
            auto_backup=self.config.get("auto_backup"),
            backup_count=self.config.get("backup_count"),
        )
        self.note_manager = NoteManager(self.storage)
        self.search_engine = SearchEngine(
            case_sensitive=self.config.get("search_case_sensitive")
        )
        self.import_export = ImportExport(self.storage)

        self.current_note = None
        self.filtered_notes = []

        self.create_ui()
        self.create_menu()
        self.refresh_notes_list()

    def create_ui(self):
        """Create user interface."""
        main_container = tk.Frame(self.root, bg=self.colors["bg_primary"])
        main_container.pack(fill=tk.BOTH, expand=True)

        self.sidebar = Sidebar(
            main_container,
            self.colors,
            self.fonts,
            {
                "new_note": self.new_note,
                "search": self.search_notes,
                "filter": self.select_filter,
            },
        )

        self.editor = Editor(
            main_container,
            self.colors,
            self.fonts,
            {
                "save": self.save_current_note,
                "delete": self.delete_current_note,
                "update_word_count": self.update_word_count,
                "set_priority": self.set_priority,
            },
        )

        self.sidebar.setup_search_callback()

    def create_menu(self):
        """Create application menu."""
        menubar = tk.Menu(
            self.root, bg=self.colors["bg_secondary"], fg=self.colors["text_primary"]
        )
        self.root.config(menu=menubar)

        file_menu = tk.Menu(
            menubar,
            tearoff=0,
            bg=self.colors["bg_secondary"],
            fg=self.colors["text_primary"],
        )
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Note", command=self.new_note)
        file_menu.add_separator()
        file_menu.add_command(label="Import JSON", command=self.import_notes)
        file_menu.add_command(label="Export JSON", command=self.export_notes)
        file_menu.add_separator()
        file_menu.add_command(label="Statistics", command=self.show_statistics)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Keyboard shortcuts
        self.root.bind("<Control-n>", lambda e: self.new_note())
        self.root.bind("<Control-s>", lambda e: self.save_current_note())

    def refresh_notes_list(self):
        """Refresh the notes list display."""
        notes = self.note_manager.get_all_notes(
            sort_by=self.config.get("sort_order", "modified_desc")
        )
        self.display_notes_list(notes)

    def display_notes_list(self, notes):
        """Display list of notes in sidebar."""
        if not self.sidebar.notes_frame:
            return

        for widget in self.sidebar.notes_frame.winfo_children():
            widget.destroy()

        self.filtered_notes = notes

        for i, note in enumerate(notes):
            NoteCard(
                self.sidebar.notes_frame,
                note,
                i,
                self.colors,
                self.fonts,
                self.select_note,
            )

        self.sidebar.status_label.config(text=f"{len(notes)} notes")
        self.sidebar.canvas.yview_moveto(0)

    def select_note(self, index):
        """Select and display a note."""
        if index >= len(self.filtered_notes):
            return

        self.current_note = self.filtered_notes[index]
        self.display_note(self.current_note)

    def display_note(self, note):
        """Display note in editor."""
        self.editor.title_entry.delete(0, tk.END)
        self.editor.title_entry.insert(0, note.title)

        self.editor.priority_var.set(note.priority.value)
        self.editor.update_priority_buttons()

        self.editor.tags_entry.delete(0, tk.END)
        self.editor.tags_entry.insert(0, ", ".join(note.tags))

        self.editor.content_text.delete("1.0", tk.END)
        self.editor.content_text.insert("1.0", note.content)

        self.update_word_count()

    def new_note(self):
        """Create a new note."""
        self.current_note = None
        self.editor.title_entry.delete(0, tk.END)
        self.editor.title_entry.insert(0, "Untitled")
        self.editor.priority_var.set("none")
        self.editor.update_priority_buttons()
        self.editor.tags_entry.delete(0, tk.END)
        self.editor.content_text.delete("1.0", tk.END)
        self.update_word_count()
        self.editor.title_entry.focus()

    def save_current_note(self):
        """Save the current note."""
        title = self.editor.title_entry.get().strip()
        if not title or title == "Untitled":
            messagebox.showwarning("Warning", "Please enter a title!")
            return

        content = self.editor.content_text.get("1.0", tk.END).strip()
        tags_str = self.editor.tags_entry.get().strip()
        tags = [t.strip() for t in tags_str.split(",") if t.strip()]
        priority = self.editor.priority_var.get()

        try:
            if self.current_note:
                self.note_manager.update_note(
                    self.current_note.id,
                    title=title,
                    content=content,
                    tags=tags,
                    priority=priority,
                )
            else:
                note = self.note_manager.create_note(title, content, tags, priority)
                self.current_note = note

            self.refresh_notes_list()
        except (IOError, ValueError) as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def delete_current_note(self):
        """Delete the current note."""
        if not self.current_note:
            messagebox.showwarning("Warning", "No note selected!")
            return

        if messagebox.askyesno("Delete Note", f"Delete '{self.current_note.title}'?"):
            try:
                self.note_manager.delete_note(self.current_note.id)
                self.new_note()
                self.refresh_notes_list()
            except IOError as e:
                messagebox.showerror("Error", f"Failed to delete: {str(e)}")

    def search_notes(self):
        """Search notes."""
        query = self.sidebar.search_var.get()
        if not query or query == "Search notes...":
            self.refresh_notes_list()
            return

        all_notes = self.note_manager.get_all_notes()
        results = self.search_engine.search(all_notes, query)
        notes = [note for note, score in results]
        self.display_notes_list(notes)

    def select_filter(self, filter_name):
        """Filter notes by priority."""
        self.sidebar.filter_var.set(filter_name)
        self.sidebar.update_filter_buttons(filter_name)

        if filter_name == "All":
            self.refresh_notes_list()
        else:
            notes = self.note_manager.get_notes_by_priority(filter_name.lower())
            self.display_notes_list(notes)

    def set_priority(self, priority):
        """Set note priority."""
        self.editor.priority_var.set(priority)
        self.editor.update_priority_buttons()

    def update_word_count(self):
        """Update word count display."""
        content = self.editor.content_text.get("1.0", tk.END).strip()
        title = self.editor.title_entry.get().strip()
        word_count = len(f"{title} {content}".split())
        self.editor.word_count_label.config(text=f"{word_count} words")

    def import_notes(self):
        """Import notes from file."""
        filepath = filedialog.askopenfilename(
            title="Import Notes", filetypes=[("JSON files", "*.json")]
        )
        if not filepath:
            return

        merge = messagebox.askyesno(
            "Import", "Merge with existing notes?\n(No = Replace all)"
        )

        try:
            imported, _ = self.import_export.import_notes(filepath, merge=merge)
            self.note_manager.load_notes()
            self.refresh_notes_list()
            messagebox.showinfo("Success", f"Imported {imported} notes!")
        except (IOError, ValueError) as e:
            messagebox.showerror("Error", f"Failed to import: {str(e)}")

    def export_notes(self):
        """Export notes to file."""
        filepath = filedialog.asksaveasfilename(
            title="Export Notes",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
        )
        if not filepath:
            return

        try:
            notes = self.note_manager.get_all_notes()
            self.import_export.export_notes(notes, filepath, "json")
            messagebox.showinfo("Success", f"Exported {len(notes)} notes!")
        except IOError as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def show_statistics(self):
        """Show statistics dialog."""
        StatisticsDialog(
            self.root, self.note_manager, self.storage, self.colors, self.fonts
        )
