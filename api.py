from flask import Flask, request, jsonify
from flask_cors import CORS # <--- ADD THIS LINE
from simulator import buy_stock, sell_stock, get_user_portfolio

app = Flask(__name__)
CORS(app) # <--- AND ADD THIS LINE

@app.route('/buy', methods=['POST'])
def buy():
    data = request.get_json()
    user_id = data.get('user_id')
    ticker = data.get('ticker')
    quantity = data.get('quantity')
    if not all([user_id, ticker, quantity]):
        return jsonify({'status': 'error', 'message': 'Missing data'}), 400
    buy_stock(user_id, ticker, quantity)
    return jsonify({'status': 'success', 'message': f'Buy order for {quantity} shares of {ticker} placed.'})

@app.route('/sell', methods=['POST'])
def sell():
    data = request.get_json()
    user_id = data.get('user_id')
    ticker = data.get('ticker')
    quantity = data.get('quantity')
    if not all([user_id, ticker, quantity]):
        return jsonify({'status': 'error', 'message': 'Missing data'}), 400
    sell_stock(user_id, ticker, quantity)
    return jsonify({'status': 'success', 'message': f'Sell order for {quantity} shares of {ticker} placed.'})

@app.route('/portfolio/<int:user_id>', methods=['GET'])
def portfolio(user_id):
    portfolio_data = get_user_portfolio(user_id)
    return jsonify(portfolio_data)

if __name__ == '__main__':
    app.run(debug=True)