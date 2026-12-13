# Mathematical foundation (proposed contracts)

Quantity q is signed troy ounces, mark m is USD/oz. Cash C equals initial cash minus signed trade notional and fees. Equity E = C + q*m. Buy fill = ask + adverse slippage; sell fill = bid - adverse slippage. Gross exposure = abs(q*m). Drawdown = E/peak(E)-1 if peak positive.

Example: buy 2 oz at 2,001 USD/oz with 1 USD commission from 10,000 USD cash. Remaining cash 5,997 USD; equity 9,997 USD at 2,000 USD/oz mark. Illustration only.

Spread is included in fill, never deducted twice. Short collateral policy deferred. Verify long/short adds, closes, reversals, nonfinite inputs, fees and equity reconciliation. Define return frequency and risk-free-rate assumptions before annualization.
