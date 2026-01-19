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
from notes.utils.performance import Debouncer


class NotesApp:
    """Main application class."""

    def __init__(self, root):
        self.root = root

        # Initialize configuration first
        self.config = Config()

        # Configure window with environment-based settings
        self.root.title(self.config.get("app_name", "Notes"))
        window_width = self.config.get("window_width", 1400)
        window_height = self.config.get("window_height", 800)
        self.root.geometry(f"{window_width}x{window_height}")

        min_width = self.config.get("window_min_width", 1200)
        min_height = self.config.get("window_min_height", 700)
        self.root.minsize(min_width, min_height)
        self.root.configure(bg=COLORS["bg_primary"])

        self.colors = COLORS
        self.fonts = get_fonts(self.config)

        # Initialize components with environment-based configuration
        data_dir = self.config.get("data_dir", "data")
        notes_file = self.config.get("notes_file", "notes.json")
        data_path = f"{data_dir}/{notes_file}"

        self.storage = Storage(
            data_path=data_path,
            auto_backup=self.config.get("auto_backup"),
            backup_count=self.config.get("backup_count"),
        )
        self.note_manager = NoteManager(self.storage, self.config)
        self.search_engine = SearchEngine(
            case_sensitive=self.config.get("search_case_sensitive")
        )
        self.import_export = ImportExport(self.storage)

        self.current_note = None
        self.filtered_notes = []
        self._search_debouncer = Debouncer(wait_ms=300)
        self._auto_save_timer = None
        self._unsaved_changes = False

        self.create_ui()
        self.create_menu()
        self.setup_keyboard_shortcuts()
        self.refresh_notes_list()

        # Start auto-save if enabled
        if self.config.get("editor_auto_save", False):
            self._start_auto_save()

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
            self.config,
            {
                "save": self.save_current_note,
                "delete": self.delete_current_note,
                "update_word_count": self.update_word_count,
                "set_priority": self.set_priority,
                "mark_unsaved": self._mark_unsaved_changes,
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

    def setup_keyboard_shortcuts(self):
        """Setup comprehensive keyboard shortcuts."""
        # File operations
        self.root.bind("<Control-n>", lambda e: self.new_note())
        self.root.bind("<Control-N>", lambda e: self.new_note())
        self.root.bind("<Control-s>", lambda e: self.save_current_note())
        self.root.bind("<Control-S>", lambda e: self.save_current_note())
        self.root.bind("<Control-d>", lambda e: self.delete_current_note())
        self.root.bind("<Control-D>", lambda e: self.delete_current_note())
        self.root.bind("<Control-w>", lambda e: self.new_note())
        self.root.bind("<Control-W>", lambda e: self.new_note())

        # Search
        self.root.bind("<Control-f>", lambda e: self._focus_search())
        self.root.bind("<Control-F>", lambda e: self._focus_search())
        self.root.bind("<Escape>", lambda e: self._clear_search())

        # Import/Export
        self.root.bind("<Control-i>", lambda e: self.import_notes())
        self.root.bind("<Control-I>", lambda e: self.import_notes())
        self.root.bind("<Control-e>", lambda e: self.export_notes())
        self.root.bind("<Control-E>", lambda e: self.export_notes())

    def _focus_search(self):
        """Focus the search field."""
        self.sidebar.search_entry.focus()
        self.sidebar.search_entry.select_range(0, tk.END)

    def _clear_search(self):
        """Clear search and show all notes."""
        self.sidebar.search_var.set("")
        self.refresh_notes_list()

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
        default_title = self.config.get("default_note_title", "Untitled")
        default_priority = self.config.get("default_priority", "none")

        self.editor.title_entry.delete(0, tk.END)
        self.editor.title_entry.insert(0, default_title)
        self.editor.priority_var.set(default_priority)
        self.editor.update_priority_buttons()
        self.editor.tags_entry.delete(0, tk.END)
        self.editor.content_text.delete("1.0", tk.END)
        self.update_word_count()
        self.editor.title_entry.focus()

    def save_current_note(self):
        """Save the current note."""
        title = self.editor.title_entry.get().strip()
        default_title = self.config.get("default_note_title", "Untitled")

        if not title or title == default_title:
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
            self._unsaved_changes = False
            self._show_save_feedback()
        except (IOError, ValueError) as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def _show_save_feedback(self):
        """Show brief save confirmation."""
        # Could be enhanced with a toast notification
        self.root.title(f"{self.config.get('app_name', 'Notes')} - Saved")
        self.root.after(
            2000, lambda: self.root.title(self.config.get("app_name", "Notes"))
        )

    def _start_auto_save(self):
        """Start auto-save timer."""
        interval = self.config.get("editor_auto_save_interval", 30) * 1000

        def auto_save():
            if self._unsaved_changes and self.current_note:
                self.save_current_note()
            self._auto_save_timer = self.root.after(interval, auto_save)

        self._auto_save_timer = self.root.after(interval, auto_save)

    def _mark_unsaved_changes(self):
        """Mark that there are unsaved changes."""
        self._unsaved_changes = True

    def delete_current_note(self):
        """Delete the current note with confirmation."""
        if not self.current_note:
            messagebox.showwarning("Warning", "No note selected!")
            return

        # Show confirmation dialog with note preview
        message = (
            f"Delete '{self.current_note.title}'?\n\nThis action cannot be undone."
        )
        if messagebox.askyesno("Delete Note", message, icon="warning"):
            try:
                self.note_manager.delete_note(self.current_note.id)
                self.new_note()
                self.refresh_notes_list()
                self._unsaved_changes = False
            except IOError as e:
                messagebox.showerror("Error", f"Failed to delete: {str(e)}")

    def search_notes(self):
        """Search notes with debouncing."""
        self._search_debouncer.debounce(self._perform_search)

    def _perform_search(self):
        """Perform the actual search operation."""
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
