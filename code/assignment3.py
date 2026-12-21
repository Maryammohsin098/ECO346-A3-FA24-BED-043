"""ECO346 Assignment 3 - FA24-BED-043  (solar share of electricity, world maps)
Run from the repository root:  python code/assignment3.py
"""
import io
import urllib.request
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
N = 43
K = ((N - 1) % 217) + 1
FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9})
GREY = "#cfcfcf"
from matplotlib.colors import LinearSegmentedColormap
CM = LinearSegmentedColormap.from_list("ylor_t", plt.cm.YlOrRd(np.linspace(0.12, 1, 256)))   # low end not white
SRC = "Source: Our World in Data (Ember), 2023"
EE, WM = "EPSG:8857", "EPSG:3857"

def save(fig, name):
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight"); plt.close(fig)

# ---------------- load from the course repository ----------------
countries = pd.read_csv(BASE + "countries.csv")
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")
world = gpd.read_file(io.BytesIO(urllib.request.urlopen(BASE + "geo/world_ne110.gpkg").read()))
world = world[world["CONTINENT"] != "Antarctica"].copy() if False else world   # keep for Q1.2/Q1.3
print("Map units:", len(world))

focus = countries.iloc[K - 1]
print(f"k = {K}: focus country = {focus['country']} ({focus['iso3']})")

# ---------------- Question 1 ----------------
# 1. 2023 rows with a value; drop regional aggregates
s = solar[(solar["year"] == 2023) & solar["solar_share_elec"].notna()]
print("\nQ1.1 rows in 2023 with a value:", len(s))
s = s[s["iso_code"].notna() & ~s["iso_code"].astype(str).str.startswith("OWID_")].copy()
print("countries remaining after removing aggregates:", len(s))

# 2. three joins
keys = ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]
got = {}
for k in keys:
    m = world.merge(s[["iso_code", "solar_share_elec"]], left_on=k, right_on="iso_code", how="left")
    got[k] = m["solar_share_elec"].notna().sum()
print("\nQ1.2 map units (of 177) that receive a value:", got)
best = max(got, key=got.get)
print("best key:", best)

# 3. anti-joins on the best key
no_map = s[~s["iso_code"].isin(world[best])]
print(f"\nQ1.3 data rows with no map unit ({len(no_map)}):")
print(no_map[["country", "iso_code", "solar_share_elec"]].to_string(index=False))
w = world.merge(s[["iso_code", "country", "solar_share_elec", "population"]], left_on=best,
                right_on="iso_code", how="left")
no_val = w[w["solar_share_elec"].isna() & (w["CONTINENT"] != "Antarctica")]
print(f"map units (excl. Antarctica) with no value ({len(no_val)}):")
print(no_val[["ADMIN", "ISO_A3", "ISO_A3_EH", "ADM0_A3", "CONTINENT"]].to_string(index=False))
miss_iso = world.merge(s[["iso_code", "solar_share_elec"]], left_on="ISO_A3", right_on="iso_code", how="left")
only_best = w[w["solar_share_elec"].notna() & miss_iso["solar_share_elec"].isna().values]
print("units that ISO_A3 misses but the best key finds:\n", only_best[["ADMIN", "ISO_A3", "ISO_A3_EH"]].to_string(index=False))

# 4. focus country
f_iso = focus["iso3"]
fv = s.loc[s["iso_code"] == f_iso, "solar_share_elec"]
print(f"\nQ1.4 focus {f_iso}: 2023 value =", fv.iloc[0] if len(fv) else "no value",
      "| has a map unit:", bool(world[best].eq(f_iso).any()))

# 5. map (Antarctica left out), Equal Earth
w["solar_share_elec"] = w["solar_share_elec"].astype(float)
wm = w[w["CONTINENT"] != "Antarctica"]

def choropleth(ax, gdf, crs, vmax):
    gdf = gdf.to_crs(crs)
    gdf[gdf["solar_share_elec"].isna()].plot(ax=ax, color=GREY, edgecolor="white", lw=0.2)
    gdf[gdf["solar_share_elec"].notna()].plot(ax=ax, column="solar_share_elec", cmap=CM,
                                              vmin=0, vmax=vmax, edgecolor="#777777", lw=0.25)
    ax.set_axis_off()

vmax = float(np.ceil(wm["solar_share_elec"].max() / 5) * 5)
fig, ax = plt.subplots(figsize=(11, 6))
choropleth(ax, wm, EE, vmax)
sm = plt.cm.ScalarMappable(cmap=CM, norm=plt.Normalize(0, vmax))
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.5)
cb.set_label("Solar share of electricity generation, 2023 (%)")
ax.legend(handles=[Patch(facecolor=GREY, label="No data")], loc="lower left", frameon=False)
ax.set_title("Share of electricity generated from solar power, 2023", fontsize=12)
fig.text(0.5, 0.02, SRC + ". Projection: Equal Earth (EPSG:8857). Antarctica not shown.",
         ha="center", fontsize=7.5)
save(fig, "fig1_solar_equal_earth")
print("max share:", wm.loc[wm.solar_share_elec.idxmax(), ["ADMIN", "solar_share_elec"]].tolist())

# ---------------- Question 2 ----------------
print("\nQ2.1 continent share of total map area (Antarctica excluded), %")
rows = {}
for lab, crs in [("Web Mercator", WM), ("Equal Earth", EE)]:
    a = wm.to_crs(crs).geometry.area
    rows[lab] = (a.groupby(wm["CONTINENT"]).sum() / a.sum() * 100)
tab = pd.DataFrame(rows).round(1)
tab["Mercator minus EqualEarth"] = (tab["Web Mercator"] - tab["Equal Earth"]).round(1)
print(tab.sort_values("Equal Earth", ascending=False))

fig, axes = plt.subplots(2, 1, figsize=(10, 12))
for ax, crs, nm in [(axes[0], WM, "Web Mercator (EPSG:3857)"), (axes[1], EE, "Equal Earth (EPSG:8857)")]:
    choropleth(ax, wm, crs, vmax)
    ax.set_title(nm, fontsize=11)
axes[1].legend(handles=[Patch(facecolor=GREY, label="No data")], loc="lower left", frameon=False)
cb = fig.colorbar(sm, ax=axes, orientation="horizontal", fraction=0.03, pad=0.03, shrink=0.5)
cb.set_label("Solar share of electricity generation, 2023 (%)")
fig.suptitle("Share of electricity generated from solar power, 2023: two projections", fontsize=12)
fig.text(0.5, 0.0, SRC + ". Projections as labelled on each map. Antarctica not shown.",
         ha="center", fontsize=7.5)
save(fig, "fig2_projections")

# ---------------- Question 3 ----------------
c = solar[solar["year"].isin([2013, 2023]) & solar["solar_share_elec"].notna()]
c = c[c["iso_code"].notna() & ~c["iso_code"].astype(str).str.startswith("OWID_")]
wide = c.pivot(index="iso_code", columns="year", values="solar_share_elec").dropna()
wide["change"] = wide[2023] - wide[2013]
ch = wm.merge(wide["change"].reset_index(), left_on=best, right_on="iso_code", how="left")
mp = ch[ch["change"].notna()]
print(f"\nQ3.1 countries with both years in data: {len(wide)} | on the map: {len(mp)}")
print("exact smallest change:", mp["change"].min())
print("both years zero:", int(((mp[best].map(wide[2013])==0)&(mp[best].map(wide[2023])==0)).sum()))
print("falls:", int((mp["change"] < 0).sum()), "| zero:", int((mp["change"] == 0).sum()),
      "| rises:", int((mp["change"] > 0).sum()))
top = mp.loc[mp["change"].idxmax()]
print(f"largest change: {top['ADMIN']} {top['change']:.1f} pp (2013 {wide.loc[top[best], 2013]:.1f} -> 2023 {wide.loc[top[best], 2023]:.1f})")
low = mp.loc[mp["change"].idxmin()]
print(f"largest fall: {low['ADMIN']} {low['change']:.2f} pp")
print("median change:", round(mp["change"].median(), 2), "| 90th percentile:", round(mp["change"].quantile(.9), 1))
print("falls listed:\n", mp[mp["change"] < 0][["ADMIN", "change"]].round(2).sort_values("change").to_string(index=False))
fi = wide["change"].get(f_iso, np.nan)
print("focus change:", "no value" if np.isnan(fi) else round(fi, 2))

# Palette decision: the change is almost never negative (see counts above), so a sequential
# palette that starts at zero is used; a diverging palette would give half its range to one tiny fall.
bins = [0, 2, 5, 10, 20, 100]
labs = ["0 or less", "0 to 2", "2 to 5", "5 to 10", "10 to 20", "more than 20"]
cols = ["#f7f7f7", "#fee8c8", "#fdbb84", "#fc8d59", "#e34a33", "#b30000"]
ch["cls"] = pd.cut(ch["change"], [-np.inf, 0.0] + bins[1:], labels=labs)
print("class counts:", ch["cls"].value_counts().reindex(labs).to_dict())
fig, ax = plt.subplots(figsize=(11, 6))
g2 = ch.to_crs(EE)
g2[g2["change"].isna()].plot(ax=ax, color=GREY, edgecolor="white", lw=0.2)
for lab, col in zip(labs, cols):
    g2[g2["cls"] == lab].plot(ax=ax, color=col, edgecolor="grey", lw=0.2)
ax.set_axis_off()
ax.legend(handles=[Patch(facecolor=c, edgecolor="grey", label=l) for l, c in zip(labs, cols)] +
          [Patch(facecolor=GREY, label="No data")], title="Change, percentage points",
          loc="lower left", frameon=False, fontsize=8, title_fontsize=8)
ax.set_title("Change in the solar share of electricity generation, 2013 to 2023", fontsize=12)
fig.text(0.5, 0.02, SRC + " (2013 and 2023). Projection: Equal Earth (EPSG:8857). Antarctica not shown.",
         ha="center", fontsize=7.5)
save(fig, "fig3_change_sequential")

# ---------------- Bonus: Dorling cartogram ----------------
pop = wdi[wdi["year"] == 2023][["iso3", "pop"]].dropna()
d = wm.merge(pop, left_on=best, right_on="iso3", how="left").to_crs(EE)
d = d[d["pop"].notna()].copy()
print("\nBonus: circles drawn:", len(d), "of", len(wm))
xy = np.array([[p.x, p.y] for p in d.geometry.representative_point()], dtype=float)
r = np.sqrt(d["pop"].to_numpy()); r = r / r.max() * 1.9e6          # radius proportional to sqrt(pop)
home = xy.copy()
for it in range(400):                                              # push overlapping circles apart
    moved = 0.0
    for i in range(len(xy)):
        dv = xy[i] - xy
        dist = np.hypot(dv[:, 0], dv[:, 1]); dist[i] = np.inf
        need = r[i] + r - dist
        idx = np.where(need > 0)[0]
        for j in idx:
            push = need[j] / 2 * dv[j] / max(dist[j], 1e-6)
            xy[i] += push; xy[j] -= push; moved += abs(need[j])
    xy += 0.02 * (home - xy)                                      # gentle pull back to true position
    if moved < 1e3: break
fig, ax = plt.subplots(figsize=(12, 6.5))
for (x, y), rad, v in zip(xy, r, d["solar_share_elec"]):
    ax.add_patch(plt.Circle((x, y), rad, fc=GREY if np.isnan(v) else CM(v / vmax),
                            ec="#777777", lw=0.3))
ax.set_aspect("equal"); ax.autoscale_view(); ax.set_axis_off()
for nm in ["China", "India", "United States of America", "Indonesia", "Pakistan", "Brazil", "Nigeria"]:
    j = np.where(d["ADMIN"].to_numpy() == nm)[0]
    if len(j): ax.text(xy[j[0], 0], xy[j[0], 1], nm.replace("United States of America", "USA"),
                       ha="center", va="center", fontsize=7)
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.5)
cb.set_label("Solar share of electricity generation, 2023 (%)")
ax.legend(handles=[Patch(facecolor=GREY, label="No solar data")], loc="lower left", frameon=False)
ax.set_title("Dorling cartogram: circle area = population 2023, colour = solar share of electricity", fontsize=11)
fig.text(0.5, 0.02, SRC + "; population: World Bank WDI, 2023. Positions start from Equal Earth (EPSG:8857) centroids.",
         ha="center", fontsize=7.5)
save(fig, "fig4_bonus_dorling")
