# %% [markdown]
# # The 12th Man: what are Premier League fans worth?
#
# **Business question.** A Premier League club sells a matchday experience, but does the crowd also *win points*?
# If the home crowd is worth points, it is worth league places, and every place is worth roughly **£2.8m** in
# Premier League merit and broadcast payments (2023/24). That changes how a club values ticket pricing,
# away-end allocation and stadium investment.
#
# **Natural experiment.** From June 2020 to May 2021, Premier League matches were played behind closed doors
# because of COVID-19. The same clubs, the same referees and the same rules, but no crowds. That gives a rare
# chance to measure the crowd effect directly.
#
# **Hypotheses**
#
# * **H0:** Home advantage is the same with and without crowds.
# * **H1:** Home advantage is smaller when stadiums are empty.
#
# We test this two ways: (1) a simple comparison of points per match, and (2) a Poisson goals model that
# controls for how strong each team was in each season, so the result is not just "better teams happened to be at home".
# Significance level: **α = 0.05** (one-sided, because the business question is whether the crowd *adds* value).

# %%
import json, glob, re
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
import statsmodels.api as sm
from scipy import stats
import vizstyle as vs
vs.apply()
rng = np.random.default_rng(42)

# %% [markdown]
# ## 1. Data
# Match results for 15 Premier League seasons (2010/11 to 2024/25, 5,700 matches) from the open
# [openfootball/football.json](https://github.com/openfootball/football.json) project (public domain).

# %%
rows = []
for f in sorted(glob.glob("data/epl_*.json")):
    season = re.search(r"epl_(\d{4}-\d{2})", f).group(1)
    for m in json.load(open(f))["matches"]:
        ft = m.get("score", {}).get("ft")
        if not ft:
            continue
        rows.append(dict(season=season, date=m["date"], home=m["team1"], away=m["team2"], hg=ft[0], ag=ft[1]))
df = pd.DataFrame(rows)
df["date"] = pd.to_datetime(df["date"])
# Data fix: in the source file, 66 of the 2019/20 restart matches played in July 2020 are dated July 2019
# (before that season even started on 9 Aug 2019). Shift them forward one year.
bad = (df.season == "2019-20") & (df.date < "2019-08-01")
print("Mis-dated 2019/20 restart matches fixed:", bad.sum())
df.loc[bad, "date"] = df.loc[bad, "date"] + pd.DateOffset(years=1)
y0 = df.season.str[:4].astype(int)
assert ((df.date >= pd.to_datetime(y0.astype(str) + "-08-01")) & (df.date <= pd.to_datetime((y0 + 1).astype(str) + "-07-31"))).all()
df["home"] = df["home"].str.replace(r" FC$| AFC$", "", regex=True).str.strip()
df["away"] = df["away"].str.replace(r" FC$| AFC$", "", regex=True).str.strip()
print(df.shape, df.season.nunique(), "seasons")
df.head()

# %% [markdown]
# ### Labelling crowd status
# * **Empty**: 17 June 2020 (restart) to 17 May 2021, behind closed doors.
# * **Limited** (excluded from the test): 2–19 December 2020, when up to 2,000 fans were allowed in some areas,
#   and the last two rounds of 2020/21 (18–23 May 2021, up to 10,000 fans). Excluding these keeps the comparison clean.
# * **Full**: every other match.

# %%
def crowd(d):
    if pd.Timestamp("2020-06-17") <= d <= pd.Timestamp("2021-05-23"):
        if pd.Timestamp("2020-12-02") <= d <= pd.Timestamp("2020-12-19") or d >= pd.Timestamp("2021-05-18"):
            return "Limited"
        return "Empty"
    return "Full"
df["crowd"] = df["date"].apply(crowd)
df["home_pts"] = np.select([df.hg > df.ag, df.hg == df.ag], [3, 1], 0)
df["away_pts"] = np.select([df.ag > df.hg, df.hg == df.ag], [3, 1], 0)
df["pts_diff"] = df.home_pts - df.away_pts
df["result"] = np.select([df.hg > df.ag, df.hg == df.ag], ["Home win", "Draw"], "Away win")
print(df.crowd.value_counts())
assert df.duplicated(["date", "home", "away"]).sum() == 0
assert (df.groupby("season").size() == 380).all()

# %% [markdown]
# ## 2. First look: home advantage season by season

# %%
season_tbl = (df[df.crowd != "Limited"].groupby(["season", "crowd"])
              .agg(matches=("pts_diff", "size"), home_ppg=("home_pts", "mean"), away_ppg=("away_pts", "mean"),
                   home_win=("result", lambda s: (s == "Home win").mean()), home_gd=("hg", "mean"), away_g=("ag", "mean"))
              .reset_index())
season_tbl["home_adv_pts"] = season_tbl.home_ppg - season_tbl.away_ppg
season_tbl["home_adv_goals"] = season_tbl.home_gd - season_tbl.away_g
season_tbl.round(3)

# %%
plot = season_tbl.copy()
plot["label"] = plot.season.str.replace("20", "", n=1) + np.where(plot.crowd == "Empty", "\n(empty)", "")
plot = plot.sort_values(["season", "crowd"], ascending=[True, False])
fig, ax = plt.subplots(figsize=(10, 4.2))
colors = np.where(plot.crowd == "Empty", vs.ORANGE, vs.BLUE)
ax.bar(range(len(plot)), plot.home_adv_pts, color=colors, width=0.7, edgecolor="white", linewidth=2)
ax.set_xticks(range(len(plot)), plot.label, fontsize=8)
ax.axhline(0, color=vs.INK2, lw=0.8)
ax.set_ylabel("Home minus away points per match")
ax.set_title("Home advantage collapsed when the fans were locked out")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=vs.BLUE, label="With crowds"), Patch(color=vs.ORANGE, label="Behind closed doors")], loc="upper right", ncol=2)
ax.set_ylim(plot.home_adv_pts.min() - 0.1, 0.85)
plt.savefig("figures/01_home_advantage_by_season.png"); plt.show()

# %% [markdown]
# ## 3. Test 1: points per match, crowds vs empty stadiums
# Each match gives one number: home points minus away points (+3 home win, 0 draw, −3 away win).
# We compare the average of this number between the two groups with Welch's t-test, and confirm it with a
# permutation test (shuffle the crowd labels 20,000 times), which makes no assumption about the shape of the data.

# %%
full = df.loc[df.crowd == "Full", "pts_diff"].to_numpy()
empty = df.loc[df.crowd == "Empty", "pts_diff"].to_numpy()
t, p_two = stats.ttest_ind(full, empty, equal_var=False)
p_welch = p_two / 2 if t > 0 else 1 - p_two / 2
obs = full.mean() - empty.mean()
pooled = np.concatenate([full, empty]); n_f = len(full)
perm = np.empty(20000)
for i in range(20000):
    rng.shuffle(pooled)
    perm[i] = pooled[:n_f].mean() - pooled[n_f:].mean()
p_perm = (perm >= obs).mean()
boot = [rng.choice(full, len(full)).mean() - rng.choice(empty, len(empty)).mean() for _ in range(5000)]
ci = np.percentile(boot, [2.5, 97.5])
test1 = dict(n_full=len(full), n_empty=len(empty), adv_full=full.mean(), adv_empty=empty.mean(), diff=obs,
             ci_low=ci[0], ci_high=ci[1], t=t, p_welch=p_welch, p_perm=p_perm)
pd.Series(test1).round(4)

# %% [markdown]
# ## 4. Test 2: Poisson goals model that controls for team strength
# A simple comparison could be fooled if, say, the strong teams happened to play more home games in the empty period.
# So we fit the standard football goals model (Maher, 1982; Dixon & Coles, 1997): goals scored by a team follow a
# Poisson distribution whose rate depends on the team's attack strength, the opponent's defence strength
# (both estimated separately for every season), a home effect, and **a home × empty-stadium interaction**.
#
# * If the interaction coefficient is 0, crowds make no difference (H0).
# * If it is negative, home advantage shrinks without fans (H1).

# %%
m = df[df.crowd != "Limited"].copy()
long = pd.concat([
    pd.DataFrame(dict(goals=m.hg, team=m.home + "|" + m.season, opp=m.away + "|" + m.season, home=1, empty=(m.crowd == "Empty").astype(int))),
    pd.DataFrame(dict(goals=m.ag, team=m.away + "|" + m.season, opp=m.home + "|" + m.season, home=0, empty=(m.crowd == "Empty").astype(int))),
], ignore_index=True)
glm = smf.glm("goals ~ home + home:empty + C(team) + C(opp)", data=long, family=sm.families.Poisson()).fit()
coef = glm.params[["home", "home:empty"]]; se = glm.bse[["home", "home:empty"]]
z = coef / se
p_glm = stats.norm.cdf(z["home:empty"])  # one-sided: interaction < 0
glm_tbl = pd.DataFrame(dict(coef=coef, se=se, z=z, rate_ratio=np.exp(coef)))
print(glm_tbl.round(4)); print("one-sided p for home:empty =", round(p_glm, 5))
ha_full = np.exp(glm.params["home"]); ha_empty = np.exp(glm.params["home"] + glm.params["home:empty"])
print(f"Home teams score {100*(ha_full-1):.1f}% more goals with crowds, {100*(ha_empty-1):.1f}% more without.")

# %% [markdown]
# ## 5. Decision on the hypothesis

# %%
reject = (p_welch < 0.05) and (p_glm < 0.05)
print(f"Test 1 (points): one-sided Welch p = {p_welch:.4f}, permutation p = {p_perm:.4f}")
print(f"Test 2 (Poisson, team-strength controlled): one-sided p = {p_glm:.4f}")
print("DECISION:", "Reject H0 - home advantage is smaller without crowds." if reject else "Fail to reject H0 - not enough evidence that crowds change home advantage.")

# %% [markdown]
# ## 6. From model to money: what is a crowd worth to one club?
# The business translation has three steps, each from this data:
# 1. **Points.** Home points per game with crowds minus without, times 19 home games a season.
# 2. **Places.** How many points separate neighbouring places in a typical final table (median gap, positions 1–20, 15 seasons).
# 3. **Money.** Each Premier League place was worth about **£2.8m** in central payments in 2023/24
#    (Premier League distribution figures, reported by Football365 and Sports Illustrated).
#
# This ignores ticket, hospitality and shirt revenue, which a crowd brings directly, so it is a floor on the value of fans, not a total.

# %%
home_ppg_full = df.loc[df.crowd == "Full", "home_pts"].mean()
home_ppg_empty = df.loc[df.crowd == "Empty", "home_pts"].mean()
pts_per_season = (home_ppg_full - home_ppg_empty) * 19
tables = pd.concat([df[["season", "home", "home_pts"]].rename(columns={"home": "team", "home_pts": "pts"}),
                    df[["season", "away", "away_pts"]].rename(columns={"away": "team", "away_pts": "pts"})])
tables = tables.groupby(["season", "team"]).pts.sum().reset_index().sort_values(["season", "pts"], ascending=[True, False])
tables["pos"] = tables.groupby("season").cumcount() + 1
gaps = tables.groupby("season").pts.apply(lambda s: -s.diff().dropna()).reset_index(drop=True)
pts_per_place = gaps.mean()
places = pts_per_season / pts_per_place
value_gbp_m = places * 2.8
impact = dict(home_ppg_full=home_ppg_full, home_ppg_empty=home_ppg_empty, points_per_season=pts_per_season,
              avg_points_per_place=pts_per_place, places_per_season=places, merit_value_gbp_m=value_gbp_m)
pd.Series(impact).round(3)

# %%
fig, ax = plt.subplots(figsize=(8, 3.6))
cats = ["Home win", "Draw", "Away win"]
f_share = df[df.crowd == "Full"].result.value_counts(normalize=True).reindex(cats)
e_share = df[df.crowd == "Empty"].result.value_counts(normalize=True).reindex(cats)
x = np.arange(3)
ax.bar(x - 0.18, f_share, 0.34, color=vs.BLUE, label="With crowds")
ax.bar(x + 0.18, e_share, 0.34, color=vs.ORANGE, label="Behind closed doors")
for i in range(3):
    ax.text(i - 0.18, f_share.iloc[i] + 0.01, f"{f_share.iloc[i]:.0%}", ha="center", fontsize=9)
    ax.text(i + 0.18, e_share.iloc[i] + 0.01, f"{e_share.iloc[i]:.0%}", ha="center", fontsize=9)
ax.set_xticks(x, cats); ax.set_ylabel("Share of matches"); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.set_title("Without fans, away wins became as common as home wins"); ax.set_ylim(0, 0.58); ax.legend(loc="upper center", ncol=2)
plt.savefig("figures/02_results_mix.png"); plt.show()

# %% [markdown]
# ## 7. Limitations
# * **One natural experiment.** The empty period also had congested fixtures, no pre-season and five substitutes; these could
#   affect home and away teams differently.
# * **Referee effects.** Published work (McCarrick et al., 2021) finds referees treated away teams more leniently with fans present;
#   this analysis measures the total crowd effect, not its channels.
# * **The money figure is a floor.** It counts only league-position payments, not ticketing, hospitality or sponsorship.
# * **Averages.** The value of a crowd will differ by club (stadium size, atmosphere, travel distance).
#
# ## References
# * Maher, M. J. (1982). Modelling association football scores. *Statistica Neerlandica*, 36(3), 109–118.
# * Dixon, M. J., & Coles, S. G. (1997). Modelling association football scores and inefficiencies in the football betting market. *JRSS C*, 46(2), 265–280.
# * McCarrick, D., Bilalic, M., Neave, N., & Wolfson, S. (2021). Home advantage during the COVID-19 pandemic: Analyses of European football leagues. *Psychology of Sport and Exercise*, 56, 102013.
# * Pollard, R. (1986). Home advantage in soccer: A retrospective analysis. *Journal of Sports Sciences*, 4(3), 237–248.

# %%
out = dict(test1={k: float(v) for k, v in test1.items()}, glm=dict(home=float(coef["home"]), interaction=float(coef["home:empty"]),
           se_interaction=float(se["home:empty"]), p_one_sided=float(p_glm), ha_full=float(ha_full), ha_empty=float(ha_empty)),
           impact={k: float(v) for k, v in impact.items()}, reject=bool(reject))
json.dump(out, open("results.json", "w"), indent=2)
df.to_csv("data/epl_matches_2010_2025_with_crowd_status.csv", index=False)
season_tbl.to_csv("data/season_home_advantage.csv", index=False)
print(json.dumps(out, indent=1))
