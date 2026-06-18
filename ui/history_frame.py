import customtkinter as ctk
from modules.history import get_completed_orders, get_order_history_details, get_daily_summary
from modules.billing import calculate_total_with_vat, get_bill_by_order
from ui import theme


class HistoryFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color=theme.BG_MAIN)
        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self,
            text="Historia zamówień",
            font=ctk.CTkFont(family=theme.FONT, size=22, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 12), sticky="w")

        # Summary cards
        summary = ctk.CTkFrame(self, fg_color="transparent")
        summary.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 14))
        summary.grid_columnconfigure(0, weight=1)
        summary.grid_columnconfigure(1, weight=1)

        self.orders_card = ctk.CTkFrame(
            summary, fg_color=theme.BG_CARD, corner_radius=10, border_width=1, border_color=theme.BORDER
        )
        self.orders_card.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkLabel(
            self.orders_card,
            text="Zamówień dzisiaj",
            font=ctk.CTkFont(family=theme.FONT, size=12),
            text_color=theme.TEXT_MUTED
        ).pack(padx=16, pady=(12, 2), anchor="w")

        self.orders_count_label = ctk.CTkLabel(
            self.orders_card,
            text="0",
            font=ctk.CTkFont(family=theme.FONT, size=26, weight="bold"),
            text_color=theme.AMBER
        )
        self.orders_count_label.pack(padx=16, pady=(0, 12), anchor="w")

        self.revenue_card = ctk.CTkFrame(
            summary, fg_color=theme.BG_CARD, corner_radius=10, border_width=1, border_color=theme.BORDER
        )
        self.revenue_card.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        ctk.CTkLabel(
            self.revenue_card,
            text="Przychód dzisiaj",
            font=ctk.CTkFont(family=theme.FONT, size=12),
            text_color=theme.TEXT_MUTED
        ).pack(padx=16, pady=(12, 2), anchor="w")

        self.revenue_label = ctk.CTkLabel(
            self.revenue_card,
            text="0.00 zł",
            font=ctk.CTkFont(family=theme.FONT, size=26, weight="bold"),
            text_color=theme.GREEN
        )
        self.revenue_label.pack(padx=16, pady=(0, 12), anchor="w")

        # Left — order list
        self.left_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=12, border_width=1, border_color=theme.BORDER)
        self.left_frame.grid(row=2, column=0, sticky="nsew", padx=(20, 8), pady=(0, 20))
        self.left_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.left_frame,
            text="Zakończone zamówienia",
            font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, padx=16, pady=(14, 10), sticky="w")

        self.orders_frame = ctk.CTkScrollableFrame(
            self.left_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_CARD
        )
        self.orders_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 12))
        self.orders_frame.grid_columnconfigure(0, weight=1)

        # Right — order details
        self.right_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=12, border_width=1, border_color=theme.BORDER)
        self.right_frame.grid(row=2, column=1, sticky="nsew", padx=(8, 20), pady=(0, 20))
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.right_frame,
            text="Szczegóły zamówienia",
            font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, padx=16, pady=(14, 10), sticky="w")

        self.details_frame = ctk.CTkScrollableFrame(
            self.right_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_CARD
        )
        self.details_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 12))
        self.details_frame.grid_columnconfigure(0, weight=1)

        self.load_data()

    def load_data(self):
        summary = get_daily_summary()
        self.orders_count_label.configure(text=str(summary["total_orders"]))
        self.revenue_label.configure(text=f"{float(summary['total_revenue']):.2f} zł")

        for widget in self.orders_frame.winfo_children():
            widget.destroy()

        orders = get_completed_orders()

        if not orders:
            ctk.CTkLabel(
                self.orders_frame,
                text="Brak zakończonych zamówień",
                text_color=theme.TEXT_MUTED,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).pack(pady=30)
            return

        for order in orders:
            row = ctk.CTkFrame(
                self.orders_frame,
                fg_color=theme.BG_MAIN,
                corner_radius=8,
                border_width=1,
                border_color=theme.BORDER
            )
            row.pack(fill="x", padx=4, pady=3)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"#{order.id}  —  Stolik {order.table_id}",
                text_color=theme.TEXT_PRIMARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=0, padx=10, pady=8, sticky="w")

            ctk.CTkLabel(
                row,
                text=order.created_at.strftime("%d.%m  %H:%M"),
                text_color=theme.TEXT_MUTED,
                font=ctk.CTkFont(family=theme.FONT, size=11)
            ).grid(row=0, column=1, padx=10, pady=8, sticky="e")

            row.bind("<Button-1>", lambda e, oid=order.id: self.show_details(oid))
            for child in row.winfo_children():
                child.bind("<Button-1>", lambda e, oid=order.id: self.show_details(oid))

    def show_details(self, order_id):
        for widget in self.details_frame.winfo_children():
            widget.destroy()

        details = get_order_history_details(order_id)

        for order_item, menu_item in details:
            subtotal = float(order_item.unit_price) * order_item.quantity

            r = ctk.CTkFrame(self.details_frame, fg_color="transparent")
            r.pack(fill="x", padx=4, pady=2)
            r.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                r,
                text=f"{menu_item.name}  ×{order_item.quantity}",
                text_color=theme.TEXT_PRIMARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                r,
                text=f"{subtotal:.2f} zł",
                text_color=theme.TEXT_SECONDARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=1, sticky="e")

        totals = calculate_total_with_vat(order_id)

        ctk.CTkFrame(self.details_frame, height=1, fg_color=theme.BORDER).pack(fill="x", padx=4, pady=(8, 6))

        for label, value, color in [
            ("Netto:",     f"{totals['net']} zł",   theme.TEXT_MUTED),
            ("VAT (23%):", f"{totals['vat']} zł",   theme.TEXT_MUTED),
            ("Brutto:",    f"{totals['gross']} zł",  theme.AMBER),
        ]:
            r = ctk.CTkFrame(self.details_frame, fg_color="transparent")
            r.pack(fill="x", padx=4, pady=2)
            r.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(r, text=label, text_color=theme.TEXT_SECONDARY, font=ctk.CTkFont(family=theme.FONT, size=12)).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(r, text=value, text_color=color, font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold")).grid(row=0, column=1, sticky="e")

        bill = get_bill_by_order(order_id)
        if bill and bill.pay_method:
            pay_labels = {"card": "💳  Karta płatnicza", "cash": "💵  Gotówka"}
            pay_text = pay_labels.get(bill.pay_method, bill.pay_method)

            ctk.CTkFrame(self.details_frame, height=1, fg_color=theme.BORDER).pack(fill="x", padx=4, pady=(8, 6))

            r = ctk.CTkFrame(self.details_frame, fg_color="transparent")
            r.pack(fill="x", padx=4, pady=2)
            r.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(r, text="Metoda płatności:", text_color=theme.TEXT_SECONDARY,
                         font=ctk.CTkFont(family=theme.FONT, size=12)).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(r, text=pay_text, text_color=theme.TEXT_PRIMARY,
                         font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold")).grid(row=0, column=1, sticky="e")

    def refresh(self):
        self.load_data()
