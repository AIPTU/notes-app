"""
Sidebar widget for note navigation.
"""

import tkinter as tk


class Sidebar:
    """Sidebar widget containing search, filters, and notes list."""

    def __init__(self, parent, colors, fonts, callbacks):
        self.colors = colors
        self.fonts = fonts
        self.callbacks = callbacks
        self.notes_frame = None

        self.frame = tk.Frame(parent, bg=colors["bg_secondary"], width=380)
        self.frame.pack(side=tk.LEFT, fill=tk.BOTH)
        self.frame.pack_propagate(False)

        self.create_header()
        self.create_search()
        self.create_filters()
        self.create_notes_list()
        self.create_status()

    def create_header(self):
        """Create sidebar header with title and new note button."""
        header = tk.Frame(self.frame, bg=self.colors["bg_secondary"], height=80)
        header.pack(fill=tk.X, padx=24, pady=(24, 16))
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Notes",
            bg=self.colors["bg_secondary"],
            fg=self.colors["text_primary"],
            font=self.fonts["title"],
        ).pack(anchor=tk.W)

        btn_frame = tk.Frame(self.frame, bg=self.colors["bg_secondary"])
        btn_frame.pack(fill=tk.X, padx=24, pady=(0, 16))

        new_btn = tk.Frame(
            btn_frame, bg=self.colors["accent"], cursor="hand2", height=44
        )
        new_btn.pack(fill=tk.X)
        new_btn.pack_propagate(False)

        btn_content = tk.Frame(new_btn, bg=self.colors["accent"])
        btn_content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            btn_content,
            text="+ ",
            bg=self.colors["accent"],
            fg=self.colors["text_primary"],
            font=("SF Pro Display", 16),
        ).pack(side=tk.LEFT)
        tk.Label(
            btn_content,
            text="New Note",
            bg=self.colors["accent"],
            fg=self.colors["text_primary"],
            font=("SF Pro Display", 11, "bold"),
        ).pack(side=tk.LEFT)

        new_btn.bind("<Button-1>", lambda e: self.callbacks["new_note"]())

        # Hover effects for new note button
        def on_enter(_e):
            new_btn.config(bg=self.colors["accent_hover"])
            for child in btn_content.winfo_children():
                child.config(bg=self.colors["accent_hover"])

        def on_leave(_e):
            new_btn.config(bg=self.colors["accent"])
            for child in btn_content.winfo_children():
                child.config(bg=self.colors["accent"])

        new_btn.bind("<Enter>", on_enter)
        new_btn.bind("<Leave>", on_leave)
        btn_content.bind("<Enter>", on_enter)
        btn_content.bind("<Leave>", on_leave)

        for child in btn_content.winfo_children():
            child.bind("<Button-1>", lambda e: self.callbacks["new_note"]())
            child.bind("<Enter>", on_enter)
            child.bind("<Leave>", on_leave)

    def create_search(self):
        """Create search input field."""
        search_frame = tk.Frame(self.frame, bg=self.colors["bg_secondary"])
        search_frame.pack(fill=tk.X, padx=24, pady=(0, 16))

        search_container = tk.Frame(
            search_frame,
            bg=self.colors["bg_input"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        search_container.pack(fill=tk.X)

        tk.Label(
            search_container,
            text="🔍",
            bg=self.colors["bg_input"],
            fg=self.colors["text_muted"],
            font=("Arial", 12),
        ).pack(side=tk.LEFT, padx=(12, 8), pady=10)

        self.search_var = tk.StringVar()

        self.search_entry = tk.Entry(
            search_container,
            textvariable=self.search_var,
            bg=self.colors["bg_input"],
            fg=self.colors["text_primary"],
            font=self.fonts["body"],
            relief=tk.FLAT,
            insertbackground=self.colors["text_primary"],
            border=0,
        )
        self.search_entry.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, pady=10, padx=(0, 12)
        )
        self.search_entry.insert(0, "Search notes...")
        self.search_entry.bind("<FocusIn>", self.on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self.on_search_focus_out)

    def setup_search_callback(self):
        """Setup search callback after initialization."""
        self.search_var.trace_add("write", lambda *args: self.callbacks["search"]())

    def create_filters(self):
        """Create priority filter tabs."""
        filter_frame = tk.Frame(self.frame, bg=self.colors["bg_secondary"])
        filter_frame.pack(fill=tk.X, padx=24, pady=(0, 16))

        self.filter_var = tk.StringVar(value="All")
        filters = ["All", "High", "Medium", "Low"]

        tabs_container = tk.Frame(filter_frame, bg=self.colors["bg_tertiary"])
        tabs_container.pack(fill=tk.X)

        self.filter_buttons = []
        for filter_name in filters:
            btn = tk.Label(
                tabs_container,
                text=filter_name,
                bg=self.colors["bg_tertiary"],
                fg=self.colors["text_secondary"],
                font=("SF Pro Display", 10, "bold"),
                cursor="hand2",
                padx=12,
                pady=8,
            )
            btn.pack(side=tk.LEFT, expand=True, fill=tk.X)
            btn.bind("<Button-1>", lambda e, f=filter_name: self.callbacks["filter"](f))
            self.filter_buttons.append(btn)

            if filter_name == "All":
                btn.config(bg=self.colors["bg_input"], fg=self.colors["text_primary"])

    def create_notes_list(self):
        """Create scrollable notes list."""
        list_container = tk.Frame(self.frame, bg=self.colors["bg_secondary"])
        list_container.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 16))

        canvas = tk.Canvas(
            list_container, bg=self.colors["bg_secondary"], highlightthickness=0
        )
        scrollbar = tk.Scrollbar(
            list_container,
            orient="vertical",
            command=canvas.yview,
            bg=self.colors["bg_secondary"],
            troughcolor=self.colors["bg_secondary"],
            activebackground=self.colors["text_muted"],
        )

        self.notes_frame = tk.Frame(canvas, bg=self.colors["bg_secondary"])
        self.notes_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas_window = canvas.create_window(
            (0, 0), window=self.notes_frame, anchor="nw"
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        canvas.bind(
            "<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width)
        )

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas = canvas

    def create_status(self):
        """Create status bar."""
        self.status_label = tk.Label(
            self.frame,
            text="0 notes",
            bg=self.colors["bg_secondary"],
            fg=self.colors["text_muted"],
            font=self.fonts["small"],
        )
        self.status_label.pack(fill=tk.X, padx=24, pady=(0, 24))

    def on_search_focus_in(self, _event):
        """Handle search field focus in."""
        if self.search_var.get() == "Search notes...":
            self.search_var.set("")
            self.search_entry.config(fg=self.colors["text_primary"])

    def on_search_focus_out(self, _event):
        """Handle search field focus out."""
        if not self.search_var.get():
            self.search_var.set("Search notes...")
            self.search_entry.config(fg=self.colors["text_muted"])

    def update_filter_buttons(self, selected):
        """Update filter button states."""
        for btn in self.filter_buttons:
            if btn.cget("text") == selected:
                btn.config(bg=self.colors["bg_input"], fg=self.colors["text_primary"])
            else:
                btn.config(
                    bg=self.colors["bg_tertiary"], fg=self.colors["text_secondary"]
                )
