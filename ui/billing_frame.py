import customtkinter as ctk
from modules.billing import calculate_total_with_vat, create_bill, pay_bill, get_bill_by_order, get_orders_for_billing
from modules.kitchen import get_order_details
from ui import theme

STATUS_COLORS = {
    "ready": theme.GREEN,
}

STATUS_LABELS = {
    "ready": "Gotowe",
}

PAY_METHOD_DISPLAY = ["Karta płatnicza", "Gotówka"]
PAY_METHOD_DB      = {"Karta płatnicza": "card", "Gotówka": "cash"}


class BillingFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color=theme.BG_MAIN)
        self.selected_order = None
        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self,
            text="Rachunek",
            font=ctk.CTkFont(family=theme.FONT, size=22, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 12), sticky="w")

        # Left — order list
        self.left_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=12, border_width=1, border_color=theme.BORDER)
        self.left_frame.grid(row=1, column=0, sticky="nsew", padx=(20, 8), pady=(0, 20))
        self.left_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.left_frame,
            text="Zamówienia do rozliczenia",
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

        # Right — bill details
        self.right_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=12, border_width=1, border_color=theme.BORDER)
        self.right_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 20), pady=(0, 20))
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.right_frame,
            text="Szczegóły rachunku",
            font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, padx=16, pady=(14, 10), sticky="w")

        self.details_frame = ctk.CTkScrollableFrame(
            self.right_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_CARD
        )
        self.details_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.details_frame.grid_columnconfigure(0, weight=1)

        self.total_label = ctk.CTkLabel(
            self.right_frame,
            text="Łącznie: 0.00 zł",
            font=ctk.CTkFont(family=theme.FONT, size=16, weight="bold"),
            text_color=theme.AMBER
        )
        self.total_label.grid(row=2, column=0, padx=16, pady=8, sticky="e")

        pay_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        pay_frame.grid(row=3, column=0, padx=16, pady=(0, 6), sticky="ew")
        pay_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            pay_frame,
            text="Metoda płatności:",
            text_color=theme.TEXT_SECONDARY,
            font=ctk.CTkFont(family=theme.FONT, size=13)
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")

        self.pay_method_var = ctk.StringVar(value=PAY_METHOD_DISPLAY[0])
        ctk.CTkOptionMenu(
            pay_frame,
            variable=self.pay_method_var,
            values=PAY_METHOD_DISPLAY,
            height=34,
            corner_radius=8,
            fg_color=theme.BG_MAIN,
            button_color=theme.AMBER,
            button_hover_color="#d97706",
            text_color=theme.TEXT_PRIMARY,
            dropdown_fg_color=theme.BG_CARD,
            dropdown_text_color=theme.TEXT_PRIMARY,
            dropdown_hover_color=theme.BORDER
        ).grid(row=0, column=1, sticky="ew")

        ctk.CTkButton(
            self.right_frame,
            text="💳  Zapłać",
            height=40,
            corner_radius=8,
            fg_color=theme.GREEN_BG,
            hover_color="#14532d",
            text_color=theme.GREEN,
            border_width=1,
            border_color=theme.GREEN,
            font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
            command=self.on_pay
        ).grid(row=4, column=0, padx=16, pady=(0, 16), sticky="ew")

        self.load_orders()

    def load_orders(self):
        for widget in self.orders_frame.winfo_children():
            widget.destroy()

        orders = get_orders_for_billing()

        if not orders:
            ctk.CTkLabel(
                self.orders_frame,
                text="Brak zamówień do rozliczenia",
                text_color=theme.TEXT_MUTED,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).pack(pady=30)
            return

        for order in orders:
            accent = STATUS_COLORS.get(order.status, theme.TEXT_MUTED)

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
                text=f"Zamówienie #{order.id}  —  Stolik {order.table_id}",
                text_color=theme.TEXT_PRIMARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=0, padx=10, pady=8, sticky="w")

            ctk.CTkLabel(
                row,
                text=STATUS_LABELS.get(order.status, order.status),
                text_color=accent,
                font=ctk.CTkFont(family=theme.FONT, size=11, weight="bold")
            ).grid(row=0, column=1, padx=10, pady=8, sticky="e")

            row.bind("<Button-1>", lambda e, oid=order.id: self.select_order(oid))
            for child in row.winfo_children():
                child.bind("<Button-1>", lambda e, oid=order.id: self.select_order(oid))

    def select_order(self, order_id):
        self.selected_order = order_id
        for widget in self.details_frame.winfo_children():
            widget.destroy()

        details = get_order_details(order_id)
        for order_item, menu_item in details:
            subtotal = float(order_item.unit_price) * order_item.quantity

            row = ctk.CTkFrame(self.details_frame, fg_color="transparent")
            row.pack(fill="x", padx=4, pady=2)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"{menu_item.name}  ×{order_item.quantity}",
                text_color=theme.TEXT_PRIMARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                row,
                text=f"{subtotal:.2f} zł",
                text_color=theme.TEXT_SECONDARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=1, sticky="e")

        totals = calculate_total_with_vat(order_id)

        sep = ctk.CTkFrame(self.details_frame, height=1, fg_color=theme.BORDER)
        sep.pack(fill="x", padx=4, pady=(8, 6))

        for label, value, color in [
            ("Netto:",      f"{totals['net']} zł",   theme.TEXT_MUTED),
            ("VAT (23%):",  f"{totals['vat']} zł",   theme.TEXT_MUTED),
            ("Brutto:",     f"{totals['gross']} zł",  theme.AMBER),
        ]:
            r = ctk.CTkFrame(self.details_frame, fg_color="transparent")
            r.pack(fill="x", padx=4, pady=2)
            r.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(r, text=label, text_color=theme.TEXT_SECONDARY, font=ctk.CTkFont(family=theme.FONT, size=12)).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(r, text=value, text_color=color, font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold")).grid(row=0, column=1, sticky="e")

        self.total_label.configure(text=f"Łącznie: {totals['gross']} zł")

        bill = get_bill_by_order(order_id)
        if bill and bill.pay_method:
            pay_labels = {"card": "💳  Karta płatnicza", "cash": "💵  Gotówka"}
            pay_text = pay_labels.get(bill.pay_method, bill.pay_method)

            ctk.CTkFrame(self.details_frame, height=1, fg_color=theme.BORDER).pack(fill="x", padx=4, pady=(4, 6))

            r = ctk.CTkFrame(self.details_frame, fg_color="transparent")
            r.pack(fill="x", padx=4, pady=2)
            r.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(r, text="Metoda płatności:", text_color=theme.TEXT_SECONDARY,
                         font=ctk.CTkFont(family=theme.FONT, size=12)).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(r, text=pay_text, text_color=theme.TEXT_PRIMARY,
                         font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold")).grid(row=0, column=1, sticky="e")

    def on_pay(self):
        if not self.selected_order:
            return

        bill = get_bill_by_order(self.selected_order)
        if not bill:
            db_method = PAY_METHOD_DB.get(self.pay_method_var.get(), "card")
            bill = create_bill(self.selected_order, db_method)

        if bill:
            pay_bill(bill.id)
            self.selected_order = None
            self.load_orders()
            for widget in self.details_frame.winfo_children():
                widget.destroy()
            self.total_label.configure(text="Łącznie: 0.00 zł")

    def refresh(self):
        self.load_orders()
