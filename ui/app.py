import customtkinter as ctk
from ui.login_frame import LoginFrame
from ui.menu_frame import MenuFrame
from ui.orders_frame import OrdersFrame
from ui.kitchen_frame import KitchenFrame
from ui.billing_frame import BillingFrame
from ui.history_frame import HistoryFrame
from ui import theme

ROLE_PANELS = {
    "kelner":    [("☰   Menu", "menu"), ("🧾   Zamówienia", "orders"), ("💳   Rachunek", "billing")],
    "kucharz":   [("🍳   Kuchnia", "kitchen")],
    "kierownik": [("☰   Menu", "menu"), ("🧾   Zamówienia", "orders"), ("🍳   Kuchnia", "kitchen"), ("💳   Rachunek", "billing"), ("🕐   Historia", "history")],
}


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("System zarządzania restauracją")
        self.geometry("1280x750")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=theme.BG_MAIN)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.employee = None
        self.buttons = {}
        self.frames = {}
        self.sidebar = None
        self.main_frame = None

        self._login_frame = LoginFrame(self, on_success=self._on_login)
        self._login_frame.grid(row=0, column=0, sticky="nsew")

    def _on_login(self, employee):
        self.employee = employee
        self._login_frame.grid_remove()
        self._build_main_ui()

    def _build_main_ui(self):
        role_name = self.employee.role_name
        panels = ROLE_PANELS.get(role_name, [])

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0, fg_color=theme.BG_SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(len(panels) + 3, weight=1)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_propagate(False)

        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=(24, 4), sticky="ew")

        ctk.CTkLabel(
            logo_frame, text="🍴",
            font=ctk.CTkFont(family=theme.FONT, size=20)
        ).pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            logo_frame, text="Resto",
            font=ctk.CTkFont(family=theme.FONT, size=17, weight="bold"),
            text_color=theme.AMBER
        ).pack(side="left")

        # Logged-in user info
        ctk.CTkLabel(
            self.sidebar,
            text=f"{self.employee.name}  ·  {self.employee.role_name}",
            font=ctk.CTkFont(family=theme.FONT, size=11),
            text_color=theme.TEXT_MUTED
        ).grid(row=1, column=0, padx=20, pady=(0, 8), sticky="w")

        ctk.CTkFrame(self.sidebar, height=1, fg_color=theme.BORDER).grid(
            row=2, column=0, sticky="ew", padx=16, pady=(0, 10)
        )

        # Nav buttons
        self.buttons = {}
        for i, (label, key) in enumerate(panels):
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                corner_radius=8,
                height=42,
                border_width=0,
                fg_color="transparent",
                text_color=theme.TEXT_MUTED,
                hover_color=theme.BORDER,
                font=ctk.CTkFont(family=theme.FONT, size=13),
                command=lambda k=key: self.show_frame(k)
            )
            btn.grid(row=i + 3, column=0, padx=12, pady=2, sticky="ew")
            self.buttons[key] = btn

        # Logout button at bottom
        ctk.CTkButton(
            self.sidebar,
            text="⬡  Wyloguj",
            anchor="w",
            corner_radius=8,
            height=38,
            border_width=0,
            fg_color="transparent",
            text_color=theme.TEXT_MUTED,
            hover_color=theme.BORDER,
            font=ctk.CTkFont(family=theme.FONT, size=12),
            command=self._logout
        ).grid(row=len(panels) + 3, column=0, padx=12, pady=(0, 16), sticky="sew")

        # Main content area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=theme.BG_MAIN)
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

        # Build frames for allowed panels only
        frame_classes = {
            "menu":    lambda: MenuFrame(self.main_frame),
            "orders":  lambda: OrdersFrame(self.main_frame, self.employee.id),
            "kitchen": lambda: KitchenFrame(self.main_frame),
            "billing": lambda: BillingFrame(self.main_frame),
            "history": lambda: HistoryFrame(self.main_frame),
        }

        self.frames = {}
        for _, key in panels:
            self.frames[key] = frame_classes[key]()
            self.frames[key].grid(row=0, column=0, sticky="nsew")

        if panels:
            self.show_frame(panels[0][1])

    def show_frame(self, key):
        for k, btn in self.buttons.items():
            if k == key:
                btn.configure(
                    fg_color=theme.AMBER_BG,
                    text_color=theme.AMBER,
                    border_width=1,
                    border_color=theme.AMBER
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=theme.TEXT_MUTED,
                    border_width=0
                )
        for frame in self.frames.values():
            frame.grid_remove()
        self.frames[key].grid(row=0, column=0, sticky="nsew")
        if hasattr(self.frames[key], "refresh"):
            self.frames[key].refresh()

    def _logout(self):
        self.employee = None
        self.buttons = {}
        self.frames = {}

        if self.sidebar:
            self.sidebar.destroy()
            self.sidebar = None
        if self.main_frame:
            self.main_frame.destroy()
            self.main_frame = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        self._login_frame = LoginFrame(self, on_success=self._on_login)
        self._login_frame.grid(row=0, column=0, columnspan=2, sticky="nsew")
