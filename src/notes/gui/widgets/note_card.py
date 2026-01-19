"""
Note card widget for the sidebar list.
"""

import tkinter as tk


class NoteCard:
    """Individual note card in the sidebar list."""

    def __init__(self, parent, note, index, colors, fonts, on_select):
        self.colors = colors
        self.fonts = fonts
        self.note = note

        self.card = tk.Frame(parent, bg=colors["bg_tertiary"], cursor="hand2")
        self.card.pack(fill=tk.X, pady=(0, 8))

        # Priority indicator
        priority_color = colors.get(note.priority.value, colors["none"])
        tk.Frame(self.card, bg=priority_color, width=4).pack(side=tk.LEFT, fill=tk.Y)

        self.content = tk.Frame(self.card, bg=colors["bg_tertiary"])
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=12)

        # Title
        title_text = note.title[:45] + "..." if len(note.title) > 45 else note.title
        self.title = tk.Label(
            self.content,
            text=title_text,
            bg=colors["bg_tertiary"],
            fg=colors["text_primary"],
            font=("SF Pro Display", 12, "bold"),
            anchor=tk.W,
        )
        self.title.pack(fill=tk.X)

        # Content preview
        self.preview = None
        if note.content:
            preview_text = (
                note.content[:60] + "..." if len(note.content) > 60 else note.content
            )
            self.preview = tk.Label(
                self.content,
                text=preview_text,
                bg=colors["bg_tertiary"],
                fg=colors["text_secondary"],
                font=fonts["small"],
                anchor=tk.W,
                justify=tk.LEFT,
            )
            self.preview.pack(fill=tk.X, pady=(4, 0))

        # Meta (tags and date)
        meta_frame = tk.Frame(self.content, bg=colors["bg_tertiary"])
        meta_frame.pack(fill=tk.X, pady=(8, 0))

        self.tag_labels = []
        if note.tags:
            for tag in note.tags[:2]:
                tag_label = tk.Label(
                    meta_frame,
                    text=f"#{tag}",
                    bg=colors["bg_input"],
                    fg=colors["accent"],
                    font=("SF Pro Text", 8),
                    padx=6,
                    pady=2,
                )
                tag_label.pack(side=tk.LEFT, padx=(0, 4))
                self.tag_labels.append(tag_label)

        date_str = note.modified_at.strftime("%b %d")
        self.date_label = tk.Label(
            meta_frame,
            text=date_str,
            bg=colors["bg_tertiary"],
            fg=colors["text_muted"],
            font=fonts["small"],
        )
        self.date_label.pack(side=tk.RIGHT)

        self.meta_frame = meta_frame
        self.setup_events(on_select, index)

    def setup_events(self, on_select, index):
        """Setup hover and click events."""

        def on_enter(_event):
            self.card.config(bg=self.colors["bg_input"])
            self.content.config(bg=self.colors["bg_input"])
            self.title.config(bg=self.colors["bg_input"])
            if self.preview:
                self.preview.config(bg=self.colors["bg_input"])
            self.meta_frame.config(bg=self.colors["bg_input"])
            self.date_label.config(bg=self.colors["bg_input"])

        def on_leave(_event):
            self.card.config(bg=self.colors["bg_tertiary"])
            self.content.config(bg=self.colors["bg_tertiary"])
            self.title.config(bg=self.colors["bg_tertiary"])
            if self.preview:
                self.preview.config(bg=self.colors["bg_tertiary"])
            self.meta_frame.config(bg=self.colors["bg_tertiary"])
            self.date_label.config(bg=self.colors["bg_tertiary"])

        def handle_click(_event):
            on_select(index)

        self.card.bind("<Enter>", on_enter)
        self.card.bind("<Leave>", on_leave)
        self.card.bind("<Button-1>", handle_click)

        for widget in [self.content, self.title, self.meta_frame, self.date_label]:
            widget.bind("<Button-1>", handle_click)

        if self.preview:
            self.preview.bind("<Button-1>", handle_click)
