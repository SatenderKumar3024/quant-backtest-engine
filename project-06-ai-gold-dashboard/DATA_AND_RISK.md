# Data integrity and risk rules
[Home](README.md)

## CSV format
```csv
timestamp,open,high,low,close
2024-01-02T00:15:00Z,2000,2003,1999,2002
2024-01-02T00:30:00Z,2002,2004,2000,2001
```
Fictional values. Strict unquoted UTF-8 CSV, exact header, UTC timestamps ending Z, positive finite OHLC, strictly ascending timestamps. Maximum 2 MB in UI, 10,000 bars. Caller must supply completed bars and consistent timeframe; no session/calendar inference. The last bar timestamp is NOT a current quote. Source/rights declarations remain external; only use permitted data. No external dataset is bundled.

## Freshness and evidence
The supplied audit proposes an execution reference quote within 5 seconds, analysis quote within 60 seconds, latest completed candles, official economic release timestamps, current calendar and independent broker confirmation. The prototype merely checks the age of the last CSV bar timestamp and never asserts feed entitlement or actual quote freshness. Imported data may be stale, fabricated, incomplete or restricted. Spot provider volume is not consolidated global volume; no volume/order-book claims are made.

## Hypothetical risk mathematics
- Risk budget = balance × risk percent / 100.
- Modeled adverse loss per oz = absolute entry–stop distance + modeled round-trip cost.
- Net target gain per oz = absolute target–entry distance − modeled cost.
- Quantity = floor(budget / loss per oz / size step) × size step.
- Reward/risk = net gain per oz / modeled loss per oz.
- Notional = quantity × entry. Notional can exceed balance; this is not a margin or affordability check.
Direction checks reject inverted stop and target. Slippage, gaps, liquidity, financing, broker lot conversion and leverage are not modeled unless explicitly reflected in scenario inputs. A stop is not a guaranteed maximum loss.

## Research checklist
Validate symbol/provider, source timestamp and entitlement; independently check calendar and macro drivers; review higher/lower timeframe evidence; compute explicit costs and invalidation; ask AI for contradictory evidence and no-trade cases. The manual checkboxes are attestations, not verification. Never use sample prices for real orders. AI cannot guarantee performance.
