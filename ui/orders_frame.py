import customtkinter as ctk
from modules.orders import get_available_tables, create_order, add_item_to_order, cancel_order
from modules.menu import get_all_menu_items
from ui import theme

class OrdersFrame(ctk.CTkFrame):
    def __init__(self, parent, employee_id):
        super().__init__(parent, corner_radius=0, fg_color=theme.BG_MAIN)
        self.employee_id = employee_id
        self.current_order = None
        self.cart = []
        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self,
            text="Zamówienia",
            font=ctk.CTkFont(family=theme.FONT, size=22, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 12), sticky="w")

        # Left panel
        self.left_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=12, border_width=1, border_color=theme.BORDER)
        self.left_frame.grid(row=1, column=0, sticky="nsew", padx=(20, 8), pady=(0, 20))
        self.left_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self.left_frame,
            text="Nowe zamówienie",
            font=ctk.CTkFont(family=theme.FONT, size=15, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, padx=16, pady=(16, 10), sticky="w")

        form = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))
        form.grid_columnconfigure(1, weight=1)

        for row, label in enumerate(["Stolik:", "Liczba gości:", "Uwagi:"]):
            ctk.CTkLabel(
                form, text=label,
                text_color=theme.TEXT_SECONDARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=row, column=0, padx=(0, 10), pady=6, sticky="w")

        self.table_var = ctk.StringVar()
        self.table_menu = ctk.CTkOptionMenu(
            form,
            variable=self.table_var,
            fg_color=theme.BG_MAIN,
            button_color=theme.AMBER,
            button_hover_color="#d97706",
            text_color=theme.TEXT_PRIMARY,
            dropdown_fg_color=theme.BG_CARD,
            dropdown_text_color=theme.TEXT_PRIMARY,
            dropdown_hover_color=theme.BORDER,
            corner_radius=8,
            height=34
        )
        self.table_menu.grid(row=0, column=1, pady=6, sticky="ew")

        only_digits = (self.register(lambda s: s.isdigit() or s == ""), "%P")
        self.guest_entry = ctk.CTkEntry(
            form,
            placeholder_text="1",
            height=34,
            corner_radius=8,
            fg_color=theme.BG_MAIN,
            border_color=theme.BORDER,
            border_width=1,
            text_color=theme.TEXT_PRIMARY,
            validate="key",
            validatecommand=only_digits
        )
        self.guest_entry.grid(row=1, column=1, pady=6, sticky="ew")

        self.notes_entry = ctk.CTkEntry(
            form,
            placeholder_text="Opcjonalnie...",
            height=34,
            corner_radius=8,
            fg_color=theme.BG_MAIN,
            border_color=theme.BORDER,
            border_width=1,
            text_color=theme.TEXT_PRIMARY
        )
        self.notes_entry.grid(row=2, column=1, pady=6, sticky="ew")

        self.menu_frame = ctk.CTkScrollableFrame(
            self.left_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_CARD
        )
        self.menu_frame.grid(row=2, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.menu_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(2, weight=1)

        ctk.CTkButton(
            self.left_frame,
            text="Utwórz zamówienie",
            height=38,
            corner_radius=8,
            fg_color=theme.AMBER,
            hover_color="#d97706",
            text_color=theme.AMBER_BG,
            font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold"),
            command=self.on_create_order
        ).grid(row=3, column=0, padx=16, pady=(0, 12), sticky="ew")

        # Right panel — cart
        self.right_frame = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=12, border_width=1, border_color=theme.BORDER)
        self.right_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 20), pady=(0, 20))
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.right_frame,
            text="Koszyk",
            font=ctk.CTkFont(family=theme.FONT, size=15, weight="bold"),
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, padx=16, pady=(16, 10), sticky="w")

        self.cart_frame = ctk.CTkScrollableFrame(
            self.right_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_CARD
        )
        self.cart_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.cart_frame.grid_columnconfigure(0, weight=1)

        self.total_label = ctk.CTkLabel(
            self.right_frame,
            text="Łącznie: 0.00 zł",
            font=ctk.CTkFont(family=theme.FONT, size=15, weight="bold"),
            text_color=theme.AMBER
        )
        self.total_label.grid(row=2, column=0, padx=16, pady=8, sticky="e")

        ctk.CTkButton(
            self.right_frame,
            text="✔  Złóż zamówienie",
            height=38,
            corner_radius=8,
            fg_color=theme.GREEN_BG,
            hover_color="#14532d",
            text_color=theme.GREEN,
            border_width=1,
            border_color=theme.GREEN,
            font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold"),
            command=self.on_submit_order
        ).grid(row=3, column=0, padx=16, pady=(0, 6), sticky="ew")

        self.cancel_order_btn = ctk.CTkButton(
            self.right_frame,
            text="✕  Anuluj zamówienie",
            height=36,
            corner_radius=8,
            fg_color=theme.RED_BG,
            hover_color="#450a0a",
            text_color=theme.RED,
            border_width=1,
            border_color=theme.RED,
            font=ctk.CTkFont(family=theme.FONT, size=12),
            command=self.on_cancel_order
        )
        self.cancel_order_btn.grid(row=4, column=0, padx=16, pady=(0, 12), sticky="ew")
        self.cancel_order_btn.grid_remove()

        self.load_tables()
        self.load_menu()

    def load_tables(self):
        tables = get_available_tables()
        options = [f"Stolik {t.number}  (id:{t.id})" for t in tables]
        if options:
            self.table_menu.configure(values=options)
            self.table_var.set(options[0])
        else:
            self.table_menu.configure(values=["Brak wolnych stolików"])
            self.table_var.set("Brak wolnych stolików")

    def load_menu(self):
        for widget in self.menu_frame.winfo_children():
            widget.destroy()

        items = get_all_menu_items()
        for item in items:
            row = ctk.CTkFrame(
                self.menu_frame,
                fg_color=theme.BG_MAIN,
                corner_radius=8,
                border_width=1,
                border_color=theme.BORDER
            )
            row.pack(fill="x", padx=4, pady=3)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=item.name,
                text_color=theme.TEXT_PRIMARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=0, padx=10, pady=6, sticky="w")

            ctk.CTkLabel(
                row,
                text=f"{item.price} zł",
                text_color=theme.AMBER,
                font=ctk.CTkFont(family=theme.FONT, size=12, weight="bold")
            ).grid(row=0, column=1, padx=6, pady=6)

            ctk.CTkButton(
                row,
                text="+",
                width=32,
                height=28,
                corner_radius=6,
                fg_color=theme.AMBER_BG,
                hover_color="#292210",
                text_color=theme.AMBER,
                border_width=1,
                border_color=theme.AMBER,
                font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
                command=lambda i=item: self.add_to_cart(i)
            ).grid(row=0, column=2, padx=(0, 8), pady=6)

    def add_to_cart(self, item):
        for cart_item in self.cart:
            if cart_item["id"] == item.id:
                cart_item["quantity"] += 1
                self.render_cart()
                return
        self.cart.append({
            "id": item.id,
            "name": item.name,
            "price": float(item.price),
            "quantity": 1
        })
        self.render_cart()

    def render_cart(self):
        for widget in self.cart_frame.winfo_children():
            widget.destroy()

        total = 0
        for cart_item in self.cart:
            subtotal = cart_item["price"] * cart_item["quantity"]
            total += subtotal

            row = ctk.CTkFrame(
                self.cart_frame,
                fg_color=theme.BG_MAIN,
                corner_radius=8,
                border_width=1,
                border_color=theme.BORDER
            )
            row.pack(fill="x", padx=4, pady=3)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"{cart_item['name']}  ×{cart_item['quantity']}",
                text_color=theme.TEXT_PRIMARY,
                font=ctk.CTkFont(family=theme.FONT, size=13)
            ).grid(row=0, column=0, padx=10, pady=7, sticky="w")

            ctk.CTkLabel(
                row,
                text=f"{subtotal:.2f} zł",
                text_color=theme.AMBER,
                font=ctk.CTkFont(family=theme.FONT, size=12, weight="bold")
            ).grid(row=0, column=1, padx=6, pady=7)

            ctk.CTkButton(
                row,
                text="✕",
                width=28,
                height=26,
                corner_radius=6,
                fg_color=theme.RED_BG,
                hover_color="#450a0a",
                text_color=theme.RED,
                border_width=1,
                border_color=theme.RED,
                font=ctk.CTkFont(family=theme.FONT, size=12),
                command=lambda ci=cart_item: self.remove_from_cart(ci)
            ).grid(row=0, column=2, padx=(0, 8), pady=7)

        self.total_label.configure(text=f"Łącznie: {total:.2f} zł")

    def remove_from_cart(self, cart_item):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Potwierdzenie")
        dialog.geometry("320x160")
        dialog.configure(fg_color=theme.BG_CARD)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text=f"Usunąć '{cart_item['name']}' z koszyka?",
            text_color=theme.TEXT_PRIMARY,
            font=ctk.CTkFont(family=theme.FONT, size=13),
            wraplength=280
        ).pack(padx=20, pady=24)

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=(0, 16))

        def confirm():
            self.cart = [i for i in self.cart if i["id"] != cart_item["id"]]
            self.render_cart()
            dialog.destroy()

        ctk.CTkButton(
            btn_frame, text="Usuń",
            width=100, height=34, corner_radius=8,
            fg_color=theme.RED_BG, hover_color="#450a0a",
            text_color=theme.RED, border_width=1, border_color=theme.RED,
            command=confirm
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            btn_frame, text="Anuluj",
            width=100, height=34, corner_radius=8,
            fg_color="transparent", hover_color=theme.BORDER,
            text_color=theme.TEXT_SECONDARY, border_width=1, border_color=theme.BORDER,
            command=dialog.destroy
        ).pack(side="left", padx=8)

    def on_create_order(self):
        if self.current_order and self.cart:
            self._show_message("Masz aktywne zamówienie z pozycjami. Złóż je lub anuluj przed utworzeniem nowego.", error=True)
            return
        if self.current_order and not self.cart:
            cancel_order(self.current_order.id)
            self.current_order = None
            self.cancel_order_btn.grid_remove()

        table_str = self.table_var.get()
        if "id:" not in table_str:
            return

        try:
            guest_count = int(self.guest_entry.get() or 1)
            if guest_count <= 0:
                raise ValueError
        except ValueError:
            self._show_message("Podaj poprawną liczbę gości (liczba całkowita > 0).", error=True)
            return

        table_id = int(table_str.split("id:")[1].replace(")", ""))
        notes = self.notes_entry.get()

        self.current_order = create_order(
            table_id=table_id,
            employee_id=self.employee_id,
            guest_count=guest_count,
            notes=notes
        )

        if self.current_order:
            self.cancel_order_btn.grid()
            self.load_tables()

    def on_submit_order(self):
        if not self.current_order:
            self._show_message("Najpierw utwórz zamówienie!", error=True)
            return
        if not self.cart:
            self._show_message("Dodaj co najmniej jedną pozycję!", error=True)
            return

        for cart_item in self.cart:
            add_item_to_order(
                order_id=self.current_order.id,
                menu_item_id=cart_item["id"],
                quantity=cart_item["quantity"]
            )

        self.cart = []
        self.current_order = None
        self.render_cart()
        self.cancel_order_btn.grid_remove()
        self.load_tables()
        self._show_message("Zamówienie złożone pomyślnie!")

    def on_cancel_order(self):
        if not self.current_order:
            return
        cancel_order(self.current_order.id)
        self.current_order = None
        self.cart = []
        self.render_cart()
        self.cancel_order_btn.grid_remove()
        self.load_tables()

    def _show_message(self, text, error=False):
        bg     = theme.RED_BG  if error else theme.GREEN_BG
        border = theme.RED     if error else theme.GREEN
        color  = theme.RED     if error else theme.GREEN

        toast = ctk.CTkToplevel(self)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        toast.configure(fg_color=border)

        inner = ctk.CTkFrame(toast, fg_color=bg, corner_radius=10, border_width=0)
        inner.pack(padx=1, pady=1, fill="both", expand=True)

        ctk.CTkLabel(
            inner,
            text=text,
            text_color=color,
            font=ctk.CTkFont(family=theme.FONT, size=13, weight="bold")
        ).pack(padx=24, pady=14)

        toast.update_idletasks()
        pw = self.winfo_width()
        px = self.winfo_rootx()
        py = self.winfo_rooty()
        tw = toast.winfo_width()
        toast.geometry(f"+{px + (pw - tw) // 2}+{py + 24}")

        def close():
            try:
                toast.destroy()
            except Exception:
                pass

        self.after(2500, close)

    def refresh(self):
        if self.current_order and not self.cart:
            cancel_order(self.current_order.id)
            self.current_order = None
            self.cancel_order_btn.grid_remove()
        self.load_tables()
        self.load_menu()
