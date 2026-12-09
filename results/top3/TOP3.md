# Top 3 per study: equity curves and R stats

Ranking = best mean R per trade over all years among variants with enough trades. That is **hindsight**: picking the best of many variants after the fact inflates it. The pre-registered verdict on each card is what counts. R = (P&L - costs) / initial risk.

## EMA futures study: 12 daily EMA strategies, 13 futures, 2000-2026 (public repo)
Pre-registered verdict: **1 of 12 passed narrowly (S06 Triple EMA); R per trade at 0.5% risk; split = 2021 test**. Top 3 of 11 variants (>= 100 trades).

![ema](ema.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | S04 EMA pullback | 2562 | 98 | 19% | +0.163 | +418.7 | 160.7 | 1.20 | 0.033 | +0.078 | +0.455 |
| 2 | S06 Triple EMA | 2143 | 82 | 32% | +0.084 | +179.9 | 45.4 | 1.19 | 0.010 | +0.068 | +0.139 |
| 3 | S05 EMA12/50 cross | 2065 | 79 | 27% | +0.077 | +159.4 | 53.9 | 1.16 | 0.033 | +0.057 | +0.147 |

## Phase 1: 5 breakout families x 6 markets x 3 sessions (288 cells)
Pre-registered verdict: **0 of 288 pass**. Top 3 of 288 variants (>= 100 trades).

![phase1](phase1.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ NY B1 k3.0 trendTrue | 884 | 127 | 37% | +0.161 | +141.9 | 27.0 | 1.25 | 0.002 | +0.087 | +0.217 |
| 2 | BTC LDN B4 k3.0 a0.5 | 191 | 28 | 45% | +0.141 | +27.0 | 10.2 | 1.30 | 0.072 | +0.229 | +0.047 |
| 3 | NQ NY B1 k3.0 trendFalse | 1723 | 247 | 35% | +0.120 | +206.4 | 36.0 | 1.19 | 0.001 | +0.078 | +0.156 |

## Phase 2: every London breakout on NQ/ES/GC/SI (3,320 cells)
Pre-registered verdict: **0 of 3,320 pass**. Top 3 of 3319 variants (>= 100 trades).

![phase2](phase2.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ FADE_ASIA st keod strong | 413 | 59 | 17% | +0.330 | +136.4 | 37.0 | 1.38 | 0.060 | +0.166 | +0.444 |
| 2 | NQ FADE_PRE60 st keod trend | 527 | 76 | 14% | +0.228 | +120.1 | 50.5 | 1.25 | 0.111 | +0.328 | +0.153 |
| 3 | NQ FADE_PRE60 st keod | 991 | 142 | 14% | +0.223 | +221.1 | 106.5 | 1.24 | 0.085 | +0.186 | +0.251 |

## NY box rule (box 09:00-09:30 NY, 5m close break, 15m trend, flat 16:00)
Pre-registered verdict: **NQ 3R trend-filtered SHOWN (+0.161R, P 0.002); ES/GC/SI not**. Top 3 of 11 variants (>= 100 trades).

![ny_box_reel](ny_box_reel.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ 4.0R trend | 884 | 127 | 35% | +0.195 | +172.6 | 22.1 | 1.30 | 0.001 | +0.125 | +0.249 |
| 2 | NQ 3.5R trend | 884 | 127 | 35% | +0.174 | +153.8 | 23.8 | 1.27 | 0.001 | +0.100 | +0.231 |
| 3 | NQ 3.0R trend | 884 | 127 | 37% | +0.161 | +141.9 | 27.0 | 1.25 | 0.002 | +0.087 | +0.217 |

## NY box optimiser (5,184 configs on NQ)
Pre-registered verdict: **no config beat the baseline on TEST**. Top 3 of 4156 variants (>= 120 trades).

![ny_box_opt](ny_box_opt.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0900-0930 1m 1000 mid inf False sma15m narrow | 413 | 60 | 22% | +0.605 | +249.9 | 24.4 | 1.74 | 0.001 | +0.569 | +0.634 |
| 2 | 0900-0930 5m 1030 mid inf False sma15m narrow | 432 | 63 | 29% | +0.573 | +247.6 | 15.9 | 1.78 | 0.000 | +0.565 | +0.580 |
| 3 | 0900-0930 5m 1000 mid inf False sma15m narrow | 430 | 62 | 29% | +0.561 | +241.0 | 20.6 | 1.76 | 0.000 | +0.573 | +0.550 |

## NY box rule on London + Dow
Pre-registered verdict: **0 of 5 shown**. Top 3 of 6 variants (>= 100 trades).

![box_newmarkets](box_newmarkets.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GC LDN | 750 | 103 | 29% | -0.061 | -45.5 | 59.8 | 0.92 | 0.841 | -0.068 | -0.054 |
| 2 | NQ LDN | 801 | 115 | 25% | -0.067 | -53.6 | 78.5 | 0.91 | 0.868 | -0.058 | -0.074 |
| 3 | SI LDN | 837 | 115 | 27% | -0.072 | -60.2 | 76.6 | 0.91 | 0.892 | -0.063 | -0.080 |

## Narrow-box filter replication
Pre-registered verdict: **NOT SHOWN (pooled P 0.55)**. Top 3 of 6 variants (>= 50 trades).

![narrow_box](narrow_box.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ narrow box | 245 | 36 | 41% | +0.373 | +91.4 | 8.8 | 1.61 | 0.001 | +0.362 | +0.386 |
| 2 | NQ all days | 878 | 127 | 36% | +0.149 | +130.9 | 27.0 | 1.23 | 0.004 | +0.060 | +0.217 |
| 3 | GC all days | 812 | 113 | 43% | +0.082 | +66.9 | 20.3 | 1.16 | 0.042 | +0.047 | +0.113 |

## Limit / retest entry vs market entry
Pre-registered verdict: **limit entry NOT SHOWN (adverse selection)**. Top 3 of 20 variants (>= 100 trades).

![box_limit](box_limit.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ MKT | 884 | 127 | 37% | +0.161 | +141.9 | 27.0 | 1.25 | 0.002 | +0.087 | +0.217 |
| 2 | GC L1touch | 716 | 99 | 41% | +0.083 | +59.4 | 25.0 | 1.14 | 0.063 | +0.006 | +0.150 |
| 3 | GC MKT | 819 | 113 | 43% | +0.080 | +65.8 | 20.3 | 1.15 | 0.046 | +0.044 | +0.113 |

## Trade management (partials, break-even, trailing)
Pre-registered verdict: **NOT SHOWN**. Top 3 of 8 variants (>= 100 trades).

![management](management.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ BASE | 884 | 127 | 37% | +0.161 | +141.9 | 27.0 | 1.25 | 0.002 | +0.087 | +0.217 |
| 2 | NQ M3 | 884 | 127 | 48% | +0.118 | +104.6 | 21.8 | 1.25 | 0.004 | +0.100 | +0.133 |
| 3 | NQ M2 | 884 | 127 | 45% | +0.099 | +87.2 | 26.8 | 1.18 | 0.013 | +0.054 | +0.133 |

## Second NY edge candidates (H1-H3)
Pre-registered verdict: **0 of 3 shown**. Top 3 of 4 variants (>= 100 trades).

![second_edge](second_edge.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ base (NY box) | 884 | 127 | 37% | +0.161 | +141.9 | 27.0 | 1.25 | 0.002 | +0.087 | +0.217 |
| 2 | NQ H2 | 821 | 118 | 43% | -0.010 | -8.0 | 40.8 | 0.98 | 0.597 | +0.015 | -0.032 |
| 3 | NQ H3 | 405 | 58 | 31% | -0.056 | -22.9 | 32.9 | 0.92 | 0.770 | -0.172 | +0.045 |

## 70%+ win cells at 1:2 (432 feature cells)
Pre-registered verdict: **0 cells reached 70% on DEV**. Top 3 of 397 variants (>= 50 trades).

![seventy](seventy.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2R F6=2 & F10=1 | 77 | 12 | 55% | +0.503 | +38.7 | 6.3 | 2.03 | 0.001 | +0.432 | +0.580 |
| 2 | 2R F6=2 & F7=0 | 57 | 9 | 58% | +0.478 | +27.2 | 4.5 | 2.06 | 0.005 | +0.780 | +0.142 |
| 3 | 2R F1=0 & F2=1 | 62 | 10 | 53% | +0.427 | +26.5 | 4.3 | 1.85 | 0.011 | +0.430 | +0.422 |

## Which days win (10 features, keep one bucket)
Pre-registered verdict: **skip rule NOT SHOWN (P 0.34)**. Top 3 of 31 variants (>= 50 trades).

![win_days](win_days.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3R F1=0 only | 230 | 36 | 42% | +0.414 | +95.3 | 8.8 | 1.69 | 0.000 | +0.444 | +0.386 |
| 2 | 3R F6=2 only | 256 | 39 | 45% | +0.302 | +77.4 | 12.9 | 1.55 | 0.001 | +0.213 | +0.373 |
| 3 | 3R F7=0 only | 153 | 24 | 41% | +0.298 | +45.7 | 9.2 | 1.51 | 0.014 | +0.583 | +0.099 |

## Streak filters on the NQ box
Pre-registered verdict: **skip-after-a-win SHOWN (P 0.016)**. Top 3 of 11 variants (>= 100 trades).

![streaks](streaks.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | skip if last10>0 | 318 | 46 | 40% | +0.294 | +93.4 | 16.5 | 1.49 | 0.001 | +0.231 | +0.363 |
| 2 | skip if prev won | 561 | 81 | 39% | +0.260 | +145.9 | 11.8 | 1.43 | 0.000 | +0.159 | +0.343 |
| 3 | skip if wstreak>=2 | 781 | 112 | 37% | +0.193 | +150.8 | 22.9 | 1.31 | 0.001 | +0.120 | +0.251 |

## NY box rule at the Tokyo open
Pre-registered verdict: **0 of 4 shown**. Top 3 of 4 variants (>= 100 trades).

![box_tokyo](box_tokyo.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ TKY 3R trend | 801 | 115 | 37% | +0.018 | +14.6 | 45.7 | 1.03 | 0.362 | -0.070 | +0.085 |
| 2 | GC TKY 3R trend | 759 | 105 | 33% | -0.008 | -6.4 | 100.6 | 0.99 | 0.556 | -0.143 | +0.109 |
| 3 | ES TKY 3R trend | 772 | 111 | 35% | -0.133 | -102.7 | 110.5 | 0.80 | 0.996 | -0.147 | -0.122 |

## London / Tokyo breakout grid on NQ (144 variants)
Pre-registered verdict: **0 eligible**. Top 3 of 144 variants (>= 100 trades).

![session_breakouts](session_breakouts.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ LDN box60 15m trend stop-side 3.0R | 654 | 94 | 30% | +0.032 | +21.1 | 35.8 | 1.05 | 0.309 | +0.051 | +0.017 |
| 2 | NQ TKY box15 5m trend stop-mid 3.0R | 849 | 122 | 30% | +0.020 | +17.1 | 40.6 | 1.03 | 0.368 | +0.065 | -0.015 |
| 3 | NQ TKY box15 1m trend stop-mid 3.0R | 861 | 124 | 30% | +0.019 | +16.7 | 36.2 | 1.02 | 0.376 | -0.021 | +0.050 |

## NY box at 0.5R / 1R with direction filters (incl. strong candle)
Pre-registered verdict: **0 of 8 shown**. Top 3 of 120 variants (>= 100 trades).

![one_r_direction](one_r_direction.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | NQ 3R D9 | 475 | 68 | 41% | +0.258 | +122.3 | 24.0 | 1.44 | 0.000 | +0.150 | +0.337 |
| 2 | NQ 3R D2 | 532 | 76 | 37% | +0.213 | +113.5 | 13.2 | 1.34 | 0.002 | +0.187 | +0.233 |
| 3 | NQ 3R D5 | 547 | 79 | 37% | +0.192 | +105.2 | 17.9 | 1.31 | 0.003 | +0.058 | +0.293 |

## NY box rule on BTC / ETH perps
Pre-registered verdict: **0 of 6 shown**. Top 3 of 6 variants (>= 100 trades).

![perps](perps.png)

| # | variant | trades | /yr | win | mean R | total R | max DD R | PF | P | DEV mean R | TEST mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ETH NY 3R trend | 842 | 122 | 35% | -0.080 | -67.5 | 76.1 | 0.89 | 0.931 | -0.030 | -0.114 |
| 2 | BTC NY 3R trend | 808 | 117 | 34% | -0.145 | -117.4 | 130.8 | 0.81 | 0.996 | -0.058 | -0.202 |
| 3 | ETH LDN 3R trend | 778 | 113 | 31% | -0.181 | -141.0 | 154.3 | 0.80 | 0.998 | -0.127 | -0.224 |

