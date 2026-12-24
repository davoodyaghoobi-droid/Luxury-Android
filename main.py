# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.utils import platform

KV = r"""
#:import dp kivy.metrics.dp
from kivy.metrics import dp
ScreenManager:
    HomeScreen:
    AddProductScreen:
    ProductListScreen:

<HomeScreen>:
    name: "home"
    BoxLayout:
        orientation: "vertical"
        padding: dp(18)
        spacing: dp(14)
        canvas.before:
            Color:
                rgba: 0.95, 0.97, 0.99, 1
            Rectangle:
                pos: self.pos
                size: self.size
        Label:
            text: "Luxury"
            font_size: "34sp"
            bold: True
            color: 0.12, 0.24, 0.38, 1
            size_hint_y: None
            height: dp(90)
        Label:
            text: "نرم‌افزار آزمایشی سوپرمارکت"
            font_size: "19sp"
            color: 0.2, 0.25, 0.3, 1
        Widget:
        Button:
            text: "تعریف کالای جدید"
            font_size: "20sp"
            size_hint_y: None
            height: dp(58)
            background_normal: ""
            background_color: 0.12, 0.48, 0.78, 1
            on_release: app.root.current = "add"
        Button:
            text: "فهرست کالاها"
            font_size: "20sp"
            size_hint_y: None
            height: dp(58)
            background_normal: ""
            background_color: 0.15, 0.62, 0.48, 1
            on_release:
                app.root.get_screen("list").refresh()
                app.root.current = "list"
        Widget:
        Label:
            text: "نسخه آزمایشی ۱٫۰"
            font_size: "13sp"
            color: 0.45, 0.48, 0.52, 1
            size_hint_y: None
            height: dp(32)

<AddProductScreen>:
    name: "add"
    BoxLayout:
        orientation: "vertical"
        padding: dp(16)
        spacing: dp(10)
        Label:
            text: "تعریف کالا"
            font_size: "25sp"
            bold: True
            color: 0.12, 0.24, 0.38, 1
            size_hint_y: None
            height: dp(55)
        TextInput:
            id: product_name
            hint_text: "نام کالا"
            multiline: False
            font_size: "18sp"
            size_hint_y: None
            height: dp(54)
            halign: "right"
        TextInput:
            id: product_price
            hint_text: "قیمت (تومان)"
            multiline: False
            input_filter: "int"
            font_size: "18sp"
            size_hint_y: None
            height: dp(54)
            halign: "right"
        TextInput:
            id: product_barcode
            hint_text: "بارکد (اختیاری)"
            multiline: False
            font_size: "18sp"
            size_hint_y: None
            height: dp(54)
            halign: "right"
        Label:
            id: message
            text: ""
            color: 0.75, 0.15, 0.15, 1
            size_hint_y: None
            height: dp(34)
        Button:
            text: "ذخیره کالا"
            font_size: "19sp"
            size_hint_y: None
            height: dp(56)
            background_normal: ""
            background_color: 0.15, 0.62, 0.48, 1
            on_release: app.save_product(product_name.text, product_price.text, product_barcode.text)
        Button:
            text: "بازگشت به صفحه اصلی"
            font_size: "17sp"
            size_hint_y: None
            height: dp(50)
            on_release: app.root.current = "home"

<ProductListScreen>:
    name: "list"
    BoxLayout:
        orientation: "vertical"
        padding: dp(14)
        spacing: dp(8)
        Label:
            text: "فهرست کالاها"
            font_size: "24sp"
            bold: True
            color: 0.12, 0.24, 0.38, 1
            size_hint_y: None
            height: dp(50)
        TextInput:
            id: search
            hint_text: "جستجو بر اساس نام یا بارکد"
            multiline: False
            font_size: "17sp"
            size_hint_y: None
            height: dp(50)
            halign: "right"
            on_text: root.refresh()
        ScrollView:
            do_scroll_x: False
            GridLayout:
                id: items
                cols: 1
                spacing: dp(7)
                size_hint_y: None
                height: self.minimum_height
        Button:
            text: "بازگشت"
            size_hint_y: None
            height: dp(50)
            on_release: app.root.current = "home"
"""

class HomeScreen(Screen):
    pass

class AddProductScreen(Screen):
    pass

class ProductListScreen(Screen):
    def refresh(self):
        box = self.ids.items
        box.clear_widgets()
        term = self.ids.search.text.strip() if "search" in self.ids else ""
        rows = App.get_running_app().get_products(term)
        from kivy.uix.label import Label
        for name, price, barcode in rows:
            barcode_text = barcode if barcode else "بدون بارکد"
            item = Label(
                text=f"{name}   |   {price:,} تومان   |   {barcode_text}",
                size_hint_y=None,
                height=dp(52),
                color=(0.12, 0.16, 0.2, 1),
                font_size="15sp",
                halign="right",
                valign="middle"
            )
            item.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            box.add_widget(item)

class LuxuryApp(App):
    def build(self):
        self.title = "Luxury"
        self.db_path = Path(self.user_data_dir) / "luxury.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()
        return Builder.load_string(KV)

    def init_db(self):
        with sqlite3.connect(self.db_path) as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    barcode TEXT
                )
            """)

    def save_product(self, name, price, barcode):
        screen = self.root.get_screen("add")
        message = screen.ids.message
        name = name.strip()
        barcode = barcode.strip()
        if not name or not price.strip():
            message.text = "نام کالا و قیمت را وارد کن."
            return
        try:
            amount = int(price.strip())
            if amount < 0:
                raise ValueError()
        except ValueError:
            message.text = "قیمت باید عدد صحیح و غیرمنفی باشد."
            return
        with sqlite3.connect(self.db_path) as con:
            con.execute(
                "INSERT INTO products(name, price, barcode) VALUES (?, ?, ?)",
                (name, amount, barcode)
            )
        screen.ids.product_name.text = ""
        screen.ids.product_price.text = ""
        screen.ids.product_barcode.text = ""
        message.color = (0.08, 0.5, 0.25, 1)
        message.text = "کالا با موفقیت ذخیره شد."

    def get_products(self, term=""):
        with sqlite3.connect(self.db_path) as con:
            if term:
                pattern = f"%{term}%"
                return con.execute(
                    "SELECT name, price, barcode FROM products "
                    "WHERE name LIKE ? OR barcode LIKE ? ORDER BY id DESC",
                    (pattern, pattern)
                ).fetchall()
            return con.execute(
                "SELECT name, price, barcode FROM products ORDER BY id DESC"
            ).fetchall()

if __name__ == "__main__":
    LuxuryApp().run()
