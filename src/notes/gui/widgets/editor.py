"""
Note editor widget.
"""

import tkinter as tk


class Editor:
    """Note editor widget with title, content, tags, and priority."""

    def __init__(self, parent, colors, fonts, config, callbacks):
        self.colors = colors
        self.fonts = fonts
        self.config = config
        self.callbacks = callbacks
        self.priority_var = None
        self.priority_buttons = []
        self.tags_entry = None

        self.panel = tk.Frame(parent, bg=colors["bg_primary"])
        self.panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_header()
        self.create_content()

    def create_header(self):
        """Create editor header with action buttons."""
        header = tk.Frame(self.panel, bg=self.colors["bg_primary"], height=80)
        header.pack(fill=tk.X, padx=48, pady=(24, 0))
        header.pack_propagate(False)

        actions = tk.Frame(header, bg=self.colors["bg_primary"])
        actions.pack(side=tk.RIGHT, fill=tk.Y)

        # Delete button
        delete_btn = tk.Label(
            actions,
            text="🗑",
            bg=self.colors["bg_primary"],
            fg=self.colors["text_muted"],
            font=("Arial", 16),
            cursor="hand2",
            padx=8,
        )
        delete_btn.pack(side=tk.RIGHT)
        delete_btn.bind("<Button-1>", lambda e: self.callbacks["delete"]())
        delete_btn.bind(
            "<Enter>", lambda e: delete_btn.config(fg=self.colors["danger"])
        )
        delete_btn.bind(
            "<Leave>", lambda e: delete_btn.config(fg=self.colors["text_muted"])
        )

        # Save button
        save_btn = tk.Label(
            actions,
            text="💾",
            bg=self.colors["bg_primary"],
            fg=self.colors["text_muted"],
            font=("Arial", 16),
            cursor="hand2",
            padx=8,
        )
        save_btn.pack(side=tk.RIGHT)
        save_btn.bind("<Button-1>", lambda e: self.callbacks["save"]())
        save_btn.bind("<Enter>", lambda e: save_btn.config(fg=self.colors["success"]))
        save_btn.bind(
            "<Leave>", lambda e: save_btn.config(fg=self.colors["text_muted"])
        )

    def create_content(self):
        """Create editor content area."""
        content_area = tk.Frame(self.panel, bg=self.colors["bg_primary"])
        content_area.pack(fill=tk.BOTH, expand=True, padx=48, pady=(16, 24))

        # Title input
        default_title = self.config.get("default_note_title", "Untitled")
        self.title_entry = tk.Entry(
            content_area,
            bg=self.colors["bg_primary"],
            fg=self.colors["text_primary"],
            font=self.fonts["title"],
            relief=tk.FLAT,
            insertbackground=self.colors["text_primary"],
            border=0,
        )
        self.title_entry.pack(fill=tk.X, pady=(0, 24))
        self.title_entry.insert(0, default_title)
        self.title_entry.bind("<FocusIn>", lambda e: self.on_title_focus_in())
        self.title_entry.bind("<FocusOut>", lambda e: self.on_title_focus_out())

        # Meta bar (priority, tags, word count)
        meta_bar = tk.Frame(content_area, bg=self.colors["bg_primary"])
        meta_bar.pack(fill=tk.X, pady=(0, 16))

        self.create_priority_selector(meta_bar)
        self.create_tags_input(meta_bar)

        self.word_count_label = tk.Label(
            meta_bar,
            text="0 words",
            bg=self.colors["bg_primary"],
            fg=self.colors["text_muted"],
            font=self.fonts["small"],
        )
        self.word_count_label.pack(side=tk.RIGHT)

        # Content editor
        editor_frame = tk.Frame(
            content_area,
            bg=self.colors["bg_card"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        editor_frame.pack(fill=tk.BOTH, expand=True, pady=(16, 0))

        # Get font size from config
        font_size = self.config.get("editor_font_size", 12)

        self.content_text = tk.Text(
            editor_frame,
            wrap=tk.WORD,
            font=("SF Pro Text", font_size),
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            relief=tk.FLAT,
            insertbackground=self.colors["text_primary"],
            selectbackground=self.colors["accent"],
            selectforeground=self.colors["text_primary"],
            padx=20,
            pady=20,
            spacing1=2,
            spacing3=2,
            border=0,
        )
        self.content_text.pack(fill=tk.BOTH, expand=True)

        # Bind word count updates
        self.content_text.bind("<KeyRelease>", lambda e: self._on_content_change())
        self.title_entry.bind("<KeyRelease>", lambda e: self._on_content_change())

    def _on_content_change(self):
        """Handle content changes."""
        self.callbacks["update_word_count"]()
        # Notify parent of unsaved changes if callback exists
        if "mark_unsaved" in self.callbacks:
            self.callbacks["mark_unsaved"]()

    def create_priority_selector(self, parent):
        """Create priority selection buttons."""
        priority_frame = tk.Frame(parent, bg=self.colors["bg_primary"])
        priority_frame.pack(side=tk.LEFT)

        tk.Label(
            priority_frame,
            text="Priority:",
            bg=self.colors["bg_primary"],
            fg=self.colors["text_muted"],
            font=self.fonts["small"],
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.priority_var = tk.StringVar(value="none")
        priorities = [
            ("High", "high"),
            ("Med", "medium"),
            ("Low", "low"),
            ("None", "none"),
        ]

        self.priority_buttons = []
        for label, value in priorities:
            color = self.colors.get(value, self.colors["none"])
            btn = tk.Label(
                priority_frame,
                text=label,
                bg=self.colors["bg_tertiary"],
                fg=self.colors["text_muted"],
                font=("SF Pro Text", 9),
                cursor="hand2",
                padx=8,
                pady=4,
            )
            btn.pack(side=tk.LEFT, padx=2)
            btn.bind("<Button-1>", lambda e, v=value: self.callbacks["set_priority"](v))
            self.priority_buttons.append((btn, value))

            if value == "none":
                btn.config(bg=color, fg=self.colors["text_primary"])

    def create_tags_input(self, parent):
        """Create tags input field."""
        tags_frame = tk.Frame(parent, bg=self.colors["bg_primary"])
        tags_frame.pack(side=tk.LEFT, padx=(24, 0))

        tk.Label(
            tags_frame,
            text="Tags:",
            bg=self.colors["bg_primary"],
            fg=self.colors["text_muted"],
            font=self.fonts["small"],
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.tags_entry = tk.Entry(
            tags_frame,
            bg=self.colors["bg_input"],
            fg=self.colors["text_primary"],
            font=self.fonts["small"],
            relief=tk.FLAT,
            insertbackground=self.colors["text_primary"],
            width=30,
            border=0,
        )
        self.tags_entry.pack(side=tk.LEFT)

    def on_title_focus_in(self):
        """Handle title field focus in."""
        default_title = self.config.get("default_note_title", "Untitled")
        if self.title_entry.get() == default_title:
            self.title_entry.delete(0, tk.END)

    def on_title_focus_out(self):
        """Handle title field focus out."""
        default_title = self.config.get("default_note_title", "Untitled")
        if not self.title_entry.get():
            self.title_entry.insert(0, default_title)

    def update_priority_buttons(self):
        """Update priority button states."""
        priority = self.priority_var.get()
        for btn, value in self.priority_buttons:
            if value == priority:
                color = self.colors.get(value, self.colors["none"])
                btn.config(bg=color, fg=self.colors["text_primary"])
            else:
                btn.config(bg=self.colors["bg_tertiary"], fg=self.colors["text_muted"])
