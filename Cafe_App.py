import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

MENU_FILE = Path(__file__).with_name("menu.json")


class MenuItem:
    def __init__(self, name, category, price, large=""):
        self.name = name.strip()
        self.category = category.strip()
        self.price = str(price).strip()
        self.large = str(large).strip()

        if not self.name or not self.category:
            raise ValueError("Enter a name and category.")

        self.validate_price(self.price)
        if self.large:
            self.validate_price(self.large)

    def validate_price(self, value):
        if not value.replace(".", "", 1).isdecimal():
            raise ValueError("Enter a price such as 4.50.")
        try:
            amount = float(value)
        except ValueError:
            raise ValueError("Use a positive price such as 4.50.")
        if amount <= 0 or amount > 99999.99:
            raise ValueError("Use a positive price such as 4.50 (up to 99999.99).")
        if "." in value and len(value.split(".")[1]) > 2:
            raise ValueError("Price can only have up to 2 decimal places.")

    def prices(self):
        if self.large:
            return {"Small": round(float(self.price), 2), "Large": round(float(self.large), 2)}
        return {"Regular": round(float(self.price), 2)}

    def to_dict(self):
        return {
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "large": self.large,
        }


class MenuManager:
    def __init__(self, path=MENU_FILE):
        self.path = Path(path)
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.items = []
        for row in data:
            self.items.append(MenuItem(row["name"], row["category"], row["price"], row.get("large", "")))

    def save(self, items):
        data = [item.to_dict() for item in items]
        self.path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        self.items = items

    def add_or_edit(self, item, index=None):
        items = self.items.copy()
        for number, other in enumerate(items):
            if number != index and other.name.lower() == item.name.lower():
                raise ValueError("That name is already on the menu.")
        if index is None:
            items.append(item)
        else:
            items[index] = item
        self.save(items)

    def delete(self, index):
        items = self.items.copy()
        items.pop(index)
        self.save(items)


class Order:
    def __init__(self):
       
        self.lines = []

    def add(self, item, size, quantity):
        if not str(quantity).isdigit() or int(quantity) < 1:
            raise ValueError("Enter a whole quantity from 1 to 99.")

        qty = int(quantity)
        unit_price = item.prices()[size]

       
        for line in self.lines:
            if line["name"] == item.name and line["size"] == size and line["price"] == unit_price:
                if line["qty"] + qty > 99:
                    raise ValueError("Each order line can contain up to 99 items.")
                line["qty"] += qty
                return

        if qty > 99:
            raise ValueError("Each order line can contain up to 99 items.")

        self.lines.append({
            "name": item.name,
            "size": size,
            "price": unit_price,
            "qty": qty
        })

    def total(self):
        total = 0.0
        for line in self.lines:
            total += line["price"] * line["qty"]
        return round(total, 2)

    def remove(self, index):
        self.lines.pop(index)

    def clear(self):
        self.lines.clear()


class CafeApp:
    def __init__(self, window, menu):
        self.window = window
        self.menu = menu
        self.order = Order()

        window.title("Honeymoon Cafe - Order Calculator")
        window.minsize(900, 545)
        window.configure(bg="#FAF5EB")
        window.protocol("WM_DELETE_WINDOW", self.close)
        self.setup_style()

        title = tk.Label(
            window,
            text="Honeymoon Cafe",
            bg="#FAF5EB",
            fg="#362219",
            font=("Georgia", 26, "bold"),
            padx=24,
            pady=16
        )
        title.pack(fill="x")

        main_frame = ttk.Frame(window, padding=(20, 0, 20, 20))
        main_frame.pack(fill="both", expand=True)

        self.create_menu_frame(main_frame)
        self.create_order_frame(main_frame)

        self.refresh_menu()
        self.refresh_order()

    def setup_style(self):
        style = ttk.Style(self.window)
        style.theme_use("clam")
        style.configure(".", background="#FAF5EB", foreground="#362219", font=("Arial", 11))
        style.configure("TButton", padding=(10, 10), background="#EBDECA")
        style.configure("Treeview", rowheight=32, fieldbackground="white", background="white")
        style.map("Treeview", background=[("selected", "#805B43")], foreground=[("selected", "white")])
        style.configure("Treeview.Heading", padding=7, background="#EBDECA")
        style.configure("TCombobox", padding=6)
        style.configure("TSpinbox", padding=6)

    def create_menu_frame(self, main_frame):
        menu_frame = ttk.Frame(main_frame, padding=(0, 0, 22, 0))
        menu_frame.pack(side="left", fill="y")

        menu_title = ttk.Label(menu_frame, text="Menu", font=("Georgia", 19, "bold"))
        menu_title.pack(anchor="w", pady=(0, 15))

        self.items_picker = ttk.Combobox(menu_frame, state="readonly", width=30)
        self.items_picker.pack(fill="x", pady=5)
        self.items_picker.bind("<<ComboboxSelected>>", self.update_sizes)

        size_label = ttk.Label(menu_frame, text="Size")
        size_label.pack(anchor="w", pady=(10, 4))

        self.size_picker = ttk.Combobox(menu_frame, state="readonly", width=16)
        self.size_picker.pack(anchor="w")

        quantity_label = ttk.Label(menu_frame, text="Quantity")
        quantity_label.pack(anchor="w", pady=(10, 4))

        self.quantity = tk.StringVar(value="1")
        quantity_picker = ttk.Spinbox(menu_frame, from_=1, to=99, textvariable=self.quantity, width=5)
        quantity_picker.pack(anchor="w")

        self.add_button = ttk.Button(menu_frame, text="Add to Order", command=self.add_to_order)
        self.add_button.pack(fill="x", pady=20)

        manage_button = ttk.Button(menu_frame, text="Manage Menu", command=self.edit_menu)
        manage_button.pack(fill="x")

    def create_order_frame(self, main_frame):
        order_frame = ttk.Frame(main_frame)
        order_frame.pack(side="right", fill="both", expand=True)

        order_title = ttk.Label(order_frame, text="Your Order", font=("Georgia", 19, "bold"))
        order_title.pack(anchor="w")

        cols = ("Item", "Size", "Qty", "Each", "Amount")
        self.order_list = ttk.Treeview(
            order_frame,
            columns=cols,
            show="headings",
            selectmode="browse",
            height=8
        )

        for col, width in zip(cols, (195, 78, 45, 92, 110)):
            self.order_list.heading(col, text=col)
            self.order_list.column(col, width=width, anchor="w" if col == "Item" else "center")

        scroll = ttk.Scrollbar(order_frame, command=self.order_list.yview)
        self.order_list.configure(yscrollcommand=scroll.set)

        footer = ttk.Frame(order_frame)
        footer.pack(side="bottom", fill="x")

        self.total_label = ttk.Label(footer, font=("Georgia", 20, "bold"))
        self.total_label.pack(anchor="e", pady=12)

        remove_button = ttk.Button(footer, text="Remove Selected", command=self.remove_item)
        remove_button.pack(side="left", expand=True, fill="x")

        clear_button = ttk.Button(footer, text="Clear Order", command=self.clear_order)
        clear_button.pack(side="left", expand=True, fill="x", padx=6)

        finish_button = ttk.Button(footer, text="Finish Order", command=self.finish_order)
        finish_button.pack(side="left", expand=True, fill="x")

        scroll.pack(side="right", fill="y")
        self.order_list.pack(fill="both", expand=True, pady=(8, 0))

    def refresh_menu(self):
        self.items_picker.set("")
        self.items_picker["values"] = [f"{i.category} - {i.name}" for i in self.menu.items]
        if self.menu.items:
            self.items_picker.current(0)
            self.add_button.configure(state="normal")
        else:
            self.items_picker.set("Use Manage Menu to add items")
            self.add_button.configure(state="disabled")
        self.update_sizes()

    def update_sizes(self, event=None):
        self.size_picker.set("")
        self.size_picker["values"] = ()
        if self.menu.items and self.items_picker.current() >= 0:
            prices = self.menu.items[self.items_picker.current()].prices()
            self.size_picker["values"] = [f"{s}   ${p:.2f}" for s, p in prices.items()]
            self.size_picker.current(0)

    def add_to_order(self):
        selected_item = self.menu.items[self.items_picker.current()]
        sizes = list(selected_item.prices())
        selected_size = sizes[self.size_picker.current()]
        selected_quantity = self.quantity.get().strip()

        try:
            self.order.add(selected_item, selected_size, selected_quantity)
        except ValueError as error:
            messagebox.showwarning("Quantity", str(error))
            return

        self.quantity.set("1")
        self.refresh_order()

    def refresh_order(self):
        for row in self.order_list.get_children():
            self.order_list.delete(row)

        for line in self.order.lines:
            line_total = line["price"] * line["qty"]
            self.order_list.insert(
                "",
                "end",
                values=(
                    line["name"],
                    line["size"],
                    line["qty"],
                    f"${line['price']:.2f}",
                    f"${line_total:.2f}"
                )
            )
        self.update_total()

    def update_total(self):
        total = self.order.total()
        self.total_label.config(text=f"Total: ${total:,.2f}")

    def remove_item(self):
        selected = self.order_list.selection()
        if not selected:
            messagebox.showinfo("Remove item", "Select an order line first.")
            return
        index = self.order_list.index(selected[0])
        self.order.remove(index)
        self.refresh_order()

    def clear_order(self):
        if self.order.lines and messagebox.askyesno("Clear order", "Discard this order?"):
            self.order.clear()
            self.quantity.set("1")
            self.refresh_order()

    def finish_order(self):
        if not self.order.lines:
            messagebox.showinfo("Empty order", "Add an item first.")
            return
        if messagebox.askyesno("Finish order", f"Total ${self.order.total():,.2f}\nFinish and start a new order?"):
            self.order.clear()
            self.quantity.set("1")
            self.refresh_order()

    def close(self):
        if not self.order.lines or messagebox.askyesno("Close cafe", "Discard the open order and exit?"):
            self.window.destroy()

    
    def edit_menu(self):
        dialog = tk.Toplevel(self.window)
        dialog.title("Manage Menu")
        dialog.transient(self.window)
        frame = ttk.Frame(dialog, padding=18)
        frame.pack(fill="both", expand=True)
        choices = ttk.Combobox(frame, state="readonly", width=34)
        choices.pack(fill="x")
        fields = []
        for label in ("Item name", "Category", "Regular or small price", "Large price (optional)"):
            ttk.Label(frame, text=label).pack(anchor="w", pady=(10, 2))
            entry = ttk.Entry(frame)
            entry.pack(fill="x")
            fields.append(entry)

        def select(event=None):
            status.configure(text="")
            for field in fields:
                field.delete(0, "end")
            if choices.current() > 0:
                item = self.menu.items[choices.current() - 1]
                for field, value in zip(fields, (item.name, item.category, item.price, item.large)):
                    field.insert(0, value)

        def reset():
            choices["values"] = ["+ New item"] + [i.name for i in self.menu.items]
            choices.current(0)
            select()
            self.refresh_menu()

        def change(delete=False):
            index = choices.current() - 1
            try:
                if delete:
                    if index < 0:
                        messagebox.showinfo("Delete", "Choose an existing item.", parent=dialog)
                        return
                    if not messagebox.askyesno("Delete", f"Delete {choices.get()}?", parent=dialog):
                        return
                    self.menu.delete(index)
                else:
                    item = MenuItem(*(field.get().strip() for field in fields))
                    self.menu.add_or_edit(item, index if index >= 0 else None)
            except (ValueError, OSError) as error:
                messagebox.showerror("Menu unchanged", str(error), parent=dialog)
                return
            reset()
            status.configure(text="Item deleted." if delete else "Item saved.")

        status = ttk.Label(frame, text="")
        status.pack(pady=4)
        choices.bind("<<ComboboxSelected>>", select)
        ttk.Button(frame, text="Save Item", command=change).pack(fill="x", pady=(16, 4))
        ttk.Button(frame, text="Delete Item", command=lambda: change(True)).pack(fill="x")
        ttk.Button(frame, text="Done", command=dialog.destroy).pack(fill="x", pady=4)
        reset()
        dialog.update_idletasks()
        dialog.grab_set()


if __name__ == "__main__":
    root = tk.Tk()
    try:
        menu = MenuManager()
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as error:
        messagebox.showerror("Cannot open menu", f"Check menu.json beside Cafe_App.py.\n{error}")
        root.destroy()
    else:
        CafeApp(root, menu)
        root.mainloop()
