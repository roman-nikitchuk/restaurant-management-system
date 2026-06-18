import customtkinter as ctk
from modules.auth import login
from ui import theme


class LoginFrame(ctk.CTkFrame):
    def __init__(self, parent, on_success):
        super().__init__(parent, corner_radius=0, fg_color=theme.BG_MAIN)
        self.on_success = on_success
        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.grid(row=0, column=0)
        card.grid_columnconfigure(0, weight=1)

        # Logo
        logo = ctk.CTkFrame(card, fg_color="transparent")
        logo.grid(row=0, column=0, pady=(36, 0), padx=48)

        ctk.CTkLabel(
            logo, text="🍴",
            font=ctk.CTkFont(family=theme.FONT, size=28)
        ).pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            logo, text="Resto",
            font=ctk.CTkFont(family=theme.FONT, size=22, weight="bold"),
            text_color=theme.AMBER
        ).pack(side="left")

        ctk.CTkLabel(
            card,
            text="Logowanie do systemu",
            font=ctk.CTkFont(family=theme.FONT, size=13),
            text_color=theme.TEXT_MUTED
        ).grid(row=1, column=0, pady=(8, 28), padx=48)

        # Login field
        ctk.CTkLabel(
            card, text="Login",
            font=ctk.CTkFont(family=theme.FONT, size=12),
            text_color=theme.TEXT_SECONDARY
        ).grid(row=2, column=0, padx=48, sticky="w")

        self.login_entry = ctk.CTkEntry(
            card,
            placeholder_text="Wpisz login...",
            width=300,
            height=38,
            corner_radius=8,
            fg_color=theme.BG_MAIN,
            border_color=theme.BORDER,
            border_width=1,
            text_color=theme.TEXT_PRIMARY,
            font=ctk.CTkFont(family=theme.FONT, size=13)
        )
        self.login_entry.grid(row=3, column=0, padx=48, pady=(4, 14))

        # Password field
        ctk.CTkLabel(
            card, text="Hasło",
            font=ctk.CTkFont(family=theme.FONT, size=12),
            text_color=theme.TEXT_SECONDARY
        ).grid(row=4, column=0, padx=48, sticky="w")

        self.password_entry = ctk.CTkEntry(
            card,
            placeholder_text="Wpisz hasło...",
            show="•",
            width=300,
            height=38,
            corner_radius=8,
            fg_color=theme.BG_MAIN,
            border_color=theme.BORDER,
            border_width=1,
            text_color=theme.TEXT_PRIMARY,
            font=ctk.CTkFont(family=theme.FONT, size=13)
        )
        self.password_entry.grid(row=5, column=0, padx=48, pady=(4, 6))
        self.password_entry.bind("<Return>", lambda e: self.on_login())

        # Error message
        self.error_label = ctk.CTkLabel(
            card, text="",
            font=ctk.CTkFont(family=theme.FONT, size=12),
            text_color=theme.RED
        )
        self.error_label.grid(row=6, column=0, pady=(4, 0))

        # Login button
        ctk.CTkButton(
            card,
            text="Zaloguj się",
            width=300,
            height=42,
            corner_radius=8,
            fg_color=theme.AMBER,
            hover_color="#d97706",
            text_color=theme.AMBER_BG,
            font=ctk.CTkFont(family=theme.FONT, size=14, weight="bold"),
            command=self.on_login
        ).grid(row=7, column=0, padx=48, pady=(14, 36))

    def on_login(self):
        login_name = self.login_entry.get().strip()
        password   = self.password_entry.get()

        if not login_name or not password:
            self.error_label.configure(text="Wypełnij wszystkie pola.")
            return

        employee = login(login_name, password)
        if employee:
            self.error_label.configure(text="")
            self.on_success(employee)
        else:
            self.error_label.configure(text="Nieprawidłowy login lub hasło.")
            self.password_entry.delete(0, "end")
