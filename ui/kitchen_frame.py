import customtkinter as ctk
from modules.kitchen import get_all_active_orders, get_order_details, update_order_status
from ui import theme

STATUS_COLORS = {
    "pending":     (theme.ORANGE, "#1c1510"),
    "in_progress": (theme.BLUE,   theme.BLUE_BG),
}

STATUS_LABELS = {
    "pending":     "Oczekujące",
    "in_progress": "W trakcie",
}

FILTER_OPTIONS = ["Wszystkie", "Oczekujące", "W trakcie"]
FILTER_MAP     = {"Wszystkie": None, "Oczekujące": "pending", "W trakcie": "in_progress"}


class KitchenFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color=theme.BG_MAIN)
        self.active_filter = None
        self.filter_buttons = {}
        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 8))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Panel kuchni",
            font=ctk.CTkFont(family=theme.FONT, size=22, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header,
            text="↻  Odśwież",
            height=34,
            corner_radius=8,
            width=120,
            fg_color=theme.BG_CARD,
            hover_color=theme.BORDER,
            text_color=theme.TEXT_SECONDARY,
            border_width=1,
            border_color=theme.BORDER,
            font=ctk.CTkFont(family=theme.FONT, size=12),
            command=self.refresh
        ).grid(row=0, column=1, sticky="e")

        # Filter bar
        filter_bar = ctk.CTkFrame(self, fg_color="transparent")
        filter_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        for label in FILTER_OPTIONS:
            is_active = FILTER_MAP[label] == self.active_filter
            btn = ctk.CTkButton(
                filter_bar,
                text=label,
                height=30,
                corner_radius=15,
                fg_color=theme.AMBER if is_active else theme.BG_CARD,
                text_color=theme.AMBER_BG if is_active else theme.TEXT_SECONDARY,
                hover_color="#d97706" if is_active else theme.BORDER,
                border_width=0 if is_active else 1,
                border_color=theme.BORDER,
                font=ctk.CTkFont(family=theme.FONT, size=12, weight="bold" if is_active else "normal"),
                command=lambda l=label: self.set_filter(l)
            )
            btn.pack(side="left", padx=(0, 6))
            self.filter_buttons[label] = btn

        # Orders list
        self.orders_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_MAIN
        )
        self.orders_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.orders_frame.grid_columnconfigure(0, weight=1)

        self.load_orders()

    def set_filter(self, label):
        self.active_filter = FILTER_MAP[label]
        for lbl, btn in self.filter_buttons.items():
            is_active = lbl == label
            btn.configure(
                fg_color=theme.AMBER if is_active else theme.BG_CARD,
                text_color=theme.AMBER_BG if is_active else theme.TEXT_SECONDARY,
                hover_color="#d97706" if is_active else theme.BORDER,
                border_width=0 if is_active else 1,
            )
        self.load_orders()

    def load_orders(self):
        for widget in self.orders_frame.winfo_children():
            widget.destroy()

        all_orders = get_all_active_orders()
        orders = [o for o in all_orders if self.active_filter is None or o.status == self.active_filter]

        if not orders:
            ctk.CTkLabel(
                self.orders_frame,
                text="Brak zamówień o wybranym statusie" if self.active_filter else "Brak aktywnych zamówień",
                text_color=theme.TEXT_MUTED,
                font=ctk.CTkFont(family=theme.FONT, size=14)
            ).pack(pady=40)
            return

        for order in orders:
            accent, accent_bg = STATUS_COLORS.get(order.status, (theme.TEXT_MUTED, theme.BG_CARD))

            card = ctk.CTkFrame(
                self.orders_frame,
                fg_color=theme.BG_CARD,
                corner_radius=10,
                border_width=1,
                border_color=accent
            )
            card.pack(fill="x", pady=6)
            card.grid_columnconfigure(0, weight=1)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
            top.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                top,
                text=f"Zamówienie #{order.id}  —  Stolik {order.table_id}",
                font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
                text_color=theme.TEXT_PRIMARY
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                top,
                text=f"  {STATUS_LABELS.get(order.status, order.status)}  ",
                font=ctk.CTkFont(family=theme.FONT, size=11, weight="bold"),
                text_color=accent,
                fg_color=accent_bg,
                corner_radius=6
            ).grid(row=0, column=1, sticky="e")

            details = get_order_details(order.id)
            for row_idx, (order_item, menu_item) in enumerate(details, start=1):
                ctk.CTkLabel(
                    card,
                    text=f"  •  {menu_item.name}  ×{order_item.quantity}",
                    text_color=theme.TEXT_SECONDARY,
                    font=ctk.CTkFont(family=theme.FONT, size=12)
                ).grid(row=row_idx, column=0, padx=20, pady=1, sticky="w")

            btn_row = ctk.CTkFrame(card, fg_color="transparent")
            btn_row.grid(row=len(details) + 1, column=0, padx=14, pady=(8, 12), sticky="e")

            if order.status == "pending":
                ctk.CTkButton(
                    btn_row,
                    text="▶  Rozpocznij",
                    height=34,
                    corner_radius=8,
                    fg_color=theme.BLUE_BG,
                    hover_color="#0c1e35",
                    text_color=theme.BLUE,
                    border_width=1,
                    border_color=theme.BLUE,
                    font=ctk.CTkFont(family=theme.FONT, size=12),
                    command=lambda oid=order.id: self.change_status(oid, "in_progress")
                ).pack(side="left", padx=4)

            if order.status == "in_progress":
                ctk.CTkButton(
                    btn_row,
                    text="✔  Gotowe",
                    height=34,
                    corner_radius=8,
                    fg_color=theme.GREEN_BG,
                    hover_color="#14532d",
                    text_color=theme.GREEN,
                    border_width=1,
                    border_color=theme.GREEN,
                    font=ctk.CTkFont(family=theme.FONT, size=12),
                    command=lambda oid=order.id: self.change_status(oid, "ready")
                ).pack(side="left", padx=4)

    def change_status(self, order_id, new_status):
        update_order_status(order_id, new_status)
        self.load_orders()

    def refresh(self):
        self.load_orders()
