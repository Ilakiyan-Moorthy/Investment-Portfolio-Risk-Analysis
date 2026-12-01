# Investment Portfolio & Risk Analysis

A Python research project examining diversification, risk-adjusted performance and constrained portfolio allocation across six US-listed assets, benchmarked against SPY.

## Research question
Can a long-only maximum-Sharpe allocation estimated on historical training data outperform an equal-weight allocation on unseen observations?

## Run the project
Python 3.10+ recommended.

```bash
python -m pip install -r requirements.txt
python analysis.py
python -m unittest -v
python analysis.py --live
```

The default run uses seeded **synthetic data**, not actual stock prices. The live option requests adjusted daily closing prices from Yahoo Finance via yfinance (2020–2025 inclusive). Internet access is required. Live retrieval has not been tested in the development environment. Do not present the synthetic outputs as investment findings. Run live mode before publishing empirical conclusions.

## Methodology
- Universe: AAPL, MSFT, JPM, XOM, JNJ and GLD; SPY benchmark.
- Training: 2020–2023; holdout evaluation: 2024–2025.
- Equal weight versus maximum ex-ante Sharpe ratio, constrained to long-only weights summing to one, with a 40% cap per asset.
- Daily constant-weight rebalancing, no trading costs or taxes; USD returns, no GBP currency adjustment.
- Annualised arithmetic mean = 252 × daily mean; volatility = daily sample standard deviation × sqrt(252).
- Sharpe ratio = (annualised arithmetic mean − assumed 4% annual risk-free rate) / annualised volatility.
- CAGR = compounded wealth raised to 252 / number of observations, minus one. Drawdown = wealth / running peak − one, including initial capital.

## Demonstration results (synthetic only)
| Strategy | CAGR | Sharpe | Maximum drawdown |
|---|---:|---:|---:|
| Equal weight | -7.00% | -0.595 | -22.29% |
| Optimised | -6.32% | -0.552 | -24.45% |
| SPY proxy | 1.63% | -0.039 | -18.87% |

The simulated optimisation improves Sharpe slightly relative to equal weights but increases drawdown. Neither portfolio beats the simulated benchmark. This illustrates why in-sample optimisation does not guarantee out-of-sample success; it is not evidence about the actual securities.

![Growth chart](outputs/synthetic_demo/growth.png)
![Drawdown chart](outputs/synthetic_demo/drawdown.png)
![Correlation matrix](outputs/synthetic_demo/correlations.png)

## Limitations
The universe is hand-picked, exposing the study to selection and survivorship bias. Estimated means are noisy; the optimiser can concentrate allocations at the cap. The risk-free rate is a fixed assumption, not observed Treasury yields. Daily rebalancing ignores friction. Synthetic business-day dates include market holidays. A single holdout period is not robust evidence of persistent outperformance. No investment recommendation is made.

## Repository contents
- `analysis.py`: data acquisition, risk metrics, optimisation and charts
- `test_analysis.py`: reproducibility, drawdown and allocation tests
- `requirements.txt`: dependencies
- `outputs/`: generated charts and tables

## Next steps
Run live mode, inspect missing observations and adjusted prices, compare results with the demo, and write your own interpretation. Extend the model with monthly rebalancing, transaction costs and rolling-window validation.

## Historical Market Analysis

The analysis uses historical adjusted market prices retrieved through Yahoo Finance.

### Portfolio Performance

| Metric | Equal Weight | Optimised | SPY |
|---|---:|---:|---:|
| CAGR | 26.71% | 25.43% | 21.34% |
| Annualised Mean Return | 24.43% | 23.80% | 20.68% |
| Annualised Volatility | 12.21% | 15.12% | 16.37% |
| Sharpe Ratio | 1.6732 | 1.3093 | 1.0191 |
| Maximum Drawdown | -13.25% | -15.63% | -18.76% |

### Key Findings

- The equally weighted portfolio achieved the highest risk-adjusted return in the evaluation sample.
- Portfolio optimisation did not outperform the simpler equal-weight strategy.
- Both portfolios outperformed the SPY benchmark across the reported metrics.
- The findings illustrate the importance of diversification and estimation uncertainty in portfolio construction.

### Portfolio Growth

![Historical Portfolio Growth](outputs/historical/growth.png)

### Drawdown Analysis

![Historical Drawdown](outputs/historical/drawdown.png)

### Asset Correlations

![Historical Correlations](outputs/historical/correlations.png)

### Validation and Limitations

All three automated tests passed. Historical performance does not guarantee future returns. Results are sensitive to asset selection, evaluation periods and model assumptions.

This project is for educational and research purposes, not investment advice.
