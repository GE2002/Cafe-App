# Honeymoon Cafe

## My project idea

I wanted to make it easier for someone working at Honeymoon Cafe to put together a customer’s order. The menu is on the left, and the order is on the right. That way, the person taking the order can check the sizes, quantities and total before finishing it.

## How to run the app

1. Download the project and unzip it. You’ll need Python 3.9 or newer with Tkinter.
2. Open the folder in VS Code. Keep `Cafe_App.py` and `menu.json` together.
3. Open `Cafe_App.py` and click **Run Python File**.

## How to place an order

Choose a food or drink, pick the size and enter a quantity from 1 to 99. Click **Add to Order**. If an item only comes in one size, the app shows Regular.

For example, two large lattes at $5.25 each come to $10.50. Add a blueberry muffin for $3.00 and the total should be **$13.50**. Select the muffin and click **Remove Selected**. The total should go back to $10.50.

- **Remove Selected** removes the whole row, including all the units on that row.
- **Clear Order** lets you start over if a customer changes their mind.
- **Finish Order** shows the total and asks you to confirm before starting the next order.

The prices are examples. The app adds up the items without tax. It doesn’t take payments or keep a history of completed orders.

## How to change the menu

Click **Manage Menu** and choose **+ New item**. Enter the name, category and price. Leave the large price blank if the item comes in one size. Click **Save Item**.

To change a price, select an existing item, update the price and save it. To remove something from the menu, select it and click **Delete Item**. The changes are saved in `menu.json` so they’re still there when you reopen the app.

## How the code is organized

- `MenuItem` stores the name, category and prices for one item.
- `MenuManager` loads the menu and saves changes.
- `Order` keeps track of what the customer ordered and calculates the total.
- `CafeApp` creates the windows and connects the buttons to the other classes.

## How to check the app

Try the latte and muffin order above. Enter 0 for the quantity and check that the total stays the same. Then add a new item under **Manage Menu**, close the app and reopen it to check that the item was saved.
