# The 12th Man: what are Premier League fans worth?

**A natural experiment.** From June 2020 to May 2021, 419 Premier League matches were played behind closed doors because of COVID-19.
Same clubs, same referees, same rules, no crowds. This project uses that window to measure how much the home crowd is worth in points, places and money.

![Home advantage by season](figures/01_home_advantage_by_season.png)

🎬 **Video:** [fans-home-advantage.mp4](video/fans-home-advantage.mp4) · 📊 **Power BI:** [`powerbi/`](powerbi/) · 📓 **Notebook:** [fans_home_advantage.ipynb](fans_home_advantage.ipynb)

## The business problem

Clubs price tickets, allocate away ends and invest in stadiums as if the crowd were only a revenue line. If the crowd also *wins points*,
it is worth league places, and each Premier League place was worth about **£2.8m** in central payments in 2023/24 (Premier League distribution
figures, as reported by Football365 and Sports Illustrated). That changes how a club should value its matchday.

## Hypotheses (α = 0.05, one-sided)

* **H0:** Home advantage is the same with and without crowds.
* **H1:** Home advantage is smaller when stadiums are empty.

## Data

15 seasons of Premier League results, 2010/11 to 2024/25 (5,700 matches), from the open [openfootball/football.json](https://github.com/openfootball/football.json) project.
Each match is labelled **Full** (crowds), **Empty** (17 Jun 2020 – 17 May 2021) or **Limited** (2–19 Dec 2020 and 18–23 May 2021, when some fans were allowed; excluded).

**Data-quality fix:** in the source file, 66 matches from the 2019/20 restart (played July 2020) are dated July 2019, before that season began.
They are shifted forward a year, and a check now asserts that every match falls inside its season.

## Method and results

**Test 1, points per match.** Home points minus away points for every match, compared with Welch's t-test and a 20,000-shuffle permutation test.

| | Matches | Home minus away points per match |
|---|---:|---:|
| With crowds | 5,228 | **+0.45** |
| Empty stadiums | 419 | **+0.01** |
| Difference (95% bootstrap CI) | | 0.44 (0.18 to 0.70) |

One-sided Welch p = 0.0006; permutation p < 0.0001.

**Test 2, Poisson goals model that controls for team strength** (Maher, 1982; Dixon & Coles, 1997). Goals scored depend on the team's attack and the
opponent's defence (estimated separately for every team in every season), a home effect, and a **home × empty-stadium interaction**.

| Term | Coefficient | Meaning |
|---|---:|---|
| home | 0.233 | home teams score 26% more goals with crowds |
| home × empty | -0.148 (SE 0.057) | without crowds the home boost falls to 9% |

One-sided p for the interaction = **0.0048**.

![Result mix](figures/02_results_mix.png)

## Decision

Both tests give p < 0.05, so we **reject H0**: home advantage is significantly smaller without crowds, even after controlling for team strength.

## From model impact to business impact

| Step | Value | Source |
|---|---:|---|
| Home points per game, crowds vs empty | 1.60 vs 1.39 | this data |
| Points a season from 19 home games | **≈ 4.0** | this data |
| Average points between neighbouring places | 3.5 | final tables, 15 seasons |
| League places a season | **≈ 1.1** | this data |
| Value at £2.8m a place (2023/24) | **≈ £3.2m a season** | Premier League payments |

That is a **floor**: it excludes ticketing, hospitality and sponsorship. For a club, the practical reading is that pricing that empties
stands, or moves home fans away from the pitch, has a sporting cost as well as a revenue one.

## Limitations

* One natural experiment: the empty period also had congested fixtures, no pre-season and five substitutes.
* Measures the total crowd effect, not its channels (referee bias, player motivation, familiarity).
* The money figure counts only league-position payments; the value of a crowd will vary by club.

## References

* Maher, M. J. (1982). Modelling association football scores. *Statistica Neerlandica*, 36(3), 109–118.
* Dixon, M. J., & Coles, S. G. (1997). Modelling association football scores and inefficiencies in the football betting market. *Journal of the Royal Statistical Society C*, 46(2), 265–280.
* McCarrick, D., Bilalic, M., Neave, N., & Wolfson, S. (2021). Home advantage during the COVID-19 pandemic: Analyses of European football leagues. *Psychology of Sport and Exercise*, 56, 102013.
* Pollard, R. (1986). Home advantage in soccer: A retrospective analysis. *Journal of Sports Sciences*, 4(3), 237–248.

## Repository layout

| Path | What it is |
|---|---|
| `fans_home_advantage.ipynb` | The full analysis, executed, with every output |
| `fans_home_advantage.py` | The same notebook as a plain Python script (jupytext percent format) |
| `figures/` | Charts used in this README |
| `data/` | Processed data the notebook writes and the raw openfootball JSON (public domain) |
| `powerbi/` | Power BI dashboard: data tables, screenshots and a build guide |
| `video/` | A 46-second explainer film of the result |
| `results.json` | Every number quoted in this README, written by the notebook |

## Reproduce

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute fans_home_advantage.ipynb --output fans_home_advantage.ipynb
```
