import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import datetime
import hashlib
import random
import string

# ─────────────────────────────────────────────
#  DATA STORE  (JSON file on disk)
# ─────────────────────────────────────────────
DATA_FILE = "bank_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"accounts": {}, "admin_pin": hashlib.sha256("1234".encode()).hexdigest()}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def hash_pin(pin):
    return hashlib.sha256(str(pin).encode()).hexdigest()

def gen_acc_no():
    return "ACC" + "".join(random.choices(string.digits, k=8))

# ─────────────────────────────────────────────
#  COLORS & FONTS
# ─────────────────────────────────────────────
BG       = "#0D1117"
PANEL    = "#161B22"
CARD     = "#1C2128"
BORDER   = "#30363D"
ACCENT   = "#2DD4BF"        # teal
ACCENT2  = "#F59E0B"        # amber
DANGER   = "#EF4444"
SUCCESS  = "#22C55E"
TEXT     = "#E6EDF3"
MUTED    = "#8B949E"

FONT_H1  = ("Georgia", 22, "bold")
FONT_H2  = ("Georgia", 15, "bold")
FONT_H3  = ("Courier New", 12, "bold")
FONT_B   = ("Courier New", 11)
FONT_SM  = ("Courier New", 9)

# ─────────────────────────────────────────────
#  HELPER WIDGETS
# ─────────────────────────────────────────────
def styled_btn(parent, text, cmd, color=ACCENT, fg=BG, **kw):
    b = tk.Button(parent, text=text, command=cmd,
                  bg=color, fg=fg, activebackground=color,
                  activeforeground=fg, relief="flat", cursor="hand2",
                  font=FONT_H3, padx=14, pady=7, bd=0, **kw)
    b.bind("<Enter>", lambda e: b.config(bg=_lighten(color)))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b

def _lighten(hex_color):
    # brighten a hex colour slightly for hover
    r = min(255, int(hex_color[1:3], 16) + 25)
    g = min(255, int(hex_color[3:5], 16) + 25)
    b = min(255, int(hex_color[5:7], 16) + 25)
    return f"#{r:02x}{g:02x}{b:02x}"

def labeled_entry(parent, label, show=None):
    tk.Label(parent, text=label, bg=PANEL, fg=MUTED, font=FONT_SM).pack(anchor="w", pady=(8,1))
    e = tk.Entry(parent, bg=CARD, fg=TEXT, insertbackground=ACCENT,
                 relief="flat", font=FONT_B, bd=0,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=ACCENT, show=show)
    e.pack(fill="x", ipady=6)
    return e

def card_frame(parent, **kw):
    return tk.Frame(parent, bg=CARD, bd=0,
                    highlightthickness=1, highlightbackground=BORDER, **kw)

def separator(parent):
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=10)

# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GGBanK — Management System")
        self.geometry("1050x680")
        self.minsize(900, 600)
        self.config(bg=BG)
        self.resizable(True, True)

        self.data = load_data()
        self.current_user = None   # account_number or "admin"

        self._build_login_screen()

    # ── SCREENS ──────────────────────────────

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _build_login_screen(self):
        self._clear()
        self.current_user = None

        # left banner
        left = tk.Frame(self, bg=ACCENT, width=340)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="GG\nBANK", bg=ACCENT, fg=BG,
                 font=("Georgia", 38, "bold"), justify="center").pack(pady=(80,4))
        tk.Label(left, text="Your trusted digital bank", bg=ACCENT, fg=BG,
                 font=("Georgia", 11, "italic")).pack()

        # decorative lines
        for _ in range(6):
            tk.Frame(left, bg=BG, height=2).pack(fill="x", padx=30, pady=8)

        tk.Label(left, text="EST. 2024", bg=ACCENT, fg=BG,
                 font=FONT_SM).pack(side="bottom", pady=20)

        # right login panel
        right = tk.Frame(self, bg=BG)
        right.pack(side="right", fill="both", expand=True)

        center = tk.Frame(right, bg=BG)
        center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="Welcome Back", bg=BG, fg=TEXT, font=FONT_H1).pack(pady=(0,4))
        tk.Label(center, text="Sign in to your account", bg=BG, fg=MUTED, font=FONT_B).pack()

        separator(center)

        form = tk.Frame(center, bg=PANEL, padx=30, pady=30,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(ipadx=10)

        self._login_acc = labeled_entry(form, "Account Number / 'admin'")
        self._login_pin = labeled_entry(form, "PIN", show="●")

        tk.Frame(form, bg=PANEL, height=10).pack()
        styled_btn(form, "  LOGIN  ", self._do_login).pack(fill="x")

        separator(center)
        styled_btn(center, "+ Open New Account", self._build_register_screen,
                   color=PANEL, fg=ACCENT).pack()

    def _build_register_screen(self):
        self._clear()

        tk.Label(self, text="← Back", bg=BG, fg=ACCENT,
                 font=FONT_B, cursor="hand2").pack(anchor="nw", padx=20, pady=12,
                 side="top")
        self.winfo_children()[-1].bind("<Button-1>", lambda e: self._build_login_screen())

        wrap = tk.Frame(self, bg=BG)
        wrap.pack(expand=True, fill="both")

        center = tk.Frame(wrap, bg=BG)
        center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="Open an Account", bg=BG, fg=TEXT, font=FONT_H1).pack(pady=(0,4))
        tk.Label(center, text="Fill in your details below", bg=BG, fg=MUTED, font=FONT_B).pack()
        separator(center)

        form = tk.Frame(center, bg=PANEL, padx=30, pady=20,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(ipadx=10)

        self._r_name  = labeled_entry(form, "Full Name")
        self._r_email = labeled_entry(form, "Email Address")
        self._r_phone = labeled_entry(form, "Phone Number")
        self._r_pin   = labeled_entry(form, "Create PIN (4-digit)", show="●")
        self._r_pin2  = labeled_entry(form, "Confirm PIN", show="●")
        self._r_dep   = labeled_entry(form, "Initial Deposit (₹)")

        tk.Frame(form, bg=PANEL, height=10).pack()
        styled_btn(form, "  CREATE ACCOUNT  ", self._do_register).pack(fill="x")

    def _build_dashboard(self):
        self._clear()
        acc = self.data["accounts"][self.current_user]

        # ── TOP BAR ──
        bar = tk.Frame(self, bg=PANEL, height=56)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        tk.Label(bar, text="  NOVABANK", bg=PANEL, fg=ACCENT,
                 font=("Georgia", 16, "bold")).pack(side="left", padx=10)
        tk.Label(bar, text=f"  {acc['name']}", bg=PANEL, fg=TEXT,
                 font=FONT_B).pack(side="left", padx=20)
        styled_btn(bar, "Logout", self._build_login_screen,
                   color=DANGER, fg=TEXT).pack(side="right", padx=12, pady=8)

        # ── BODY ──
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        # ── SIDEBAR ──
        side = tk.Frame(body, bg=PANEL, width=200)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        self._content = tk.Frame(body, bg=BG)
        self._content.pack(side="right", fill="both", expand=True)

        def nav_btn(label, cmd):
            b = tk.Button(side, text=label, command=cmd,
                          bg=PANEL, fg=TEXT, activebackground=CARD,
                          activeforeground=ACCENT, relief="flat",
                          font=FONT_B, anchor="w", padx=20, pady=10,
                          cursor="hand2", bd=0)
            b.pack(fill="x")
            return b

        tk.Label(side, text="MENU", bg=PANEL, fg=MUTED,
                 font=FONT_SM).pack(anchor="w", padx=20, pady=(20,4))

        nav_btn("🏠  Overview",      lambda: self._show_overview())
        nav_btn("💰  Deposit",       lambda: self._show_deposit())
        nav_btn("🏧  Withdraw",      lambda: self._show_withdraw())
        nav_btn("🔄  Transfer",      lambda: self._show_transfer())
        nav_btn("📋  Transactions",  lambda: self._show_transactions())
        nav_btn("👤  My Profile",    lambda: self._show_profile())
        nav_btn("🔑  Change PIN",    lambda: self._show_change_pin())

        self._show_overview()

    def _build_admin_dashboard(self):
        self._clear()

        bar = tk.Frame(self, bg=PANEL, height=56)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text="  NOVABANK — ADMIN PANEL", bg=PANEL, fg=ACCENT2,
                 font=("Georgia", 15, "bold")).pack(side="left", padx=10)
        styled_btn(bar, "Logout", self._build_login_screen,
                   color=DANGER, fg=TEXT).pack(side="right", padx=12, pady=8)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        side = tk.Frame(body, bg=PANEL, width=200)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        self._content = tk.Frame(body, bg=BG)
        self._content.pack(side="right", fill="both", expand=True)

        def nav_btn(label, cmd):
            b = tk.Button(side, text=label, command=cmd,
                          bg=PANEL, fg=TEXT, activebackground=CARD,
                          activeforeground=ACCENT2, relief="flat",
                          font=FONT_B, anchor="w", padx=20, pady=10,
                          cursor="hand2", bd=0)
            b.pack(fill="x")
            return b

        tk.Label(side, text="ADMIN", bg=PANEL, fg=MUTED,
                 font=FONT_SM).pack(anchor="w", padx=20, pady=(20,4))

        nav_btn("📊  All Accounts",  self._admin_all_accounts)
        nav_btn("🔍  Search Account",self._admin_search)
        nav_btn("🗑  Delete Account", self._admin_delete)
        nav_btn("📈  Bank Summary",  self._admin_summary)

        self._admin_all_accounts()

    # ── AUTH ACTIONS ─────────────────────────

    def _do_login(self):
        acc_no = self._login_acc.get().strip()
        pin    = self._login_pin.get().strip()

        if acc_no.lower() == "admin":
            if hash_pin(pin) == self.data["admin_pin"]:
                self.current_user = "admin"
                self._build_admin_dashboard()
            else:
                messagebox.showerror("Error", "Wrong admin PIN")
            return

        accs = self.data["accounts"]
        if acc_no not in accs:
            messagebox.showerror("Error", "Account not found")
            return
        if hash_pin(pin) != accs[acc_no]["pin"]:
            messagebox.showerror("Error", "Incorrect PIN")
            return

        self.current_user = acc_no
        self._build_dashboard()

    def _do_register(self):
        name  = self._r_name.get().strip()
        email = self._r_email.get().strip()
        phone = self._r_phone.get().strip()
        pin   = self._r_pin.get().strip()
        pin2  = self._r_pin2.get().strip()
        dep   = self._r_dep.get().strip()

        if not all([name, email, phone, pin, dep]):
            messagebox.showerror("Error", "All fields are required"); return
        if pin != pin2:
            messagebox.showerror("Error", "PINs do not match"); return
        if not pin.isdigit() or len(pin) != 4:
            messagebox.showerror("Error", "PIN must be 4 digits"); return
        try:
            dep_amt = float(dep)
            if dep_amt < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid deposit amount"); return

        acc_no = gen_acc_no()
        while acc_no in self.data["accounts"]:
            acc_no = gen_acc_no()

        self.data["accounts"][acc_no] = {
            "name":         name,
            "email":        email,
            "phone":        phone,
            "pin":          hash_pin(pin),
            "balance":      dep_amt,
            "created":      str(datetime.date.today()),
            "transactions": [
                {"type": "Initial Deposit", "amount": dep_amt,
                 "date": str(datetime.datetime.now()), "balance": dep_amt}
            ]
        }
        save_data(self.data)
        messagebox.showinfo("Success",
            f"Account created!\nYour Account Number:\n{acc_no}\n\nPlease save this!")
        self._build_login_screen()

    # ── DASHBOARD VIEWS ──────────────────────

    def _clear_content(self):
        for w in self._content.winfo_children():
            w.destroy()

    def _show_overview(self):
        self._clear_content()
        acc = self.data["accounts"][self.current_user]
        c = self._content

        tk.Label(c, text="Account Overview", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))
        tk.Label(c, text=f"Account No: {self.current_user}", bg=BG, fg=MUTED, font=FONT_SM).pack(anchor="w", padx=30)

        separator(tk.Frame(c, bg=BG)); # just for spacing

        cards = tk.Frame(c, bg=BG)
        cards.pack(fill="x", padx=30)

        def stat_card(parent, label, value, color):
            f = card_frame(parent, padx=20, pady=16)
            f.pack(side="left", padx=(0,14), ipadx=10)
            tk.Label(f, text=label, bg=CARD, fg=MUTED, font=FONT_SM).pack(anchor="w")
            tk.Label(f, text=value, bg=CARD, fg=color, font=("Georgia", 20, "bold")).pack(anchor="w", pady=(4,0))

        bal = acc["balance"]
        tx  = acc["transactions"]
        last_tx = tx[-1] if tx else None

        stat_card(cards, "Current Balance", f"₹{bal:,.2f}", ACCENT)
        stat_card(cards, "Total Transactions", str(len(tx)), ACCENT2)
        stat_card(cards, "Joined", acc["created"], TEXT)

        separator(tk.Frame(c, bg=BG))

        tk.Label(c, text="Recent Transactions", bg=BG, fg=TEXT, font=FONT_H3).pack(anchor="w", padx=30, pady=(0,8))
        self._tx_table(c, tx[-5:][::-1], padx=30)

    def _tx_table(self, parent, txs, padx=0):
        if not txs:
            tk.Label(parent, text="No transactions yet.", bg=BG, fg=MUTED, font=FONT_B).pack(padx=padx)
            return

        tbl = tk.Frame(parent, bg=BG)
        tbl.pack(fill="x", padx=padx)

        headers = ["Type", "Amount (₹)", "Date", "Balance (₹)"]
        widths   = [20, 14, 22, 14]
        for i, (h, w) in enumerate(zip(headers, widths)):
            tk.Label(tbl, text=h.ljust(w), bg=BG, fg=MUTED,
                     font=FONT_SM).grid(row=0, column=i, sticky="w", padx=6, pady=2)

        for r, tx in enumerate(txs, 1):
            color = SUCCESS if "Deposit" in tx["type"] or "Received" in tx["type"] else DANGER
            vals = [tx["type"], f"{tx['amount']:,.2f}",
                    tx["date"][:19], f"{tx['balance']:,.2f}"]
            for i, (v, w) in enumerate(zip(vals, widths)):
                fg = color if i == 1 else TEXT
                tk.Label(tbl, text=v[:w].ljust(w), bg=BG, fg=fg,
                         font=FONT_SM).grid(row=r, column=i, sticky="w", padx=6, pady=1)

    def _show_deposit(self):
        self._clear_content()
        c = self._content
        tk.Label(c, text="Deposit Money", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))

        form = tk.Frame(c, bg=PANEL, padx=30, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(padx=30, pady=20, anchor="w")

        amount_e = labeled_entry(form, "Amount to Deposit (₹)")
        note_e   = labeled_entry(form, "Note (optional)")

        def do_deposit():
            try:
                amt = float(amount_e.get().strip())
                if amt <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Enter a valid positive amount"); return

            acc = self.data["accounts"][self.current_user]
            acc["balance"] += amt
            acc["transactions"].append({
                "type": "Deposit" + (f" ({note_e.get().strip()})" if note_e.get().strip() else ""),
                "amount": amt, "date": str(datetime.datetime.now()),
                "balance": acc["balance"]
            })
            save_data(self.data)
            messagebox.showinfo("Success", f"₹{amt:,.2f} deposited successfully!")
            amount_e.delete(0, "end"); note_e.delete(0, "end")
            self._show_overview()

        tk.Frame(form, bg=PANEL, height=10).pack()
        styled_btn(form, "  DEPOSIT  ", do_deposit, color=SUCCESS).pack(fill="x")

    def _show_withdraw(self):
        self._clear_content()
        c = self._content
        tk.Label(c, text="Withdraw Money", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))

        form = tk.Frame(c, bg=PANEL, padx=30, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(padx=30, pady=20, anchor="w")

        amount_e = labeled_entry(form, "Amount to Withdraw (₹)")

        def do_withdraw():
            try:
                amt = float(amount_e.get().strip())
                if amt <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Enter a valid positive amount"); return

            acc = self.data["accounts"][self.current_user]
            if amt > acc["balance"]:
                messagebox.showerror("Error", "Insufficient balance"); return

            acc["balance"] -= amt
            acc["transactions"].append({
                "type": "Withdrawal", "amount": amt,
                "date": str(datetime.datetime.now()), "balance": acc["balance"]
            })
            save_data(self.data)
            messagebox.showinfo("Success", f"₹{amt:,.2f} withdrawn successfully!")
            amount_e.delete(0, "end")
            self._show_overview()

        tk.Frame(form, bg=PANEL, height=10).pack()
        styled_btn(form, "  WITHDRAW  ", do_withdraw, color=ACCENT2, fg=BG).pack(fill="x")

    def _show_transfer(self):
        self._clear_content()
        c = self._content
        tk.Label(c, text="Transfer Funds", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))

        form = tk.Frame(c, bg=PANEL, padx=30, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(padx=30, pady=20, anchor="w")

        to_e     = labeled_entry(form, "Recipient Account Number")
        amount_e = labeled_entry(form, "Amount (₹)")
        note_e   = labeled_entry(form, "Note (optional)")

        def do_transfer():
            to_acc = to_e.get().strip()
            try:
                amt = float(amount_e.get().strip())
                if amt <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Enter a valid amount"); return

            if to_acc == self.current_user:
                messagebox.showerror("Error", "Cannot transfer to yourself"); return
            if to_acc not in self.data["accounts"]:
                messagebox.showerror("Error", "Recipient account not found"); return

            src = self.data["accounts"][self.current_user]
            dst = self.data["accounts"][to_acc]

            if amt > src["balance"]:
                messagebox.showerror("Error", "Insufficient balance"); return

            note = note_e.get().strip()
            src["balance"] -= amt
            dst["balance"] += amt
            ts = str(datetime.datetime.now())

            src["transactions"].append({
                "type": f"Transfer to {to_acc}" + (f" ({note})" if note else ""),
                "amount": amt, "date": ts, "balance": src["balance"]
            })
            dst["transactions"].append({
                "type": f"Received from {self.current_user}" + (f" ({note})" if note else ""),
                "amount": amt, "date": ts, "balance": dst["balance"]
            })
            save_data(self.data)
            messagebox.showinfo("Success",
                f"₹{amt:,.2f} transferred to {dst['name']} ({to_acc})!")
            to_e.delete(0, "end"); amount_e.delete(0, "end"); note_e.delete(0, "end")
            self._show_overview()

        tk.Frame(form, bg=PANEL, height=10).pack()
        styled_btn(form, "  TRANSFER  ", do_transfer, color=ACCENT).pack(fill="x")

    def _show_transactions(self):
        self._clear_content()
        c = self._content
        acc = self.data["accounts"][self.current_user]

        tk.Label(c, text="All Transactions", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))
        tk.Label(c, text=f"Total: {len(acc['transactions'])} transactions",
                 bg=BG, fg=MUTED, font=FONT_SM).pack(anchor="w", padx=30)

        separator(tk.Frame(c, bg=BG))

        scroll_frame = tk.Frame(c, bg=BG)
        scroll_frame.pack(fill="both", expand=True, padx=30)

        canvas  = tk.Canvas(scroll_frame, bg=BG, highlightthickness=0)
        scrollb = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        inner   = tk.Frame(canvas, bg=BG)

        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollb.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollb.pack(side="right", fill="y")

        self._tx_table(inner, acc["transactions"][::-1])

    def _show_profile(self):
        self._clear_content()
        c = self._content
        acc = self.data["accounts"][self.current_user]

        tk.Label(c, text="My Profile", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))

        form = card_frame(c, padx=30, pady=24)
        form.pack(padx=30, pady=20, anchor="w")

        fields = [("Full Name", "name"), ("Email", "email"),
                  ("Phone", "phone"), ("Account No", None),
                  ("Member Since", "created")]

        for label, key in fields:
            row = tk.Frame(form, bg=CARD)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"{label}:", bg=CARD, fg=MUTED,
                     font=FONT_SM, width=14, anchor="w").pack(side="left")
            val = self.current_user if key is None else acc.get(key, "")
            tk.Label(row, text=val, bg=CARD, fg=TEXT, font=FONT_B).pack(side="left")

        separator(form)

        def save_profile():
            acc["name"]  = name_e.get().strip() or acc["name"]
            acc["email"] = email_e.get().strip() or acc["email"]
            acc["phone"] = phone_e.get().strip() or acc["phone"]
            save_data(self.data)
            messagebox.showinfo("Saved", "Profile updated!")
            self._show_profile()

        tk.Label(form, text="Edit Details", bg=CARD, fg=TEXT, font=FONT_H3).pack(anchor="w", pady=(0,4))
        name_e  = labeled_entry(form, "New Name")
        email_e = labeled_entry(form, "New Email")
        phone_e = labeled_entry(form, "New Phone")
        tk.Frame(form, bg=CARD, height=8).pack()
        styled_btn(form, "  SAVE CHANGES  ", save_profile).pack(fill="x")

    def _show_change_pin(self):
        self._clear_content()
        c = self._content
        tk.Label(c, text="Change PIN", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))

        form = tk.Frame(c, bg=PANEL, padx=30, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(padx=30, pady=20, anchor="w")

        old_e  = labeled_entry(form, "Current PIN", show="●")
        new_e  = labeled_entry(form, "New PIN (4-digit)", show="●")
        new2_e = labeled_entry(form, "Confirm New PIN", show="●")

        def do_change():
            acc = self.data["accounts"][self.current_user]
            if hash_pin(old_e.get().strip()) != acc["pin"]:
                messagebox.showerror("Error", "Current PIN is wrong"); return
            new = new_e.get().strip()
            if new != new2_e.get().strip():
                messagebox.showerror("Error", "New PINs do not match"); return
            if not new.isdigit() or len(new) != 4:
                messagebox.showerror("Error", "PIN must be 4 digits"); return
            acc["pin"] = hash_pin(new)
            save_data(self.data)
            messagebox.showinfo("Success", "PIN changed successfully!")
            old_e.delete(0, "end"); new_e.delete(0, "end"); new2_e.delete(0, "end")

        tk.Frame(form, bg=PANEL, height=10).pack()
        styled_btn(form, "  CHANGE PIN  ", do_change, color=ACCENT2, fg=BG).pack(fill="x")

    # ── ADMIN VIEWS ──────────────────────────

    def _admin_all_accounts(self):
        self._clear_content()
        c = self._content
        accs = self.data["accounts"]

        tk.Label(c, text="All Accounts", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))
        tk.Label(c, text=f"{len(accs)} total accounts",
                 bg=BG, fg=MUTED, font=FONT_SM).pack(anchor="w", padx=30)

        separator(tk.Frame(c, bg=BG))

        scroll_frame = tk.Frame(c, bg=BG)
        scroll_frame.pack(fill="both", expand=True, padx=30)

        canvas  = tk.Canvas(scroll_frame, bg=BG, highlightthickness=0)
        scrollb = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        inner   = tk.Frame(canvas, bg=BG)
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollb.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollb.pack(side="right", fill="y")

        headers = ["Account No", "Name", "Email", "Phone", "Balance (₹)", "Joined"]
        widths  = [14, 18, 22, 14, 14, 12]
        for i, (h, w) in enumerate(zip(headers, widths)):
            tk.Label(inner, text=h.ljust(w), bg=BG, fg=MUTED,
                     font=FONT_SM).grid(row=0, column=i, sticky="w", padx=6, pady=4)

        for r, (acc_no, acc) in enumerate(accs.items(), 1):
            vals = [acc_no, acc["name"], acc["email"],
                    acc["phone"], f"{acc['balance']:,.2f}", acc["created"]]
            for i, (v, w) in enumerate(zip(vals, widths)):
                fg = ACCENT if i == 0 else (SUCCESS if i == 4 else TEXT)
                tk.Label(inner, text=str(v)[:w].ljust(w), bg=BG, fg=fg,
                         font=FONT_SM).grid(row=r, column=i, sticky="w", padx=6, pady=1)

    def _admin_search(self):
        self._clear_content()
        c = self._content
        tk.Label(c, text="Search Account", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))

        form = tk.Frame(c, bg=PANEL, padx=30, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(padx=30, pady=20, anchor="w")

        q_e = labeled_entry(form, "Account Number or Name")
        result_frame = tk.Frame(c, bg=BG)
        result_frame.pack(fill="x", padx=30)

        def do_search():
            for w in result_frame.winfo_children(): w.destroy()
            q = q_e.get().strip().lower()
            found = {k: v for k, v in self.data["accounts"].items()
                     if q in k.lower() or q in v["name"].lower()}
            if not found:
                tk.Label(result_frame, text="No accounts found.", bg=BG, fg=MUTED, font=FONT_B).pack()
                return
            for acc_no, acc in found.items():
                row = card_frame(result_frame, padx=16, pady=10)
                row.pack(fill="x", pady=4)
                tk.Label(row, text=f"{acc_no}  |  {acc['name']}  |  ₹{acc['balance']:,.2f}",
                         bg=CARD, fg=TEXT, font=FONT_B).pack(anchor="w")
                tk.Label(row, text=f"{acc['email']}  |  {acc['phone']}  |  Joined: {acc['created']}",
                         bg=CARD, fg=MUTED, font=FONT_SM).pack(anchor="w")

        styled_btn(form, "  SEARCH  ", do_search).pack(fill="x")

    def _admin_delete(self):
        self._clear_content()
        c = self._content
        tk.Label(c, text="Delete Account", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))
        tk.Label(c, text="⚠ This action is irreversible.", bg=BG, fg=DANGER, font=FONT_SM).pack(anchor="w", padx=30)

        form = tk.Frame(c, bg=PANEL, padx=30, pady=24,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(padx=30, pady=20, anchor="w")

        acc_e = labeled_entry(form, "Account Number to Delete")

        def do_delete():
            acc_no = acc_e.get().strip()
            if acc_no not in self.data["accounts"]:
                messagebox.showerror("Error", "Account not found"); return
            name = self.data["accounts"][acc_no]["name"]
            if messagebox.askyesno("Confirm",
                    f"Delete account {acc_no} ({name})?\nThis cannot be undone!"):
                del self.data["accounts"][acc_no]
                save_data(self.data)
                messagebox.showinfo("Deleted", f"Account {acc_no} deleted.")
                acc_e.delete(0, "end")

        styled_btn(form, "  DELETE ACCOUNT  ", do_delete, color=DANGER, fg=TEXT).pack(fill="x")

    def _admin_summary(self):
        self._clear_content()
        c = self._content
        accs = self.data["accounts"]

        tk.Label(c, text="Bank Summary", bg=BG, fg=TEXT, font=FONT_H2).pack(anchor="w", padx=30, pady=(24,4))
        separator(tk.Frame(c, bg=BG))

        total_bal  = sum(a["balance"] for a in accs.values())
        total_accs = len(accs)
        total_txs  = sum(len(a["transactions"]) for a in accs.values())

        cards = tk.Frame(c, bg=BG)
        cards.pack(fill="x", padx=30)

        def stat_card(label, value, color):
            f = card_frame(cards, padx=24, pady=18)
            f.pack(side="left", padx=(0,16))
            tk.Label(f, text=label, bg=CARD, fg=MUTED, font=FONT_SM).pack(anchor="w")
            tk.Label(f, text=value, bg=CARD, fg=color, font=("Georgia", 22, "bold")).pack(anchor="w", pady=(4,0))

        stat_card("Total Accounts",     str(total_accs),        ACCENT2)
        stat_card("Total Balance",      f"₹{total_bal:,.2f}",   ACCENT)
        stat_card("Total Transactions", str(total_txs),          TEXT)

        if accs:
            richest = max(accs.items(), key=lambda x: x[1]["balance"])
            separator(tk.Frame(c, bg=BG))
            tk.Label(c, text="Highest Balance Account", bg=BG, fg=TEXT, font=FONT_H3).pack(anchor="w", padx=30)
            row = card_frame(c, padx=20, pady=12)
            row.pack(padx=30, anchor="w")
            tk.Label(row, text=f"{richest[0]}  —  {richest[1]['name']}  —  ₹{richest[1]['balance']:,.2f}",
                     bg=CARD, fg=ACCENT, font=FONT_B).pack()

# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
