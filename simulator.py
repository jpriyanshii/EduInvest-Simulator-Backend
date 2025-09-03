import yfinance as yf
import sqlite3
import time

def get_stock_price(ticker_symbol):
    try:
        stock = yf.Ticker(ticker_symbol)
        price = stock.fast_info.get('lastPrice')
        if price is None:
            history = stock.history(period="1d")
            if not history.empty:
                price = history['Close'].iloc[-1]
        return price
    except Exception as e:
        print(f"Error fetching price for {ticker_symbol}: {e}")
        return None

def buy_stock(user_id, ticker_symbol, quantity):
    price = get_stock_price(ticker_symbol)
    if price is None: return
    total_cost = price * quantity
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT cash_balance FROM portfolios WHERE user_id = ?", (user_id,))
    cash_balance = cursor.fetchone()[0]
    if cash_balance < total_cost:
        conn.close()
        return
    new_cash_balance = cash_balance - total_cost
    cursor.execute("UPDATE portfolios SET cash_balance = ? WHERE user_id = ?", (new_cash_balance, user_id))
    cursor.execute("INSERT INTO trades (user_id, stock_ticker, trade_type, quantity, price_per_share) VALUES (?, ?, 'BUY', ?, ?)", (user_id, ticker_symbol, quantity, price))
    conn.commit()
    conn.close()

def sell_stock(user_id, ticker_symbol, quantity_to_sell):
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(CASE WHEN trade_type = 'BUY' THEN quantity ELSE -quantity END) FROM trades WHERE user_id = ? AND stock_ticker = ?", (user_id, ticker_symbol))
    shares_owned = cursor.fetchone()[0] or 0
    if shares_owned < quantity_to_sell:
        conn.close()
        return
    price = get_stock_price(ticker_symbol)
    if price is None:
        conn.close()
        return
    total_proceeds = price * quantity_to_sell
    cursor.execute("SELECT cash_balance FROM portfolios WHERE user_id = ?", (user_id,))
    cash_balance = cursor.fetchone()[0]
    new_cash_balance = cash_balance + total_proceeds
    cursor.execute("UPDATE portfolios SET cash_balance = ? WHERE user_id = ?", (new_cash_balance, user_id))
    cursor.execute("INSERT INTO trades (user_id, stock_ticker, trade_type, quantity, price_per_share) VALUES (?, ?, 'SELL', ?, ?)", (user_id, ticker_symbol, quantity_to_sell, price))
    conn.commit()
    conn.close()

def get_user_portfolio(user_id):
    conn = sqlite3.connect('data.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT cash_balance FROM portfolios WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    
    # --- THIS IS THE CRUCIAL FIX ---
    # If no portfolio exists for this user, create a default one to prevent a crash
    if result is None:
        print(f"No portfolio found for user {user_id}. Creating a default one.")
        cursor.execute("INSERT OR IGNORE INTO portfolios (user_id, cash_balance) VALUES (?, ?)", (user_id, 100000.0))
        conn.commit()
        # Set a default cash balance to return for the first time
        cash_balance = 100000.0
    else:
        cash_balance = result['cash_balance']
        
    cursor.execute("SELECT stock_ticker, SUM(CASE WHEN trade_type = 'BUY' THEN quantity ELSE -quantity END) as total_quantity FROM trades WHERE user_id = ? GROUP BY stock_ticker HAVING total_quantity > 0", (user_id,))
    holdings = cursor.fetchall()
    
    stocks_data = []
    total_stocks_value = 0
    total_portfolio_pnl = 0

    for holding in holdings:
        ticker = holding['stock_ticker']
        quantity = holding['total_quantity']
        current_price = get_stock_price(ticker)
        market_value = current_price * quantity if current_price else 0
        cursor.execute("SELECT SUM(price_per_share * quantity) FROM trades WHERE user_id = ? AND stock_ticker = ? AND trade_type = 'BUY'", (user_id, ticker))
        money_spent = cursor.fetchone()[0] or 0
        cursor.execute("SELECT SUM(price_per_share * quantity) FROM trades WHERE user_id = ? AND stock_ticker = ? AND trade_type = 'SELL'", (user_id, ticker))
        money_gained = cursor.fetchone()[0] or 0
        cost_basis = money_spent - money_gained
        avg_price = cost_basis / quantity if quantity > 0 else 0
        pnl = market_value - cost_basis
        pnl_percent = (pnl / cost_basis) * 100 if cost_basis > 0 else 0
        total_stocks_value += market_value
        total_portfolio_pnl += pnl
        stocks_data.append({
            'ticker': ticker,
            'quantity': quantity,
            'current_price': current_price,
            'market_value': market_value,
            'avg_price': avg_price,
            'pnl': pnl,
            'pnl_percent': pnl_percent
        })

    conn.close()
    total_portfolio_value = cash_balance + total_stocks_value
    return {
        'cash_balance': cash_balance,
        'stocks': stocks_data,
        'total_stocks_value': total_stocks_value,
        'total_portfolio_value': total_portfolio_value,
        'total_portfolio_pnl': total_portfolio_pnl
    }

