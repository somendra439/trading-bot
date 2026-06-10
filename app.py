#!/usr/bin/env python3
"""
Flask Web UI for Trading Bot — Binance Futures Testnet
Run: python app.py
Then open: http://localhost:5000
"""

import os
from flask import Flask, render_template_string, request, jsonify  # type: ignore[reportMissingImports]
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import place_order
from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger()
app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Futures Trading Bot</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg:        #0d0f12;
    --surface:   #13161b;
    --border:    #1f2430;
    --muted:     #3a404f;
    --text:      #d4d8e2;
    --dim:       #6b7280;
    --buy:       #00c896;
    --sell:      #f03f5f;
    --accent:    #f0b429;
    --font-mono: 'IBM Plex Mono', monospace;
    --font-sans: 'IBM Plex Sans', sans-serif;
  }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 40px 16px 80px;
  }

  header {
    width: 100%;
    max-width: 480px;
    margin-bottom: 36px;
  }

  .badge {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--accent);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 8px;
  }

  h1 {
    font-size: 26px;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: #fff;
  }

  h1 span { color: var(--accent); }

  .subtitle {
    font-size: 13px;
    color: var(--dim);
    margin-top: 4px;
  }

  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 28px;
    width: 100%;
    max-width: 480px;
  }

  /* Side toggle */
  .side-toggle {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0;
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 24px;
  }

  .side-btn {
    padding: 12px;
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.08em;
    border: none;
    cursor: pointer;
    transition: background 0.15s, color 0.15s;
    background: transparent;
    color: var(--dim);
  }

  .side-btn.buy.active  { background: var(--buy);  color: #000; }
  .side-btn.sell.active { background: var(--sell); color: #fff; }
  .side-btn:not(.active):hover { background: var(--border); color: var(--text); }

  /* Form fields */
  .field { margin-bottom: 18px; }

  label {
    display: block;
    font-size: 11px;
    font-family: var(--font-mono);
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--dim);
    margin-bottom: 7px;
  }

  input, select {
    width: 100%;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 7px;
    color: var(--text);
    font-family: var(--font-mono);
    font-size: 14px;
    padding: 11px 14px;
    outline: none;
    transition: border-color 0.15s;
    appearance: none;
  }

  input:focus, select:focus { border-color: var(--accent); }
  input.error, select.error { border-color: var(--sell); }

  .field-hint {
    font-size: 11px;
    color: var(--dim);
    margin-top: 5px;
  }

  .field-error {
    font-size: 11px;
    color: var(--sell);
    margin-top: 5px;
    display: none;
  }

  /* Order type pills */
  .type-pills {
    display: flex;
    gap: 8px;
    margin-bottom: 24px;
  }

  .type-pill {
    padding: 8px 16px;
    border-radius: 20px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--dim);
    font-family: var(--font-mono);
    font-size: 12px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .type-pill.active {
    border-color: var(--accent);
    color: var(--accent);
    background: rgba(240,180,41,0.08);
  }

  /* Submit button */
  #submitBtn {
    width: 100%;
    padding: 14px;
    border: none;
    border-radius: 8px;
    font-family: var(--font-mono);
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.06em;
    cursor: pointer;
    transition: opacity 0.15s, transform 0.1s;
    margin-top: 8px;
  }

  #submitBtn.buy  { background: var(--buy);  color: #000; }
  #submitBtn.sell { background: var(--sell); color: #fff; }
  #submitBtn:hover { opacity: 0.88; }
  #submitBtn:active { transform: scale(0.98); }
  #submitBtn:disabled { opacity: 0.4; cursor: not-allowed; }

  /* Response panel */
  #responsePanel {
    width: 100%;
    max-width: 480px;
    margin-top: 20px;
    display: none;
  }

  .response-card {
    border-radius: 10px;
    padding: 20px 24px;
    border: 1px solid;
  }

  .response-card.success { border-color: var(--buy);  background: rgba(0,200,150,0.06); }
  .response-card.failure { border-color: var(--sell); background: rgba(240,63,95,0.06); }

  .response-title {
    font-family: var(--font-mono);
    font-size: 12px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 14px;
  }

  .response-card.success .response-title { color: var(--buy); }
  .response-card.failure .response-title { color: var(--sell); }

  .response-row {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    padding: 5px 0;
    border-bottom: 1px solid var(--border);
  }

  .response-row:last-child { border-bottom: none; }
  .response-key { color: var(--dim); font-family: var(--font-mono); font-size: 12px; }
  .response-val { color: var(--text); font-family: var(--font-mono); font-size: 12px; font-weight: 600; }

  .spinner {
    display: inline-block;
    width: 14px; height: 14px;
    border: 2px solid rgba(255,255,255,0.3);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    vertical-align: middle;
    margin-right: 8px;
  }

  @keyframes spin { to { transform: rotate(360deg); } }

  .divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 20px 0;
  }
</style>
</head>
<body>

<header>
  <div class="badge">⬡ Binance Futures Testnet</div>
  <h1>Trading <span>Bot</span></h1>
  <div class="subtitle">USDT-M Perpetual Futures — Testnet only</div>
</header>

<div class="card">

  <!-- Side toggle -->
  <div class="side-toggle">
    <button class="side-btn buy active" onclick="setSide('BUY')">BUY / LONG</button>
    <button class="side-btn sell" onclick="setSide('SELL')">SELL / SHORT</button>
  </div>

  <!-- Order type -->
  <div class="field">
    <label>Order Type</label>
    <div class="type-pills">
      <button class="type-pill active" onclick="setType('MARKET')">MARKET</button>
      <button class="type-pill" onclick="setType('LIMIT')">LIMIT</button>
      <button class="type-pill" onclick="setType('STOP_MARKET')">STOP</button>
    </div>
  </div>

  <!-- Symbol -->
  <div class="field">
    <label>Symbol</label>
    <input id="symbol" type="text" placeholder="BTCUSDT" value="BTCUSDT"/>
    <div class="field-error" id="symbol-err"></div>
  </div>

  <!-- Quantity -->
  <div class="field">
    <label>Quantity</label>
    <input id="quantity" type="number" placeholder="0.001" step="0.001" min="0"/>
    <div class="field-hint">BTC quantity to trade</div>
    <div class="field-error" id="quantity-err"></div>
  </div>

  <!-- Price (LIMIT only) -->
  <div class="field" id="priceField" style="display:none">
    <label>Limit Price (USDT)</label>
    <input id="price" type="number" placeholder="95000" step="0.01" min="0"/>
    <div class="field-error" id="price-err"></div>
  </div>

  <!-- Stop Price (STOP_MARKET only) -->
  <div class="field" id="stopField" style="display:none">
    <label>Stop Price (USDT)</label>
    <input id="stopPrice" type="number" placeholder="94000" step="0.01" min="0"/>
    <div class="field-error" id="stopPrice-err"></div>
  </div>

  <hr class="divider"/>

  <button id="submitBtn" class="buy" onclick="placeOrder()">Place BUY Order</button>
</div>

<!-- Response -->
<div id="responsePanel"></div>

<script>
  let currentSide = 'BUY';
  let currentType = 'MARKET';

  function setSide(side) {
    currentSide = side;
    document.querySelectorAll('.side-btn').forEach(b => b.classList.remove('active'));
    document.querySelector(`.side-btn.${side.toLowerCase()}`).classList.add('active');
    updateButton();
  }

  function setType(type) {
    currentType = type;
    document.querySelectorAll('.type-pill').forEach(p => p.classList.remove('active'));
    event.target.classList.add('active');
    document.getElementById('priceField').style.display  = type === 'LIMIT'       ? 'block' : 'none';
    document.getElementById('stopField').style.display   = type === 'STOP_MARKET' ? 'block' : 'none';
    updateButton();
  }

  function updateButton() {
    const btn = document.getElementById('submitBtn');
    btn.className = currentSide === 'BUY' ? 'buy' : 'sell';
    btn.textContent = `Place ${currentSide} Order`;
  }

  function clearErrors() {
    document.querySelectorAll('.field-error').forEach(e => {
      e.style.display = 'none'; e.textContent = '';
    });
    document.querySelectorAll('input, select').forEach(i => i.classList.remove('error'));
  }

  function showError(fieldId, msg) {
    const err = document.getElementById(fieldId + '-err');
    const inp = document.getElementById(fieldId);
    if (err) { err.textContent = msg; err.style.display = 'block'; }
    if (inp) inp.classList.add('error');
  }

  async function placeOrder() {
    clearErrors();
    const btn = document.getElementById('submitBtn');
    const symbol   = document.getElementById('symbol').value.trim();
    const quantity = document.getElementById('quantity').value.trim();
    const price    = document.getElementById('price').value.trim();
    const stopPrice = document.getElementById('stopPrice').value.trim();

    // Client-side validation
    let valid = true;
    if (!symbol) { showError('symbol', 'Symbol is required'); valid = false; }
    if (!quantity || parseFloat(quantity) <= 0) { showError('quantity', 'Enter a valid quantity'); valid = false; }
    if (currentType === 'LIMIT' && (!price || parseFloat(price) <= 0)) {
      showError('price', 'Limit price is required'); valid = false;
    }
    if (currentType === 'STOP_MARKET' && (!stopPrice || parseFloat(stopPrice) <= 0)) {
      showError('stopPrice', 'Stop price is required'); valid = false;
    }
    if (!valid) return;

    // Loading state
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span>Placing order...';

    try {
      const res = await fetch('/api/order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          symbol, side: currentSide, order_type: currentType,
          quantity, price: price || null, stop_price: stopPrice || null
        })
      });

      const data = await res.json();
      showResponse(data);
    } catch(e) {
      showResponse({ success: false, error: 'Network error — is the server running?' });
    } finally {
      btn.disabled = false;
      updateButton();
    }
  }

  function showResponse(data) {
    const panel = document.getElementById('responsePanel');
    panel.style.display = 'block';

    if (data.success) {
      const o = data.order;
      const avg = o.avgPrice && o.avgPrice !== '0' ? o.avgPrice : 'Pending';
      panel.innerHTML = `
        <div class="response-card success">
          <div class="response-title">✓ Order Placed Successfully</div>
          <div class="response-row"><span class="response-key">Order ID</span><span class="response-val">${o.orderId}</span></div>
          <div class="response-row"><span class="response-key">Status</span><span class="response-val">${o.status}</span></div>
          <div class="response-row"><span class="response-key">Symbol</span><span class="response-val">${o.symbol}</span></div>
          <div class="response-row"><span class="response-key">Side</span><span class="response-val">${o.side}</span></div>
          <div class="response-row"><span class="response-key">Type</span><span class="response-val">${o.type}</span></div>
          <div class="response-row"><span class="response-key">Quantity</span><span class="response-val">${o.origQty}</span></div>
          <div class="response-row"><span class="response-key">Executed Qty</span><span class="response-val">${o.executedQty}</span></div>
          <div class="response-row"><span class="response-key">Avg Price</span><span class="response-val">${avg}</span></div>
        </div>`;
    } else {
      panel.innerHTML = `
        <div class="response-card failure">
          <div class="response-title">✕ Order Failed</div>
          <div class="response-row"><span class="response-key">Error</span><span class="response-val">${data.error}</span></div>
        </div>`;
    }

    panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/api/order", methods=["POST"])
def api_order():
    data = request.get_json()

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        return jsonify({"success": False, "error": "API credentials not set in .env file"}), 400

    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

    result = place_order(
        client=client,
        symbol=data.get("symbol", ""),
        side=data.get("side", ""),
        order_type=data.get("order_type", ""),
        quantity=str(data.get("quantity", "")),
        price=str(data["price"]) if data.get("price") else None,
        stop_price=str(data["stop_price"]) if data.get("stop_price") else None,
    )

    return jsonify(result)


if __name__ == "__main__":
    logger.info("Starting Trading Bot Web UI on http://localhost:5000")
    app.run(debug=True, port=5000)
