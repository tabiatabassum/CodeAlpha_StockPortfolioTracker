
import csv
import os
import sys
from pathlib import Path

STOCK_PRICES = {
    "AAPL": 180,
    "TSLA": 250,
    "GOOGL": 100,
    "MSFT": 320,
    "AMZN": 150
}

WIDTH = 66

# Terminal colors
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"

USE_COLOR = sys.stdout.isatty()

if os.name == "nt" and USE_COLOR:
    os.system("")


def colored(text, color):
    return color + text + RESET if USE_COLOR else text


def money(amount):
    return f"${amount:,.2f}"


def portfolio_total(portfolio):
    return sum(STOCK_PRICES[symbol] * qty
               for symbol, qty in portfolio.items())


def show_header():
    if USE_COLOR:
        print("\033[2J\033[H", end="")

    print(colored("=" * WIDTH, CYAN))
    print(colored("STOCK PORTFOLIO TRACKER".center(WIDTH), CYAN))
    print("CodeAlpha | Python Internship".center(WIDTH))
    print(colored("=" * WIDTH, CYAN))
    print("Currency: USD | Fixed demo prices (not live market data)")


def show_stocks():
    print(colored("\nAVAILABLE STOCKS", CYAN))
    print("-" * WIDTH)
    print(f"{'Stock symbol':<20}{'Price per share':>20}")

    for symbol, price in STOCK_PRICES.items():
        print(f"{symbol:<20}{money(price):>20}")

    print("-" * WIDTH)


def show_summary(portfolio):
    total = portfolio_total(portfolio)

    print(colored("\nPORTFOLIO SUMMARY", CYAN))
    print(f"Total investment : {money(total)}")
    print(f"Total shares     : {sum(portfolio.values())}")
    print(f"Stocks held      : {len(portfolio)}")

    if not portfolio:
        print("Your portfolio is empty. Add a stock to get started.")
        return

    print("-" * WIDTH)

    print(f"{'Stock':<9}{'Price':>14}{'Shares':>9}{'Value':>16}{'Weight':>12}")

    for symbol, qty in portfolio.items():
        price = STOCK_PRICES[symbol]
        value = price * qty
        weight = value / total * 100

        print(f"{symbol:<9}{money(price):>14}{qty:>9}{money(value):>16}{weight:>11.2f}%")

    print("-" * WIDTH)
    print(colored("Total investment: " + money(total), GREEN))

    print(colored("\nPORTFOLIO ALLOCATION", CYAN))

    for symbol, qty in portfolio.items():
        weight = STOCK_PRICES[symbol] * qty / total * 100
        filled = round(weight / 5)
        bar = "#" * filled + "-" * (20 - filled)

        print(f"{symbol:<7}[{bar}] {weight:6.2f}%")


def read_quantity():
    try:
        quantity = int(input("Enter number of shares: ").strip())

        if quantity > 0:
            return quantity

    except ValueError:
        pass

    return None


def add_stock(portfolio):
    show_stocks()

    symbol = input("Enter stock symbol: ").strip().upper()

    if symbol not in STOCK_PRICES:
        return "Invalid stock symbol. No changes made.", YELLOW

    quantity = read_quantity()

    if quantity is None:
        return "Enter a positive whole number. No changes made.", YELLOW

    portfolio[symbol] = portfolio.get(symbol, 0) + quantity

    return f"Added {quantity} share(s) of {symbol} successfully.", GREEN


def remove_stock(portfolio):
    if not portfolio:
        return "Your portfolio is empty.", YELLOW

    show_summary(portfolio)

    symbol = input("Enter stock symbol to remove: ").strip().upper()

    if symbol not in portfolio:
        return "This stock is not in your portfolio.", YELLOW

    quantity = read_quantity()

    if quantity is None or quantity > portfolio[symbol]:
        return "Invalid quantity. No changes made.", YELLOW

    portfolio[symbol] -= quantity

    if portfolio[symbol] == 0:
        del portfolio[symbol]

    return f"Removed {quantity} share(s) of {symbol}.", GREEN


def export_report(portfolio):
    if not portfolio:
        return "Add stocks before exporting a report.", YELLOW

    report_path = Path(__file__).resolve().parent / "portfolio_report.csv"
    total = portfolio_total(portfolio)

    try:
        with report_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow([
                "Stock", "Price (USD)", "Quantity",
                "Value (USD)", "Allocation (%)"
            ])

            for symbol, qty in portfolio.items():
                price = STOCK_PRICES[symbol]
                value = price * qty

                writer.writerow([
                    symbol, f"{price:.2f}", qty,
                    f"{value:.2f}", f"{value / total * 100:.2f}"
                ])

            writer.writerow([
                "TOTAL", "", sum(portfolio.values()),
                f"{total:.2f}", "100.00"
            ])

    except OSError:
        return "Could not save report. Check if the file is open.", YELLOW

    return "Report saved: portfolio_report.csv", GREEN


def main():
    portfolio = {}
    message, color = "Welcome! Choose an option to begin.", CYAN

    while True:
        show_header()
        show_summary(portfolio)

        print(colored("\nMAIN MENU", CYAN))

        print("01  View available stocks")
        print("02  Add stocks to portfolio")
        print("03  View portfolio summary")
        print("04  Remove stocks")
        print("05  Export portfolio report")
        print("06  Exit application")

        print("-" * WIDTH)
        print(colored(message, color))

        choice = input("Enter your choice: ").strip().lstrip("0")

        if choice == "1":
            show_stocks()
            input("Press Enter to return to the menu...")
            message, color = "Choose an option to continue.", CYAN

        elif choice == "2":
            message, color = add_stock(portfolio)

        elif choice == "3":
            show_header()
            show_summary(portfolio)
            input("\nPress Enter to return to the menu...")
            message, color = "Choose an option to continue.", CYAN

        elif choice == "4":
            message, color = remove_stock(portfolio)

        elif choice == "5":
            message, color = export_report(portfolio)

        elif choice == "6":
            print(colored("\nThank you for using Stock Portfolio Tracker!", CYAN))
            break

        else:
            message, color = "Invalid choice. Select a number from 1 to 6.", YELLOW


if __name__ == "__main__":
    main()
