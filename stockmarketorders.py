# This script connects to the Alpaca trading and market data APIs to place a simple
# market buy order for SPY and then retrieve basic account information such as the
# account number and available buying power. After submitting the order, it checks
# the order status and whether a SPY position exists to confirm execution.

# The program also pulls recent trade data for a stock symbol chosen by the user
# instead of using a hardcoded ticker. It analyzes the first and last trades within
# the selected time window to calculate a basic price change and percentage movement,
# then prints a sample trade for quick inspection. Overall, the code demonstrates
# how trading actions and real-time market data can be combined in a simple,
# interactive script using Alpaca’s API.


from ast import For
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce

# --- Trading client  ---
trading_client = TradingClient(
    "PK25BZMQ4DN4BDIAWGK6PG6D4D",
    "27CBeEyNC5W6RTVB4mc7zfEgCHvmM6wkLcjiT15eHiBA"
)

# --- Place a simple market buy  ---
market_order_data = MarketOrderRequest(
    symbol="SPY",
    qty=1,
    side=OrderSide.BUY,
    time_in_force=TimeInForce.DAY
)

market_order = trading_client.submit_order(market_order_data)
print(market_order)

# --- Print account basics  ---
account = trading_client.get_account()
print(account.account_number)
print(account.buying_power)

# -------------------------------
# quick order + position check (small add-on)
# -------------------------------
try:
    latest_order = trading_client.get_order_by_id(market_order.id)
    print("Latest order status:", latest_order.status)
except Exception as e:
    print("Could not fetch latest order status:", e)

try:
    spy_position = trading_client.get_open_position("SPY")
    print("SPY position qty:", spy_position.qty)
    print("SPY avg entry price:", spy_position.avg_entry_price)
except Exception:
    print("No open SPY position found (yet).")

from alpaca.data import StockHistoricalDataClient, StockTradesRequest
from datetime import datetime

# --- Data client (kept the same) ---
data_client = StockHistoricalDataClient(
    "PK25BZMQ4DN4BDIAWGK6PG6D4D",
    "27CBeEyNC5W6RTVB4mc7zfEgCHvmM6wkLcjiT15eHiBA"
)

# -------------------------------
#  let user choose the stock symbol 
# -------------------------------
user_symbol = input("Enter a stock symbol to fetch trades (example: AAPL, TSLA, MSFT): ").strip().upper()

# Fallback if user enters nothing
if not user_symbol:
    user_symbol = "AAPL"

request_params = StockTradesRequest(
    symbol_or_symbols=user_symbol,
    start=datetime(2024, 1, 30, 14, 30),
    end=datetime(2024, 1, 30, 14, 45)
)

trades = data_client.get_stock_trades(request_params)
print(trades)

# -------------------------------
#  first trade + last trade + simple price change
# -------------------------------
symbol_trades = trades.data.get(user_symbol, [])
if symbol_trades:
    first_trade = symbol_trades[0]
    last_trade = symbol_trades[-1]

    first_price = float(first_trade.price)
    last_price = float(last_trade.price)
    change = last_price - first_price
    pct_change = (change / first_price) * 100 if first_price != 0 else 0

    print(f"First {user_symbol} trade:", first_trade)
    print(f"Last {user_symbol} trade:", last_trade)
    print(f"{user_symbol} price change: {change:.4f} ({pct_change:.2f}%)")
else:
    print(f"No trades returned for {user_symbol} in that time window.")

# --- Keep your original loop (same idea, just uses the chosen symbol) ---
for trade in trades.data.get(user_symbol, []):
    print(trade)
    break
