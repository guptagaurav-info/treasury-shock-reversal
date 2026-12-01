# Do Treasury selloffs reverse? The 10-year after its biggest weekly moves, 1990–2026

When the 10-year Treasury yield jumps in a week, the reflex on many desks is that the move has gone too far and duration is now cheap. Research on time-series momentum points the other way: Moskowitz, Ooi and Pedersen (2012) found that bond-market trends tend to persist over one to twelve months. This project tests the short-horizon version on the official Treasury yield curve from January 1990 to November 2026: after the largest weekly moves in the 10-year yield, does the yield reverse over the next four weeks, and can buying duration after a selloff beat simply holding it? The design and pass marks were committed before any result (see `configs/default.yaml` and the first commit).

## Results

- **Selloffs did not reverse.** In the 61 weeks since mid-1993 when the 10-year yield rose by more than two standard deviations of its previous three years (a median of 29 bp in the week), the yield fell 3.5 bp over the next four weeks, against 0.6 bp after other weeks. The difference of 2.9 bp had a Newey-West t-statistic of −0.70, and it was not significant in either half (t = −0.24 for 1990–2007, −0.78 for 2008–2026).
- **Rallies kept going rather than reversing.** After the 35 sharpest falls in yield, the yield fell a further 10.3 bp over four weeks, against 0.5 bp otherwise (t = −1.50). Since 2008 the continuation was larger: 15.7 bp (t = −2.33, 28 weeks), the momentum pattern rather than a reversal.
- **Buying duration after selloffs did not pay.** Holding the 10-year for four weeks after each selloff week, and bills otherwise, earned a Sharpe ratio of 0.18 against 0.26 for holding the 10-year throughout. It lost to holding in 1990–2007 (0.17 vs 0.43) and beat it in 2008–2026 (0.19 vs 0.11), when holding duration itself paid little.

Pre-registered hypotheses: H1 (yield falls after selloff weeks, t < −2) rejected (t = −0.70). H2 (yield rises after rally weeks, t > 2) rejected; the sign was the opposite (t = −1.50). H3 (buying after selloffs beats holding on Sharpe in both halves) rejected. H4 (H1 holds in both halves) rejected.

![The 10-year yield around its biggest weekly moves](reports/figures/event_paths.png)

![Buying after selloffs vs holding the 10-year](reports/figures/rule_growth.png)

## The commercial case

| Element | What it is |
|---|---|
| Who pays | Rates desks, insurers and pension LDI teams, multi-asset allocators adding duration, wealth platforms commenting on "oversold" bonds |
| The problem | "Yields have overshot" is a common reason to add duration after a selloff, but the claim is rarely tested against what the curve did next |
| The product | A rates-shock monitor: each week's yield move scaled by its own recent volatility, the record of what followed similar moves, and the base rate a committee should expect |
| Proof | 36 years of the official par curve; 97 shock weeks since 1993; design fixed in advance; both halves reported |
| Build vs buy | Days on public Treasury data; most dashboards show the level and change, not the scaled shock and its history |
| Pricing logic | Illustrative: a $1bn duration-add rule that averaged in after selloffs gave up about 1.1 points a year against simply holding over 1990–2026; avoiding it is worth more than the tool. $20–40k a year per desk |
| Adoption risk | The finding is a "don't": it prevents a bad habit rather than adding a new trade |
| KPI | Duration decisions made after shock weeks, compared with the base rate |

## Method

1. Data: the US Treasury daily par yield curve from a public mirror, checksum-pinned. Weekly values are Friday closes.
2. Shock week: the weekly change in the 10-year yield divided by the standard deviation of the previous 156 weekly changes (data up to the week before). A selloff is above +2, a rally below −2.
3. Forward change: the 10-year yield four weeks later minus its level at the end of the shock week. Shock weeks are compared with all other weeks by OLS with Newey-West errors (4 lags), over the full sample and split at the end of 2007.
4. Returns: a constant-maturity 10-year par bond earns carry minus modified duration times the yield change; cash earns the 3-month bill. The rule holds the 10-year for four weeks after each selloff week (extended by new selloffs), 2 bp a switch.

```mermaid
flowchart LR
  A["US Treasury par yield curve, daily, 1990-2026 (sha256 pinned)"] --> B["Weekly 10-year yield; 10-year bond return from carry and duration; 3-month bills"]
  B --> C["Shock weeks: yield change beyond 2 sd of the previous 3 years (past only)"]
  C --> D["Next 4 weeks: yield change after selloffs and rallies vs other weeks"]
  C --> E["Rule: hold the 10-year 4 weeks after each selloff, bills otherwise"]
  D --> F["Verdict, split 1990-2007 vs 2008-2026"]
  E --> F
```

## Run it

```
pip install -r requirements.txt
make ingest   # downloads the Treasury yield file, checks sha256, writes the extract
make run      # reports/metrics.json, weekly.csv, events.csv and figures (seconds)
make test
```

## Limits

- Par yields are a fitted curve, not traded bonds; the 10-year return ignores convexity and roll-down.
- Weekly closes miss intraweek reversals.
- 61 selloffs and 35 rallies are small samples; the post-2008 rally result rests on 28 weeks.
- The sample includes a long fall in yields until 2020 and a sharp rise after, which colours any duration rule.

## Sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics*, 104(2), 228–250.
- Newey, W. K. and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55(3), 703–708.
- US Treasury daily par yield curve: [huggingface.co/datasets/defeatbeta/yahoo-finance-data](https://huggingface.co/datasets/defeatbeta/yahoo-finance-data) (ODC-BY).

## Disclosure

Independent research on public data, not investment advice. Code and text were produced with AI assistance and reviewed by the author.
