"""Stock portfolio tracker that logs results to a CSV file."""
import csv
import math
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
TICKERS_FILE = HERE / "constituents.csv"
SUMMARY_FILE = HERE / "portfolio_summary.csv"
FIELDS = ["timestamp", "ticker", "company", "quantity", "buy_price",
          "current_price", "invested", "value", "gain_loss",
          "gain_loss_percent"]


def load_tickers(path=TICKERS_FILE):
    """Return a dictionary of ticker symbol to company name."""
    with open(path, newline="", encoding="utf-8") as file:
        return {row["Symbol"]: row["Security"]
                for row in csv.DictReader(file)}


def parse_positive(text):
    """Return text as a positive number, or None if it is not one."""
    try:
        number = float(text)
    except ValueError:
        return None
    if math.isfinite(number) and number > 0:
        return number
    return None


def add_position(portfolio, ticker, price, quantity):
    """Add shares, averaging the buy price for repeat purchases."""
    old_price, old_quantity = portfolio.get(ticker, (0, 0))
    total = old_quantity + quantity
    average = (old_price * old_quantity + price * quantity) / total
    portfolio[ticker] = (average, total)


def evaluate(buy_price, quantity, current_price):
    """Return invested, value, gain or loss, and percentage."""
    invested = buy_price * quantity
    value = current_price * quantity
    gain = value - invested
    percent = gain / invested * 100
    return invested, value, gain, percent


def fetch_live_price(ticker):
    """Return the latest price using yfinance, or None."""
    try:
        import yfinance
        symbol = ticker.replace(".", "-")
        history = yfinance.Ticker(symbol).history(period="5d")
        return parse_positive(history["Close"].dropna().iloc[-1])
    except Exception:  # missing library, no internet, or no data
        return None


def ask_positive(prompt):
    """Keep asking until the user types a positive number."""
    while True:
        number = parse_positive(input(prompt).strip())
        if number is not None:
            return number
        print("Please type a number greater than 0.")


def collect_positions(tickers):
    """Ask for holdings until the user types 'done'."""
    portfolio = {}
    while True:
        ticker = input("\nTicker (e.g. AAPL) or done: ").strip().upper()
        if ticker == "DONE":
            return portfolio
        if ticker not in tickers:
            print("Unknown ticker. Use an S&P 500 symbol.")
            continue
        print("Company:", tickers[ticker])
        price = ask_positive("Buy price per share ($): ")
        quantity = ask_positive("Number of shares: ")
        add_position(portfolio, ticker, price, quantity)


def build_rows(portfolio, prices, tickers):
    """Turn holdings and current prices into report rows."""
    stamp = datetime.now().isoformat(timespec="seconds")
    rows = []
    for ticker, (buy_price, quantity) in portfolio.items():
        invested, value, gain, percent = evaluate(
            buy_price, quantity, prices[ticker])
        numbers = [quantity, buy_price, prices[ticker],
                   invested, value, gain, percent]
        values = [stamp, ticker, tickers[ticker]]
        values += [round(n, 4) for n in numbers]
        rows.append(dict(zip(FIELDS, values)))
    return rows


def save_rows(rows, path=SUMMARY_FILE):
    """Append rows to the CSV log, writing the header once."""
    new_file = not path.exists() or path.stat().st_size == 0
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerows(rows)


def print_report(rows):
    """Print a neat table and the portfolio totals."""
    print(f"\n{'Ticker':<8}{'Invested':>12}{'Value':>12}{'Gain %':>10}")
    for row in rows:
        print(f"{row['ticker']:<8}{row['invested']:>12,.2f}"
              f"{row['value']:>12,.2f}{row['gain_loss_percent']:>9.2f}%")
    invested = sum(row["invested"] for row in rows)
    value = sum(row["value"] for row in rows)
    print(f"Total invested: ${invested:,.2f}")
    print(f"Total value:    ${value:,.2f}")
    print(f"Gain or loss:   {value - invested:+,.2f} USD")


def main():
    """Run the tracker from start to finish."""
    print("=== STOCK PORTFOLIO TRACKER ===")
    try:
        tickers = load_tickers()
        portfolio = collect_positions(tickers)
        if not portfolio:
            print("No holdings entered. Goodbye!")
            return
        prices = {}
        for ticker in portfolio:
            price = fetch_live_price(ticker)
            if price is None:
                price = ask_positive(f"Current price of {ticker} ($): ")
            prices[ticker] = price
        rows = build_rows(portfolio, prices, tickers)
        print_report(rows)
        save_rows(rows)
        print("Saved to", SUMMARY_FILE.name)
    except (OSError, KeyError) as error:
        print("File problem:", error)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")


if __name__ == "__main__":
    main()
