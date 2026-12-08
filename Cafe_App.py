import tkinter as tk
from tkinter import ttk
from decimal import Decimal

window = tk.Tk()
window.title("Honeymoon Cafe - Order Calculator")
window.geometry("820x430")

menu_items = ["drip coffee - $3.00|$3.50", 
              "americano - $3.75|$4.50", 
              "cold brew - $4.25|$4.75", 
              "cortado - $4.25", 
              "cappuccino - $4.75|$5.25", 
              "latte - $4.75|$5.25", 
              "mocha - $5.00|$5.50", 
              "caramel macchiato - $5.50|$6.00"]
items_picker = ttk.Combobox(window, values=menu_items, state="readonly")
items_picker.pack()
items_picker.current(0)

size_label = ttk.Label(window, text="Size")
size_label.pack(pady=(10, 4))

size_picker = ttk.Combobox(window, state="readonly", width=12)
size_picker.pack()

def update_sizes(event=None):
    selected_item = items_picker.get()
    _, price_text = selected_item.split(" - ", 1)
    prices = price_text.split("|")

    if len(prices) == 2:
        size_picker["values"] = ("Small", "Large")
    else:
        size_picker["values"] = ("Regular",)
    size_picker.current(0)

items_picker.bind("<<ComboboxSelected>>", update_sizes)
update_sizes()

quantity_label = ttk.Label(window, text="Quantity")
quantity_label.pack(pady=(10, 4))

quantity = tk.StringVar(value="1")
quantity_picker = ttk.Spinbox(window, from_=1, to=99, textvariable=quantity, width=5)
quantity_picker.pack()

def add_to_order():
    selected_item = items_picker.get()
    item_name, price_text = selected_item.split(" - ", 1)
    prices = price_text.split("|")
    selected_price = prices[size_picker.current()]
    unit_price = Decimal(selected_price.removeprefix("$"))

    try:
        selected_quantity = int(quantity.get())
    except ValueError:
        print("Enter a whole number quantity.")
        return

    if not 1 <= selected_quantity <= 99:
        print("Quantity must be between 1 and 99.")
        return

    line_amount = unit_price * selected_quantity
    print(f"Added to order: {selected_quantity} x {item_name} = ${line_amount:.2f}")


add_button = ttk.Button(window, text="Add to Order", command=add_to_order)
add_button.pack(pady=(12))

window.mainloop()


#/Users/ginnaestrada/.local/bin/python3.14 Cafe_App.py