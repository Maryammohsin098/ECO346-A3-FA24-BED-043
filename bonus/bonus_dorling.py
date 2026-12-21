"""ECO346 Assignment 3 - Bonus: Dorling cartogram of the 2023 solar share of electricity.
Standalone script. Run from the repository root:  python code/bonus_dorling.py
Output: figures/fig4_bonus_dorling.svg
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
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
KEY = "ISO_A3_EH"                      # best join key found in Question 1
EE = "EPSG:8857"                       # Equal Earth
GREY = "#cfcfcf"
SRC = "Source: Our World in Data (Ember), 2023"
OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9})

# Pale-yellow end of YlOrRd is cut off so that low values do not look white
CM = LinearSegmentedColormap.from_list("ylor_t", plt.cm.YlOrRd(np.linspace(0.12, 1, 256)))

# ---------- data (read straight from the course repository) ----------
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")
world = gpd.read_file(io.BytesIO(urllib.request.urlopen(BASE + "geo/world_ne110.gpkg").read()))

# 2023 solar share, regional aggregates removed (iso_code empty or starting with OWID_)
s = solar[(solar["year"] == 2023) & solar["solar_share_elec"].notna()]
s = s[s["iso_code"].notna() & ~s["iso_code"].astype(str).str.startswith("OWID_")]

# join to the map, drop Antarctica
w = world.merge(s[["iso_code", "solar_share_elec"]], left_on=KEY, right_on="iso_code", how="left")
wm = w[w["CONTINENT"] != "Antarctica"]
vmax = float(np.ceil(wm["solar_share_elec"].max() / 5) * 5)     # top of the colour scale (40)

# population 2023 from WDI, matched on the same key; one circle per country that has a population
pop = wdi[wdi["year"] == 2023][["iso3", "pop"]].dropna()
d = wm.merge(pop, left_on=KEY, right_on="iso3", how="left").to_crs(EE)
d = d[d["pop"].notna()].copy()
print("circles drawn:", len(d), "of", len(wm))

# ---------- Dorling algorithm ----------
# 1. start every circle at its country's centre in Equal Earth coordinates
xy = np.array([[p.x, p.y] for p in d.geometry.representative_point()], dtype=float)
# 2. circle AREA proportional to population  ->  radius proportional to sqrt(population)
r = np.sqrt(d["pop"].to_numpy())
r = r / r.max() * 1.9e6                                         # largest circle (China) = 1.9 million m
home = xy.copy()
# 3. repeatedly push overlapping circles apart, with a gentle pull back to the home position
for it in range(400):
    moved = 0.0
    for i in range(len(xy)):
        dv = xy[i] - xy
        dist = np.hypot(dv[:, 0], dv[:, 1])
        dist[i] = np.inf
        need = r[i] + r - dist                                   # overlap with every other circle
        for j in np.where(need > 0)[0]:
            push = need[j] / 2 * dv[j] / max(dist[j], 1e-6)
            xy[i] += push
            xy[j] -= push
            moved += abs(need[j])
    xy += 0.02 * (home - xy)
    if moved < 1e3:
        break

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(12, 6.5))
for (x, y), rad, v in zip(xy, r, d["solar_share_elec"]):
    colour = GREY if np.isnan(v) else CM(v / vmax)
    ax.add_patch(plt.Circle((x, y), rad, fc=colour, ec="#777777", lw=0.3))
ax.set_aspect("equal")
ax.autoscale_view()
ax.set_axis_off()

for name in ["China", "India", "United States of America", "Indonesia", "Pakistan", "Brazil", "Nigeria"]:
    j = np.where(d["ADMIN"].to_numpy() == name)[0]
    if len(j):
        ax.text(xy[j[0], 0], xy[j[0], 1], name.replace("United States of America", "USA"),
                ha="center", va="center", fontsize=7)

sm = plt.cm.ScalarMappable(cmap=CM, norm=plt.Normalize(0, vmax))
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.5)
cb.set_label("Solar share of electricity generation, 2023 (%)")
ax.legend(handles=[Patch(facecolor=GREY, label="No solar data")], loc="lower left", frameon=False)
ax.set_title("Dorling cartogram: circle area = population 2023, colour = solar share of electricity",
             fontsize=11)
fig.text(0.5, 0.02, SRC + "; population: World Bank WDI, 2023. "
         "Positions start from Equal Earth (EPSG:8857) centroids.", ha="center", fontsize=7.5)
fig.savefig(OUT / "fig4_bonus_dorling.svg", bbox_inches="tight")
plt.close(fig)
print("saved", OUT / "fig4_bonus_dorling.svg")
