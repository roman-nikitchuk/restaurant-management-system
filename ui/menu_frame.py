import customtkinter as ctk
from modules.menu import get_all_categories, get_menu_by_category, get_all_menu_items, search_menu_items
from ui import theme


class MenuFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color=theme.BG_MAIN)
        self.selected_category_id = None
        self.category_buttons = {}
        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 12))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header,
            text="Menu",
            font=ctk.CTkFont(family=theme.FONT, size=22, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w")

        search_box = ctk.CTkFrame(
            header,
            fg_color=theme.BG_CARD,
            corner_radius=8,
            border_width=1,
            border_color=theme.BORDER
        )
        search_box.grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            search_box,
            text="🔍",
            font=ctk.CTkFont(family=theme.FONT, size=14),
            text_color=theme.TEXT_MUTED
        ).pack(side="left", padx=(10, 2))

        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(
            search_box,
            placeholder_text="Szukaj dania...",
            textvariable=self.search_var,
            height=34,
            width=210,
            corner_radius=8,
            fg_color="transparent",
            border_width=0,
            text_color=theme.TEXT_PRIMARY,
        )
        self.search_entry.pack(side="left", padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", self.on_search)

        self.cat_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cat_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 8))
        self._build_category_pills()

        self.items_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_MAIN
        )
        self.items_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.items_frame.grid_columnconfigure(0, weight=1)

        self.load_items(None)

    def _build_category_pills(self):
        for w in self.cat_frame.winfo_children():
            w.destroy()
        self.category_buttons = {}

        btn_all = ctk.CTkButton(
            self.cat_frame,
            text="Wszystkie",
            height=30,
            corner_radius=15,
            fg_color=theme.AMBER,
            text_color=theme.AMBER_BG,
            hover_color="#d97706",
            font=ctk.CTkFont(family=theme.FONT, size=12, weight="bold"),
            command=lambda: self.load_items(None)
        )
        btn_all.pack(side="left", padx=(0, 6))
        self.category_buttons[None] = btn_all

        for cat in get_all_categories():
            btn = ctk.CTkButton(
                self.cat_frame,
                text=cat.name,
                height=30,
                corner_radius=15,
                fg_color=theme.BG_CARD,
                text_color=theme.TEXT_SECONDARY,
                hover_color=theme.BORDER,
                border_width=1,
                border_color=theme.BORDER,
                font=ctk.CTkFont(family=theme.FONT, size=12),
                command=lambda c=cat.id: self.load_items(c)
            )
            btn.pack(side="left", padx=(0, 6))
            self.category_buttons[cat.id] = btn

    def _set_active_pill(self, active_id):
        for cat_id, btn in self.category_buttons.items():
            if cat_id == active_id:
                btn.configure(
                    fg_color=theme.AMBER,
                    text_color=theme.AMBER_BG,
                    border_width=0
                )
            else:
                btn.configure(
                    fg_color=theme.BG_CARD,
                    text_color=theme.TEXT_SECONDARY,
                    border_width=1,
                    border_color=theme.BORDER
                )

    def load_items(self, category_id):
        self.selected_category_id = category_id
        self._set_active_pill(category_id)
        self.search_var.set("")
        for widget in self.items_frame.winfo_children():
            widget.destroy()
        items = get_all_menu_items() if category_id is None else get_menu_by_category(category_id)
        self.render_items(items)

    def on_search(self, event):
        query = self.search_var.get()
        for widget in self.items_frame.winfo_children():
            widget.destroy()
        if query:
            items = search_menu_items(query)
        elif self.selected_category_id is None:
            items = get_all_menu_items()
        else:
            items = get_menu_by_category(self.selected_category_id)
        self.render_items(items)

    def render_items(self, items):
        if not items:
            ctk.CTkLabel(
                self.items_frame,
                text="Brak pozycji w menu",
                text_color=theme.TEXT_MUTED,
                font=ctk.CTkFont(family=theme.FONT, size=14)
            ).pack(pady=40)
            return

        for item in items:
            card = ctk.CTkFrame(
                self.items_frame,
                fg_color=theme.BG_CARD,
                corner_radius=10,
                border_width=1,
                border_color=theme.BORDER
            )
            card.pack(fill="x", pady=5)
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=item.name,
                font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
                text_color=theme.TEXT_PRIMARY
            ).grid(row=0, column=0, padx=16, pady=(12, 2), sticky="w")

            if item.description:
                ctk.CTkLabel(
                    card,
                    text=item.description,
                    text_color=theme.TEXT_MUTED,
                    font=ctk.CTkFont(family=theme.FONT, size=12)
                ).grid(row=1, column=0, padx=16, pady=(0, 6), sticky="w")

            badge_text  = "  Dostępne  " if item.is_available else "  Niedostępne  "
            badge_fg    = theme.GREEN    if item.is_available else theme.RED
            badge_bg    = theme.GREEN_BG if item.is_available else theme.RED_BG
            ctk.CTkLabel(
                card,
                text=badge_text,
                text_color=badge_fg,
                fg_color=badge_bg,
                corner_radius=5,
                font=ctk.CTkFont(family=theme.FONT, size=11, weight="bold")
            ).grid(row=2, column=0, padx=16, pady=(0, 12), sticky="w")

            ctk.CTkLabel(
                card,
                text=f"{item.price} zł",
                font=ctk.CTkFont(family=theme.FONT, size=16, weight="bold"),
                text_color=theme.AMBER
            ).grid(row=0, column=1, rowspan=3, padx=16, sticky="e")

    def refresh(self):
        self.load_items(self.selected_category_id)
