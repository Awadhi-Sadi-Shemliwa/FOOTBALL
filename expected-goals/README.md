# Expected Goals: Is a Hot Striker Worth Paying For?

**Every shot from the 2015/16 Premier League season, turned into a model that estimates how likely each shot was to become a goal, and used to answer a transfer question: when a striker scores more than expected, is that a skill you can buy, or a streak that fades?**

▶ **[Watch the project video](https://awadhi-sadi-shemliwa.github.io/FOOTBALL/expected-goals/football-what-repeats_hq.html)** · 🧭 **[Step-by-step interactive walkthrough](https://awadhi-sadi-shemliwa.github.io/FOOTBALL/expected-goals/football_expected_goals_animation.html)** · 📓 **[Full analysis notebook](football_expected_goals_analysis.ipynb)**

---

## In plain English

**What is "expected goals" (xG)?**
Not every shot is equal. A tap-in from six yards almost always goes in; a shot from 30 yards almost never does. An xG model gives every shot a number between 0 and 1: the chance that a typical player scores from that position and situation. A shot with xG 0.30 is scored about 3 times in 10.

Add up a player's xG over a season and you get how many goals their chances were *worth*. Compare that with how many they *actually* scored, and you can see who finished better or worse than their chances suggested.

**Why a club cares:** strikers are expensive. If a player scored 20 goals but his chances were only worth 14, a club needs to know whether he is an elite finisher (a skill that should continue) or had a lucky season (which usually fades). Paying for luck is an expensive mistake.

---

## The answer

Across **56 players** with at least 20 shots in each half of the season:

| What I compared between the first and second half of the season | Correlation | Meaning |
|---|---|---|
| Scoring **more than expected** (finishing above xG) | **r = −0.08** | Essentially zero: beating your xG in the first half told you nothing about the second half |
| The **quality of chances** a player gets (xG per shot) | **r = 0.66** | Strong: players who got good chances kept getting them |

**Recommendation: buy players who consistently get into good scoring positions, not players on a finishing hot streak.**

For example, Riyad Mahrez scored 13 non-penalty goals from chances worth about 7.3 (+5.7), and Sergio Agüero 20 from about 14.6 (+5.4). Odion Ighalo scored 15 from chances worth about 18.0 (−3.0). The analysis suggests these gaps are mostly not something to pay for or to sell over.

---

## How good is the model?

The model was trained on the first 304 matches of the season and tested on the **final 76 matches**, which it had never seen. That mimics using it on future games.

| Model | Log loss (lower is better) | AUC (higher is better) |
|---|---|---|
| Baseline: every shot gets the average scoring rate (9%) | 0.330 | 0.500 |
| Logistic regression: distance + angle only | 0.301 | 0.727 |
| **Logistic regression: all features (my best model)** | **0.283** | **0.768** |
| Gradient boosting: all features | 0.285 | 0.758 |
| StatsBomb's own professional xG (benchmark) | 0.273 | 0.786 |

- **Log loss** measures how good the *probabilities* are. Accuracy is useless here: only about 9% of shots are goals, so predicting "no goal" every time would be 91% accurate.
- My best model closes most of the gap between the baseline and the professional benchmark. StatsBomb's model also uses information that isn't in the public data, such as shot height.
- The predictions are **well calibrated**: shots the model rated at around 33% were scored 32.7% of the time.
- Over the whole season, the model expected **916** non-penalty goals; **914** were scored.

**What matters most** (permutation importance): distance to goal, then the angle of the goal mouth, then how close the nearest defender is and which body part was used.

---

## What I did

1. **Data:** 9,908 shots from 380 matches (StatsBomb Open Data).
2. **Cleaning:**
   - StatsBomb only records flags such as "under pressure" or "first-time shot" when they are true, so empty cells mean *false*, not *missing*. Filling them with false keeps the data correct; dropping rows would have thrown most of it away.
   - **Penalties removed** (91 taken, 81% scored): they are a different kind of event and would distort open-play predictions.
3. **Features:** turned pitch coordinates into **distance** and **angle** to goal; added defender and goalkeeper positions, body part, technique and phase of play.
4. **Split by date:** train on the first 80% of matches, test on the last 20%, with every shot from a match kept on the same side.
5. **Models:** baseline, two logistic regressions, gradient boosting, compared with StatsBomb's xG.
6. **Decision analysis:** season xG for every player using predictions from models that never saw that player's match, then the first-half vs second-half comparison above.

---

## Limitations

- **One season, one league.** The persistence result comes from 56 players over half-seasons; a longer period would be a stronger test.
- **Shots only.** The model judges the chance, not the build-up that created it.
- **Public data.** Missing details like shot height limit how close any public model can get to professional ones.

---

## Files

| File | What it is |
|---|---|
| [`football_expected_goals_analysis.ipynb`](football_expected_goals_analysis.ipynb) | The full analysis with outputs |
| [`football_expected_goals_animation.html`](https://awadhi-sadi-shemliwa.github.io/FOOTBALL/expected-goals/football_expected_goals_animation.html) | Interactive step-by-step explanation |
| [`football-what-repeats_hq.mp4`](football-what-repeats_hq.mp4) | Project video ([watch in browser](https://awadhi-sadi-shemliwa.github.io/FOOTBALL/expected-goals/football-what-repeats_hq.html)) |

**Tools:** Python, pandas, scikit-learn, matplotlib.

## Data credit

Data provided by **[StatsBomb Open Data](https://github.com/statsbomb/open-data)**, free for public research and analysis.
