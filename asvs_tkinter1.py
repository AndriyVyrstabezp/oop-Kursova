#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ASVS — GUI (Tkinter) single-file application
Variant 2: single window with page swapping (admin/user + nested pages).
Saves data to data.json and logs to reports.txt.
"""

import json
import os
import time
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# -----------------------
# File/constants
# -----------------------
DATA_FILE = "data.json"
REPORT_FILE = "reports.txt"
APP_START = datetime.now()

# -----------------------
# Default data (same as console plan)
# -----------------------
DEFAULT_DATA = {
    "employees": [],
    "products": [
        {
            "id": 1,
            "name": "Volkswagen Golf",
            "body": "хетчбек",
            "engines": ["бензин", "дизель", "PHEV"],
            "transmission": ["механіка", "DSG"],
            "colors": ["чорний", "білий", "синій"],
            "price": 24000
        },
        {
            "id": 2,
            "name": "Volkswagen Tiguan",
            "body": "SUV",
            "engines": ["TSI", "TDI"],
            "transmission": ["механіка", "DSG"],
            "colors": ["білий", "сірий", "червоний"],
            "price": 32000
        },
        {
            "id": 3,
            "name": "Volkswagen Taigo",
            "body": "купе-кросовер",
            "engines": ["1.0 TSI", "1.5 TSI"],
            "transmission": ["механіка", "DSG"],
            "colors": ["білий", "чорний", "блакитний"],
            "price": 27000
        },
        {
            "id": 4,
            "name": "Volkswagen Passat",
            "body": "універсал/седан",
            "engines": ["бензин", "дизель", "гібрид"],
            "transmission": ["DSG"],
            "colors": ["сірий", "чорний", "синій"],
            "price": 35000
        },
        {
            "id": 5,
            "name": "Volkswagen Touareg",
            "body": "SUV",
            "engines": ["V6 бензин", "V6 дизель"],
            "transmission": ["автомат"],
            "colors": ["білий", "темно-синій", "сірий"],
            "price": 60000
        }
    ],
    "orders": [],
    "order_history": [],
    "next_product_id": 6,
    "next_employee_id": 1,
    "next_order_id": 1
}

SECTORS = {
    "Розробка": [
        "Автомобільний конструктор",
        "Інженер-електронщик / схемотехнік",
        "Дизайнер інтер’єру/екстер’єру"
    ],
    "Сировинний цех": [
        "Технолог з обробки металів",
        "Оператор доменної/плавильної установки",
        "Контролер якості металу"
    ],
    "Зварювальний цех": [
        "Зварювальник MIG/MAG",
        "Оператор роботизованого зварювання",
        "Інженер-зварник"
    ],
    "Фарбувальний цех": [
        "Автомаляр",
        "Оператор фарбувальної камери",
        "Технік з підготовки поверхні"
    ],
    "Збиральна лінія": [
        "Слюсар-складальник",
        "Оператор конвеєра",
        "Монтажник електрообладнання авто"
    ],
    "Тестування": [
        "Інженер з випробувань авто",
        "Діагност систем",
        "Контролер якості продукції"
    ]
}

# -----------------------
# Data persistence
# -----------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA.copy())
        return DEFAULT_DATA.copy()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # ensure keys
        for k, v in DEFAULT_DATA.items():
            if k not in data:
                data[k] = v
        return data
    except Exception as e:
        messagebox.showerror("Error", f"Не вдалося прочитати {DATA_FILE}: {e}\nСтворюю дефолтні дані.")
        save_data(DEFAULT_DATA.copy())
        return DEFAULT_DATA.copy()

def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        messagebox.showerror("Error", f"Помилка збереження: {e}")

def append_report(line: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(REPORT_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {line}\n")
    except Exception:
        pass

# -----------------------
# Utility helpers
# -----------------------
def ask_string(prompt, title="Введіть"):
    return simpledialog.askstring(title, prompt)

def ask_int(prompt, title="Введіть", minv=None, maxv=None):
    while True:
        s = simpledialog.askstring(title, prompt)
        if s is None:
            return None
        try:
            n = int(s)
            if minv is not None and n < minv:
                messagebox.showinfo("Помилка", f"Число не менше {minv}")
                continue
            if maxv is not None and n > maxv:
                messagebox.showinfo("Помилка", f"Число не більше {maxv}")
                continue
            return n
        except:
            messagebox.showinfo("Помилка", "Введіть ціле число")

# -----------------------
# Tkinter App
# -----------------------
class ASVSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ASVS — Система управління автозаводом")
        self.geometry("1000x700")
        self.minsize(900, 600)

        # Load data
        self.data = load_data()

        # Try to load background if exists
        self.bg_image = None
        if PIL_AVAILABLE and os.path.exists("background.png"):
            try:
                img = Image.open("background.png")
                img = img.resize((1200, 800), Image.LANCZOS)
                self.bg_image = ImageTk.PhotoImage(img)
            except Exception:
                self.bg_image = None

        # -----------------------
        # Style (global blue theme #003366)
        # -----------------------
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            # fallback to default if clam not available
            pass

        BLUE = "#003366"
        BTN_ACTIVE = "#0055aa"

        # set main window background
        self.configure(bg=BLUE)

        # configure ttk styles
        style.configure("TFrame", background=BLUE)
        style.configure("TLabel", background=BLUE, foreground="white", font=("Helvetica", 11))
        style.configure("Header.TLabel", background=BLUE, foreground="white", font=("Helvetica", 16, "bold"))
        style.configure("Title.TLabel", background=BLUE, foreground="white", font=("Helvetica", 22, "bold"))
        style.configure("TButton", font=("Helvetica", 11), padding=6)
        style.map("TButton",
                  background=[("active", BTN_ACTIVE), ("!disabled", BLUE)],
                  foreground=[("active", "white"), ("!disabled", "white")])

        # Container for pages
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)

        self.pages = {}
        # include WelcomePage first so it can be shown at start
        for P in (WelcomePage, StartPage, AdminMenuPage, UserMenuPage,
                  EmployeesPage, ProductsPage, OrdersPage, ReportsPage, StopPage):
            page = P(container, self)
            self.pages[P.__name__] = page
            page.grid(row=0, column=0, sticky="nsew")

        # show welcome page first
        self.show_page("WelcomePage")

        # log start
        append_report("GUI: запуск програми")

    def show_page(self, page_name):
        page = self.pages.get(page_name)
        if not page:
            return
        page.tkraise()
        # if page has refresh method, call it
        if hasattr(page, "refresh"):
            try:
                page.refresh()
            except Exception:
                pass

    def save(self):
        save_data(self.data)

# -----------------------
# Pages
# -----------------------
class BasePage(ttk.Frame):
    def __init__(self, parent, app: ASVSApp):
        super().__init__(parent)
        self.app = app
        # set explicit background for frame in case ttk styling doesn't cover everything
        try:
            self.configure(style="TFrame")
        except Exception:
            self.configure(background="#003366")
        if self.app.bg_image:
            # put background label behind everything
            lbl = tk.Label(self, image=self.app.bg_image)
            lbl.place(relx=0, rely=0, relwidth=1, relheight=1)

class WelcomePage(BasePage):
    """
    Титульна сторінка з картинкою welcome.png (якщо є).
    Кнопка 'Почати роботу' переходить на StartPage.
    """
    def __init__(self, parent, app):
        super().__init__(parent, app)

        self.bg = None
        if PIL_AVAILABLE and os.path.exists("welcome.png"):
            try:
                img = Image.open("welcome.png")
                # resize to window approximate size; keep aspect ratio by fit
                img = img.resize((1100, 700), Image.LANCZOS)
                self.bg = ImageTk.PhotoImage(img)
            except Exception:
                self.bg = None

        if self.bg:
            lbl = tk.Label(self, image=self.bg)
            lbl.place(relx=0, rely=0, relwidth=1, relheight=1)
            # overlay a semi-transparent frame for text (tkinter doesn't support alpha easily; we just place labels)
            title = ttk.Label(self, text="СИСТЕМА УПРАВЛІННЯ АВТОЗАВОДОМ", style="Title.TLabel", anchor="center", justify="center")
            title.place(relx=0.5, rely=0.18, anchor="center")
        else:
            title = ttk.Label(self, text="СИСТЕМА УПРАВЛІННЯ АВТОЗАВОДОМ", style="Title.TLabel", anchor="center", justify="center")
            title.pack(pady=60)

        btn_start = ttk.Button(self, text="Почати роботу", command=lambda: app.show_page("StartPage"))
        btn_start.pack(pady=20, ipadx=30, ipady=10)

        hint = ttk.Label(self, text="(Якщо зображення 'welcome.png' відсутнє — показано просту титулку.)", font=("Helvetica", 9))
        hint.pack(side="bottom", pady=10)

class StartPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        # title
        title = ttk.Label(self, text="СИСТЕМА УПРАВЛІННЯ АВТОЗАВОДОМ", style="Title.TLabel")
        title.pack(pady=40)

        # Buttons
        btn_user = ttk.Button(self, text="1 — Режим користувача", command=lambda: app.show_page("UserMenuPage"))
        btn_admin = ttk.Button(self, text="2 — Режим адміністратора", command=lambda: app.show_page("AdminMenuPage"))
        btn_exit = ttk.Button(self, text="0 — Вихід", command=self.on_exit)

        btn_user.pack(pady=10, ipadx=10, ipady=6)
        btn_admin.pack(pady=10, ipadx=10, ipady=6)
        btn_exit.pack(pady=10, ipadx=10, ipady=6)

        hint = ttk.Label(self, text="Виберіть режим", font=("Helvetica", 10))
        hint.pack(side="bottom", pady=18)

    def on_exit(self):
        append_report("GUI: вихід з програми")
        self.app.save()
        self.app.destroy()

class AdminMenuPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        lbl = ttk.Label(self, text="Меню адміністратора", style="Header.TLabel")
        lbl.pack(pady=20)

        buttons = [
            ("Управління працівниками", "EmployeesPage"),
            ("Управління продукцією", "ProductsPage"),
            ("Управління замовленнями", "OrdersPage"),
            ("Звіти", "ReportsPage"),
            ("Повний стоп", "StopPage"),
            ("Назад", "StartPage")
        ]
        for text, page in buttons:
            ttk.Button(self, text=text, command=lambda p=page: app.show_page(p)).pack(pady=8, ipadx=8, ipady=6)

class UserMenuPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        lbl = ttk.Label(self, text="Меню користувача", style="Header.TLabel")
        lbl.pack(pady=20)

        ttk.Button(self, text="Перегляд продукції", command=self.view_products).pack(pady=8, ipadx=8, ipady=6)
        ttk.Button(self, text="Зробити замовлення", command=self.make_order).pack(pady=8, ipadx=8, ipady=6)
        ttk.Button(self, text="Стан мого замовлення", command=self.check_my_order).pack(pady=8, ipadx=8, ipady=6)
        ttk.Button(self, text="Назад", command=lambda: app.show_page("StartPage")).pack(pady=8, ipadx=8, ipady=6)

    def view_products(self):
        self.app.show_page("ProductsPage")

    def make_order(self):
        # call create order dialog
        CreateOrderDialog(self.app, self.app.data, admin=False)
        self.app.save()

    def check_my_order(self):
        name = ask_string("Введіть своє ім'я (для пошуку замовлень):", "Перевірити замовлення")
        if not name:
            return
        orders = [o for o in self.app.data.get("orders", []) if o.get("client_name", "").lower() == name.lower()]
        if not orders:
            messagebox.showinfo("Результат", "Замовлень не знайдено.")
            return
        # show orders in a simple window
        ListOrdersWindow(self.app, orders)

class EmployeesPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        header = ttk.Label(self, text="Управління працівниками", style="Header.TLabel")
        header.pack(pady=10)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=12, pady=6)

        # Treeview listing employees
        cols = ("ID","Ім'я","Прізвище","Вік","Сфера","Посада","Рівень","Зарплата")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=100, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=8)
        ttk.Button(btn_frame, text="Додати працівника", command=self.add_employee).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Звільнити працівника", command=self.remove_employee).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Оновити", command=self.refresh).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Назад", command=lambda: app.show_page("AdminMenuPage")).pack(side="right", padx=6)

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for e in self.app.data.get("employees", []):
            vals = (e["id"], e["name"], e["surname"], e["age"], e["sector"], e["position"], e["level"], e["salary"])
            self.tree.insert("", "end", values=vals)

    def add_employee(self):
        dlg = AddEmployeeDialog(self.app)
        if dlg.result:
            emp = dlg.result
            emp_id = self.app.data.get("next_employee_id", 1)
            emp["id"] = emp_id
            emp["hired_at"] = datetime.now().isoformat()
            self.app.data.setdefault("employees", []).append(emp)
            self.app.data["next_employee_id"] = emp_id + 1
            append_report(f"GUI: Додано працівника {emp['name']} {emp['surname']} (ID {emp_id})")
            self.app.save()
            self.refresh()

    def remove_employee(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Оберіть працівника для звільнення.")
            return
        vals = self.tree.item(sel[0], "values")
        eid = int(vals[0])
        confirm = messagebox.askyesno("Підтвердження", f"Підвердити звільнення ID {eid}?")
        if confirm:
            self.app.data["employees"] = [e for e in self.app.data.get("employees", []) if e["id"] != eid]
            append_report(f"GUI: Звільнено працівника ID {eid}")
            self.app.save()
            self.refresh()

class ProductsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        header = ttk.Label(self, text="Управління продукцією", style="Header.TLabel")
        header.pack(pady=10)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=12, pady=6)

        cols = ("ID","Назва","Кузов","Двигуни","КПП","Кольори","Ціна")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=130, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=8)
        ttk.Button(btn_frame, text="Додати модель", command=self.add_product).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Видалити модель", command=self.remove_product).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Оновити", command=self.refresh).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Назад", command=lambda: app.show_page("AdminMenuPage")).pack(side="right", padx=6)

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for p in self.app.data.get("products", []):
            engines = ", ".join(p["engines"])
            trans = ", ".join(p["transmission"])
            colors = ", ".join(p["colors"])
            vals = (p["id"], p["name"], p["body"], engines, trans, colors, p["price"])
            self.tree.insert("", "end", values=vals)

    def add_product(self):
        dlg = AddProductDialog(self.app)
        if dlg.result:
            prod = dlg.result
            pid = self.app.data.get("next_product_id", 1)
            prod["id"] = pid
            self.app.data.setdefault("products", []).append(prod)
            self.app.data["next_product_id"] = pid + 1
            append_report(f"GUI: Додано продукт {prod['name']} (ID {pid})")
            self.app.save()
            self.refresh()

    def remove_product(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Оберіть модель для видалення.")
            return
        vals = self.tree.item(sel[0], "values")
        pid = int(vals[0])
        confirm = messagebox.askyesno("Підтвердення", f"Підтвердити видалення моделі ID {pid}?")
        if confirm:
            self.app.data["products"] = [p for p in self.app.data.get("products", []) if p["id"] != pid]
            append_report(f"GUI: Видалено продукт ID {pid}")
            self.app.save()
            self.refresh()

class OrdersPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        header = ttk.Label(self, text="Управління замовленнями", style="Header.TLabel")
        header.pack(pady=10)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=12, pady=6)

        cols = ("OrderID","Клієнт","К-ть авто","Статус","Загальна ціна","Створено")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=8)
        ttk.Button(btn_frame, text="Створити замовлення (адмін)", command=lambda: self.create_order(admin=True)).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Скасувати замовлення", command=self.cancel_order).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Редагувати ціну (якщо >5 авто)", command=self.edit_price).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Подивитись деталі", command=self.view_details).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Оновити", command=self.refresh).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Назад", command=lambda: app.show_page("AdminMenuPage")).pack(side="right", padx=6)

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for o in self.app.data.get("orders", []):
            vals = (o["id"], o.get("client_name",""), len(o["items"]), o["status"], o["total_price"], o.get("created_at",""))
            self.tree.insert("", "end", values=vals)

    def create_order(self, admin=False):
        CreateOrderDialog(self.app, self.app.data, admin=admin)
        self.app.save()
        self.refresh()

    def cancel_order(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Оберіть замовлення для скасування.")
            return
        vals = self.tree.item(sel[0], "values")
        oid = int(vals[0])
        order = next((o for o in self.app.data.get("orders", []) if o["id"] == oid), None)
        if not order:
            messagebox.showinfo("Info", "Замовлення не знайдено.")
            return
        confirm = messagebox.askyesno("Підтвердження", f"Скасувати замовлення {oid}?")
        if confirm:
            order["status"] = "canceled"
            order["canceled_at"] = datetime.now().isoformat()
            append_report(f"GUI: Скасовано замовлення {oid}")
            self.app.save()
            self.refresh()

    def edit_price(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Оберіть замовлення.")
            return
        vals = self.tree.item(sel[0], "values")
        oid = int(vals[0])
        order = next((o for o in self.app.data.get("orders", []) if o["id"] == oid), None)
        if not order:
            return
        if len(order["items"]) <= 5:
            messagebox.showinfo("Info", "Редагування ціни доступне лише якщо >5 авто.")
            return
        new_total = ask_int("Введіть нову загальну ціну (USD):", "Редагування ціни", minv=0)
        if new_total is None:
            return
        old = order["total_price"]
        order["total_price"] = new_total
        order.setdefault("edits", []).append({"edited_at": datetime.now().isoformat(), "old_total": old, "new_total": new_total})
        append_report(f"GUI: Редагування ціни замовлення {oid}: {old} -> {new_total}")
        self.app.save()
        self.refresh()

    def view_details(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Оберіть замовлення.")
            return
        vals = self.tree.item(sel[0], "values")
        oid = int(vals[0])
        order = next((o for o in self.app.data.get("orders", []) if o["id"] == oid), None)
        if order:
            ListOrdersWindow(self.app, [order])

class ReportsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        header = ttk.Label(self, text="Звіти", style="Header.TLabel")
        header.pack(pady=10)

        ttk.Button(self, text="Історія замовлень", command=self.show_history).pack(pady=6)
        ttk.Button(self, text="Виконані / невиконані", command=self.show_done).pack(pady=6)
        ttk.Button(self, text="Лог змін цін", command=self.show_price_changes).pack(pady=6)
        ttk.Button(self, text="Час запуску", command=self.show_start_time).pack(pady=6)
        ttk.Button(self, text="Загальний час роботи", command=self.show_runtime).pack(pady=6)
        ttk.Button(self, text="Експортувати звіт у .txt", command=self.export_reports).pack(pady=6)
        ttk.Button(self, text="Назад", command=lambda: app.show_page("AdminMenuPage")).pack(pady=6)

    def show_history(self):
        orders = self.app.data.get("orders", [])
        if not orders:
            messagebox.showinfo("Історія", "Замовлень немає.")
            return
        ListOrdersWindow(self.app, orders)
        append_report("GUI: Перегляд історії замовлень")

    def show_done(self):
        orders = self.app.data.get("orders", [])
        done = [o for o in orders if o.get("status") == "completed"]
        not_done = [o for o in orders if o.get("status") != "completed"]
        messagebox.showinfo("Виконані/невиконані", f"Виконані: {len(done)}\nНевиконані: {len(not_done)}")
        append_report("GUI: Перегляд виконаних/невиканих")

    def show_price_changes(self):
        lines = []
        for o in self.app.data.get("orders", []):
            for e in o.get("edits", []):
                lines.append(f"OrderID {o['id']} | {e['edited_at']} | {e['old_total']} -> {e['new_total']}")
        if not lines:
            messagebox.showinfo("Лог змін цін", "Змін цін не зафіксовано.")
        else:
            TextDisplayWindow(self.app, "Лог змін цін", "\n".join(lines))
        append_report("GUI: Перегляд логу змін цін")

    def show_start_time(self):
        messagebox.showinfo("Час запуску", f"Час запуску програми: {APP_START.isoformat(sep=' ', timespec='seconds')}")
    def show_runtime(self):
        now = datetime.now()
        runtime = now - APP_START
        messagebox.showinfo("Час роботи", f"Загальний час роботи: {str(runtime).split('.')[0]}")

    def export_reports(self):
        try:
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception:
            content = "No reports yet."
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files","*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("Експорт", f"Звіт збережено в {path}")

class StopPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        header = ttk.Label(self, text="Повний стоп", style="Header.TLabel")
        header.pack(pady=10)
        ttk.Button(self, text="Все з початку (очистити дані)", command=self.reset_all).pack(pady=6)
        ttk.Button(self, text="Стоп (вихід)", command=self.stop_app).pack(pady=6)
        ttk.Button(self, text="Продовжити", command=lambda: app.show_page("AdminMenuPage")).pack(pady=6)
        ttk.Button(self, text="Назад", command=lambda: app.show_page("AdminMenuPage")).pack(pady=6)

    def reset_all(self):
        confirm = messagebox.askyesno("Підтвердження", "Підтвердити очищення всіх даних? Ця дія незворотна.")
        if not confirm:
            return
        try:
            if os.path.exists(DATA_FILE):
                os.remove(DATA_FILE)
            if os.path.exists(REPORT_FILE):
                os.remove(REPORT_FILE)
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося очистити файли: {e}")
            return
        self.app.data = DEFAULT_DATA.copy()
        save_data(self.app.data)
        append_report("GUI: Очищено всі дані (Все з початку)")
        messagebox.showinfo("Очищено", "Дані очищено. Програма перезапущена (ви повернетесь на старт).")
        self.app.show_page("StartPage")

    def stop_app(self):
        append_report("GUI: Стоп (вихід)")
        self.app.save()
        self.app.destroy()

# -----------------------
# Dialogs and helper windows
# -----------------------
class AddEmployeeDialog(simpledialog.Dialog):
    def __init__(self, app):
        self.app = app
        self.result = None
        super().__init__(app, title="Додати працівника")

    def body(self, master):
        ttk.Label(master, text="Ім'я:").grid(row=0, column=0, sticky="e")
        self.e_name = ttk.Entry(master); self.e_name.grid(row=0, column=1)
        ttk.Label(master, text="Прізвище:").grid(row=1, column=0, sticky="e")
        self.e_surname = ttk.Entry(master); self.e_surname.grid(row=1, column=1)
        ttk.Label(master, text="Вік:").grid(row=2, column=0, sticky="e")
        self.e_age = ttk.Entry(master); self.e_age.grid(row=2, column=1)
        ttk.Label(master, text="Сфера:").grid(row=3, column=0, sticky="e")
        self.sector_var = tk.StringVar()
        sectors = list(SECTORS.keys())
        self.sector_cb = ttk.Combobox(master, textvariable=self.sector_var, values=sectors, state="readonly")
        self.sector_cb.grid(row=3, column=1)
        self.sector_cb.bind("<<ComboboxSelected>>", self.on_sector)
        ttk.Label(master, text="Посада:").grid(row=4, column=0, sticky="e")
        self.pos_var = tk.StringVar()
        self.pos_cb = ttk.Combobox(master, textvariable=self.pos_var, values=[], state="readonly")
        self.pos_cb.grid(row=4, column=1)
        ttk.Label(master, text="Рівень:").grid(row=5, column=0, sticky="e")
        self.e_level = ttk.Entry(master); self.e_level.grid(row=5, column=1)
        ttk.Label(master, text="Зарплата (USD):").grid(row=6, column=0, sticky="e")
        self.e_sal = ttk.Entry(master); self.e_sal.grid(row=6, column=1)
        return self.e_name

    def on_sector(self, _e=None):
        sec = self.sector_var.get()
        pos = SECTORS.get(sec, [])
        self.pos_cb["values"] = pos

    def validate(self):
        try:
            age = int(self.e_age.get())
            sal = int(self.e_sal.get())
        except:
            messagebox.showinfo("Помилка", "Вік та зарплата повинні бути числами.")
            return False
        if not all([self.e_name.get().strip(), self.e_surname.get().strip(), self.sector_var.get(), self.pos_var.get()]):
            messagebox.showinfo("Помилка", "Заповніть усі поля.")
            return False
        return True

    def apply(self):
        self.result = {
            "name": self.e_name.get().strip(),
            "surname": self.e_surname.get().strip(),
            "age": int(self.e_age.get()),
            "sector": self.sector_var.get(),
            "position": self.pos_var.get(),
            "level": self.e_level.get().strip(),
            "salary": int(self.e_sal.get())
        }

class AddProductDialog(simpledialog.Dialog):
    def __init__(self, app):
        self.app = app
        self.result = None
        super().__init__(app, title="Додати модель")

    def body(self, master):
        ttk.Label(master, text="Назва:").grid(row=0, column=0, sticky="e")
        self.e_name = ttk.Entry(master); self.e_name.grid(row=0, column=1)
        ttk.Label(master, text="Кузов:").grid(row=1, column=0, sticky="e")
        self.e_body = ttk.Entry(master); self.e_body.grid(row=1, column=1)
        ttk.Label(master, text="Двигуни (через кому):").grid(row=2, column=0, sticky="e")
        self.e_eng = ttk.Entry(master); self.e_eng.grid(row=2, column=1)
        ttk.Label(master, text="КПП (через кому):").grid(row=3, column=0, sticky="e")
        self.e_trans = ttk.Entry(master); self.e_trans.grid(row=3, column=1)
        ttk.Label(master, text="Кольори (через кому):").grid(row=4, column=0, sticky="e")
        self.e_col = ttk.Entry(master); self.e_col.grid(row=4, column=1)
        ttk.Label(master, text="Ціна (USD):").grid(row=5, column=0, sticky="e")
        self.e_price = ttk.Entry(master); self.e_price.grid(row=5, column=1)
        return self.e_name

    def validate(self):
        try:
            price = int(self.e_price.get())
        except:
            messagebox.showinfo("Помилка", "Ціна повинна бути числом.")
            return False
        if not self.e_name.get().strip():
            messagebox.showinfo("Помилка", "Введіть назву.")
            return False
        return True

    def apply(self):
        engines = [e.strip() for e in self.e_eng.get().split(",") if e.strip()]
        trans = [t.strip() for t in self.e_trans.get().split(",") if t.strip()]
        colors = [c.strip() for c in self.e_col.get().split(",") if c.strip()]
        self.result = {
            "name": self.e_name.get().strip(),
            "body": self.e_body.get().strip(),
            "engines": engines,
            "transmission": trans,
            "colors": colors,
            "price": int(self.e_price.get())
        }

class CreateOrderDialog(simpledialog.Dialog):
    def __init__(self, app, data=None, admin=False):
        self.app = app
        self.data = data if data is not None else app.data
        self.admin = admin
        self.result = None
        super().__init__(app, title="Створити замовлення")

    def body(self, master):
        ttk.Label(master, text="Ім'я клієнта:").grid(row=0, column=0, sticky="e")
        self.e_name = ttk.Entry(master); self.e_name.grid(row=0, column=1)
        ttk.Label(master, text="Кількість авто:").grid(row=1, column=0, sticky="e")
        self.e_qty = ttk.Entry(master); self.e_qty.insert(0, "1"); self.e_qty.grid(row=1, column=1)
        ttk.Button(master, text="Далі →", command=self.build_items).grid(row=2, column=1, sticky="e")
        self.items_frame = ttk.Frame(master)
        self.items_frame.grid(row=3, column=0, columnspan=2, pady=6)
        self.items = []
        return self.e_name

    def build_items(self):
        # clear previous
        for w in self.items_frame.winfo_children():
            w.destroy()
        try:
            qty = int(self.e_qty.get())
            if qty <= 0:
                raise ValueError
        except:
            messagebox.showinfo("Помилка", "Кількість має бути додатнім числом")
            return
        prods = self.data.get("products", [])
        if not prods:
            messagebox.showinfo("Помилка", "Нема продукції")
            return
        self.items = []
        for i in range(qty):
            row = ttk.Frame(self.items_frame)
            row.pack(fill="x", pady=4)
            ttk.Label(row, text=f"Авто №{i+1}").pack(side="left", padx=4)
            prod_var = tk.StringVar()
            prod_cb = ttk.Combobox(row, textvariable=prod_var, values=[f"{p['id']}: {p['name']}" for p in prods], state="readonly", width=40)
            prod_cb.pack(side="left", padx=4)
            # placeholders for choices
            engine_var = tk.StringVar()
            trans_var = tk.StringVar()
            color_var = tk.StringVar()
            engine_cb = ttk.Combobox(row, textvariable=engine_var, values=[], state="readonly", width=14)
            trans_cb = ttk.Combobox(row, textvariable=trans_var, values=[], state="readonly", width=14)
            color_cb = ttk.Combobox(row, textvariable=color_var, values=[], state="readonly", width=14)
            engine_cb.pack(side="left", padx=4)
            trans_cb.pack(side="left", padx=4)
            color_cb.pack(side="left", padx=4)

            def on_prod_select(event, engine_cb=engine_cb, trans_cb=trans_cb, color_cb=color_cb, prod_cb=prod_cb):
                val = prod_cb.get()
                if not val: return
                pid = int(val.split(":")[0])
                p = next((x for x in prods if x["id"] == pid), None)
                if p:
                    engine_cb["values"] = p["engines"]
                    trans_cb["values"] = p["transmission"]
                    color_cb["values"] = p["colors"]

            prod_cb.bind("<<ComboboxSelected>>", on_prod_select)
            self.items.append((prod_cb, engine_cb, trans_cb, color_cb))
        # add submit button
        ttk.Button(self.items_frame, text="Підтвердити замовлення", command=self.ok).pack(pady=6)

    def validate(self):
        name = self.e_name.get().strip()
        if not name:
            messagebox.showinfo("Помилка", "Введіть ім'я клієнта.")
            return False
        if not self.items:
            messagebox.showinfo("Помилка", "Побудуйте елементи замовлення (натисніть 'Далі').")
            return False
        prods = self.data.get("products", [])
        for prod_cb, eng_cb, trans_cb, color_cb in self.items:
            if not prod_cb.get() or not eng_cb.get() or not trans_cb.get() or not color_cb.get():
                messagebox.showinfo("Помилка", "Заповніть всі поля для кожного авто.")
                return False
        return True

    def apply(self):
        client_name = self.e_name.get().strip()
        items = []
        total = 0
        prods = self.data.get("products", [])
        for prod_cb, eng_cb, trans_cb, color_cb in self.items:
            pid = int(prod_cb.get().split(":")[0])
            p = next((x for x in prods if x["id"] == pid), None)
            price = p["price"]
            items.append({
                "product_id": pid,
                "product_name": p["name"],
                "engine": eng_cb.get(),
                "transmission": trans_cb.get(),
                "color": color_cb.get(),
                "price": price
            })
            total += price
        oid = self.data.get("next_order_id", 1)
        order = {
            "id": oid,
            "client_name": client_name,
            "items": items,
            "total_price": total,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        self.data.setdefault("orders", []).append(order)
        self.data["next_order_id"] = oid + 1
        append_report(f"GUI: Створено замовлення {oid} клієнт {client_name} | {len(items)} авто | ${total}")
        self.app.save()
        messagebox.showinfo("Готово", f"Замовлення створено. OrderID: {oid}")

class ListOrdersWindow(tk.Toplevel):
    def __init__(self, app, orders):
        super().__init__(app)
        self.title("Деталі замовлень")
        self.geometry("800x500")
        text = tk.Text(self, wrap="word")
        text.pack(fill="both", expand=True)
        for o in orders:
            text.insert("end", f"OrderID: {o['id']} | Клієнт: {o.get('client_name','')} | Статус: {o['status']} | К-ть авто: {len(o['items'])} | Загальна ціна: ${o['total_price']}\n")
            for i, it in enumerate(o["items"],1):
                text.insert("end", f"  {i}) {it['product_name']} | Двигун: {it['engine']} | КПП: {it['transmission']} | Колір: {it['color']} | Ціна: ${it['price']}\n")
            if o.get("edits"):
                text.insert("end", "  Редагування:\n")
                for ed in o["edits"]:
                    text.insert("end", f"    {ed['edited_at']}: {ed['old_total']} -> {ed['new_total']}\n")
            text.insert("end", "-"*60 + "\n")
        text.config(state="disabled")

class TextDisplayWindow(tk.Toplevel):
    def __init__(self, app, title, textdata):
        super().__init__(app)
        self.title(title)
        self.geometry("700x500")
        t = tk.Text(self, wrap="word")
        t.insert("end", textdata)
        t.pack(fill="both", expand=True)
        t.config(state="disabled")

# -----------------------
# Run
# -----------------------
def main():
    # Ensure reports.txt exists
    if not os.path.exists(REPORT_FILE):
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Створено файл звітів\n")
    app = ASVSApp()
    app.mainloop()
    # on close
    append_report("GUI: Завершення програми")
    now = datetime.now()
    append_report(f"Загальний час роботи: {str(now - APP_START).split('.')[0]}")

if __name__ == "__main__":
    main()
