Frozen before any 2013+ data was evaluated (2026-12-08):
- Universe: AUD CAD CHF EUR GBP JPY NOK NZD SEK vs USD (FRED H.10 noon fixings); EUR from 1999.
- Signal: mean over h in {21,63,126,252} of tanh( log-return_h / (EWMA60 daily vol * sqrt(h)) )
- Sizing: signal / ann. vol per ccy; scale to 10% ex-ante vol with EWMA(120) covariance; per-ccy notional cap 140%
- Rebalance weekly (Wed fix); execute one fix later (exec_lag=2)
- Costs one-way bp: EUR/JPY .5, GBP/AUD/CAD .75, CHF 1, NZD 1.5, NOK/SEK 2.5
- Overlay: drawdown governor scale = clip(1 + DD/0.20, 0.5, 1) using prior-day DD
- Rejected in-sample: short-term XS reversal (dies at 1bp), position stop-loss (no SR gain), daily rebal (cost), monthly (stale)
- Hypotheses for OOS: H1 net SR > 0 (expect ~0.3, not 1.0); H2 positive quadratic loading on dollar-basket quarterly return; H3 ensemble >= median single horizon

Added after the hold-out was seen (reported as diagnosis, not as OOS evidence):
- overlays.py: 2-sigma trailing exit, daily-loss and drawdown halts, regime attribution (efficiency ratio / vol percentile), financing markup sensitivity
- brent_test.py: frozen FX spec applied unchanged to Brent spot (genuine cross-market test; natural gas spot dropped as untradeable proxy)
