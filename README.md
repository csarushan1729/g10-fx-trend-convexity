# What is left of trend in G10 FX

An out-of-sample test of time-series trend following in nine G10 currencies against the dollar, 1976–2026. The trend premium decayed; the convexity did not.

The full write-up is in [`thesis.pdf`](thesis.pdf) (8 pages).

## The result in short

I fixed every parameter using 1976–2012 data, wrote the spec down ([`FROZEN_SPEC.md`](FROZEN_SPEC.md)), and then ran it once on 2013–Nov 2026.

| Net of costs and a one-day execution delay | 1976–2012 | 2013–2026 |
|---|---|---|
| Sharpe ratio | 0.95 | −0.03 |
| Annual return | 10.7% | −0.3% |
| Max drawdown | −26.9% | −34.6% |
| Curvature β₂ on the dollar's quarterly move (t-stat) | 11.0 (5.7) | 10.3 (3.1) |
| Return in a flat-dollar quarter (α) | +1.1% | −1.8% |

- **The premium is gone.** The hold-out Sharpe is zero, and costs are not the reason (gross Sharpe is 0.03).
- **The shape survived.** Quarterly P&L is a parabola in the dollar's quarterly move, with almost the same curvature in both periods. The book behaves like a long straddle on the dollar. It used to pay you to hold it; since 2013 it costs about 1.8% a quarter.
- **The market changed, not the backtest.** Variance ratios of raw G10 returns at 6–12 months fell from above 1 to about 0.82 after 2013, so currencies have mildly mean-reverted at the horizons trend relies on. A deflated-Sharpe check over roughly 60 tried configurations puts the in-sample result at p ≈ 0.99, so it was not overfit.
- **Regimes:** since 2013 the only regime that paid was "volatile" (+1.5% a year); "trending" days lost money. Standing aside in choppy markets made things worse.
- **Across markets:** the same frozen rules on Brent crude show the same convex shape (t = 3.5) with a monthly correlation of 0.12 to the FX book.

![Quarterly strategy return vs. the dollar's quarterly move](fig/smile.png)

## Reproduce it

Python 3.10+.

```bash
pip install -r requirements.txt
python run_all.py              # main study, about 1 minute
python run_all.py --research   # also re-runs the in-sample exploration
```

The first run downloads four public datasets into `data/`. All series are cut at 1 December 2026, so the numbers match the paper even after the sources update. Results land in `results/` and figures in `fig/`.

## What's in here

| File | What it does |
|---|---|
| `engine.py` | Signal, sizing, execution delay, costs and performance statistics. The whole strategy lives here. |
| `load2.py`, `data.py` | Data download, caching and the USD-quote conversion. |
| `full_run.py` | In-sample and hold-out results, cost and lag robustness, the convexity regression, VIX regimes, bootstrap confidence interval, episodes. |
| `extra.py` | Variance ratios by era, deflated Sharpe ratio, behaviour in bad equity months. |
| `overlays.py` | Risk layer (trailing exit, loss halts, drawdown governor), regime attribution and filters, financing-cost sensitivity. |
| `brent_test.py` | The frozen FX rules applied unchanged to Brent. |
| `figs.py` | The three figures in the paper. |
| `research/` | The in-sample exploration done before the spec was frozen, including the ideas I rejected (short-term reversal, cross-sectional momentum, stop variants). |
| `FROZEN_SPEC.md` | The spec as written before the hold-out was run, plus a note on what was added afterwards. |
| `thesis.tex`, `thesis.pdf` | The paper. |

## How the test was run

1. **In-sample only (1976–2012):** explore ideas, reject what does not survive costs, and settle on one spec. That work is in `research/`.
2. **Freeze:** write the spec down before touching any later data.
3. **Hold-out (2013–2026):** run it once. No parameter was changed after this.
4. **Diagnose:** the regime, risk-layer and financing analyses came after the hold-out, and the paper labels them that way. The Brent test is the one clean out-of-sample check that came later, because the spec never saw commodity data.

## Strategy in one paragraph

For each currency, take the log move over 21, 63, 126 and 252 trading days, divide each by its own volatility so it reads like a t-statistic, squash it with `tanh`, and average the four. Size each currency inversely to its volatility, then scale the whole book to 10% annual volatility using a 120-day EWMA covariance matrix. Rebalance weekly. Trade one fixing after the signal, and charge 0.5–2.5 bp one-way costs depending on the currency.

## Data

| Series | Source | Used for |
|---|---|---|
| Daily FX, 9 G10 currencies vs USD | Federal Reserve H.10 noon buying rates, via FRED | Everything |
| VIX daily close | CBOE | Regime splits |
| S&P 500 monthly | Shiller dataset | Bad equity months (indicative; monthly averages) |
| Brent spot daily | US EIA | Cross-market test |

All four are fetched from the [github.com/datasets](https://github.com/datasets) mirrors.

## Known limitations

- **Spot returns only.** I had no interest-rate data, so carry is excluded. Adding forward returns is the next step.
- **H.10 rates are noon snapshots, not tradeable closes.** The one-fix execution delay is there to stay conservative.
- **Financing on a CFD account matters.** The book runs at about 2.25× gross notional. A 1% annual markup alone takes the hold-out Sharpe to −0.24.
- **Brent spot leaves out futures roll yield,** and one market is a thin cross-section.

## Author

Shreehitha. Written as a trading thesis, December 2026.
