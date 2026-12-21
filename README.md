# ECO346-A3-FA24-BED-043
Data Visualization and Techniques - Assignment 3

`Focus country:` Comoros (COM)  

---
Repository contents
---
File                                       Description
---
`EC0346_Assignment3_Solved_Roll043.docx`   Written assignment answers and
result tables
`Q1_solar_2023_equal_earth.png`            2023 solar electricity share
choropleth
`Q2_projection_comparison.png`             Web Mercator and Equal Earth
projection comparison
`Q3_solar_share_change.png`                Change in solar electricity share
between 2013 and 2023
`solar_share_change_2013_2023.csv`         Country-level 2013, 2023, and
change values
`create_maps.py`                           Python script for the main
calculations and maps
`bonus_cartogram.R`                        R script for the population
cartogram
`owid_energy_solar.csv`                    Solar electricity share dataset
`wdi_multi.csv`                            World Development Indicators
dataset, including population
`world_ne110.gpkg`                         Natural Earth world map GeoPackage
`countries.csv`                            Country list used to identify the
focus country
---
Focus country calculation
For roll number (N = 43):
[ k = ((43 - 1) `\bmod 217`{=tex}) + 1 = 43 ]
The 43rd row in `countries.csv` is Comoros (COM), in Sub-Saharan
Africa. Comoros is classified as a lower-middle-income country in the
supplied country list.
---
1. Joining data to a world map
1.1 Preparing the 2023 solar data
The solar dataset was filtered to retain observations for 2023 with a
non-missing `solar_share_elec` value. Rows with an empty `iso_code` or
an `iso_code` beginning with `OWID_` were then removed, as required by
the assignment.
Data-cleaning step                         Number of rows
---
2023 rows with non-missing solar share                248
Rows removed (empty or `OWID_` codes)                  38
Country-level rows remaining                  210
1.2 Comparing the three join keys
The cleaned solar data was joined to the Natural Earth map using each of
the three specified keys. The number below represents map units that
received a non-missing solar-share value.
Join key        Map units receiving a value
---
`ISO_A3`                                167
`ISO_A3_EH`                         169
`ADM0_A3`                               167
Best join key: `ISO_A3_EH`. It gives the highest number of matched
map units (169), compared with 167 for each of the other two keys.
1.3 Anti-join results
Using `ISO_A3_EH` and excluding Antarctica, the map units that did not
receive a solar-share value are:
Western Sahara; French Southern and Antarctic Lands; Lesotho; Ukraine;
Northern Cyprus; Somaliland; Kosovo.  
There are 41 solar-data rows without a matching map unit in the
supplied map layer.
Why does `ISO_A3` miss two large countries?
The Natural Earth map uses the placeholder code `-99` for France and
Norway in its `ISO_A3` field, rather than their standard ISO codes.
`ISO_A3_EH` provides the corrected codes and therefore matches these
countries. Most unmatched data rows belong to small island states or
territories that are not represented as separate polygons in this
particular map layer.
1.4 Focus country: Comoros
Item                                  Result
---
Focus-country number, (k)             43
Focus country                         Comoros
ISO3 code                             COM
2023 solar electricity share          0.0%
Separate map unit in supplied layer   No
Comoros has a 2023 solar electricity share of 0.0% in the supplied
data. It does not appear as a separate map unit because the supplied
Natural Earth map layer does not contain a separate polygon for Comoros.
1.5 2023 solar-share map
The map uses the best-performing join key, `ISO_A3_EH`, and the Equal
Earth projection (EPSG:8857). A sequential colour palette is used
because solar share is a non-negative magnitude. Map areas without a
matching value are shown in grey.
![Solar share of electricity by country in 2023 --- Equal Earth](Q1_solar_2023_equal_earth.png)
Figure 1. Solar share of electricity by country, 2023. Grey areas
indicate missing values or map units without a matched observation.
---
2. Projection change: what a map says --- 15 marks
For each projection, the area of each continent was calculated as a
percentage of the total mapped area, excluding Antarctica. The
denominator includes the remaining map units, including the very small
"Seven seas (open ocean)" category.
2.1 Continent area comparison
Continent                   Web Mercator (EPSG:3857)   Equal Earth (EPSG:8857)
---
Africa                                        10.24%                    22.18%
Asia                                          14.37%                    23.14%
Europe                                        31.13%                    17.08%
North America                                 34.62%                    18.13%
Oceania                                        3.27%                     6.30%
South America                                  6.36%                    13.15%
Seven seas (open ocean)                        0.01%                     0.01%
2.2 Projection comparison figure
![Web Mercator and Equal Earth projection](Q2_projection_comparison.png)
Figure 2. The same 2023 solar-share data shown using Web Mercator and
Equal Earth projections.
2.3 Interpretation
Web Mercator greatly enlarges land areas at higher latitudes. Europe
appears to occupy 31.13% and North America 34.62% of mapped area
in Web Mercator, but their Equal Earth shares are only 17.08% and
18.13%, respectively. Africa rises from 10.24% in Web Mercator
to 22.18% in Equal Earth, while Asia rises from 14.37% to
23.14%.
Equal Earth is more suitable for comparing continent areas because it is
an equal-area projection and preserves relative area. Web Mercator is
useful for some web mapping and navigation purposes, but its area
distortion makes it unsuitable for this type of comparison.
---
3. Mapping change --- 15 marks
3.1 Change in solar share from 2013 to 2023
For each country with observations in both years, the change was
calculated as:
[ `\text{Change}`{=tex} = `\text{Solar share}`{=tex}{2023} -
`\text{Solar share}`{=tex}{2013} ]
The result is expressed in percentage points, not percent growth.
Result                                       Number of countries
---
Countries with an increase                                   148
Countries with a decrease                                      1
Countries with no change                                      20
Total countries with a mapped change                 169
The largest increase was recorded by Palestine (PSE).
Palestine solar share                             Value
---
2013                                             0.000%
2023                                            40.000%
Change                +40.000 percentage points
Focus-country result: Comoros
Comoros solar share                           Value
---
2013                                         0.000%
2023                                         0.000%
Change              0.000 percentage points
Comoros is not displayed as a separate area on the map because the
supplied Natural Earth layer does not contain a separate Comoros
polygon.
3.2 Solar-share change map
![Change in solar electricity share from 2013 to](Q3_solar_share_change.png)
Figure 3. Change in solar share of electricity, 2013--2023, using an
Equal Earth projection. Positive and negative changes are distinguished
by a diverging colour palette.
3.3 Palette choice
A diverging palette is appropriate because the variable represents
change and can take both positive and negative values. Zero is the
meaningful midpoint separating increases from decreases. A sequential
palette would show only the magnitude of change and would not clearly
distinguish an increase from a decrease. The diverging palette therefore
communicates both the direction and magnitude of change.
---
Reproducibility
Python analysis and maps
The main analysis and figures were created with `create_maps.py`. The
script uses:
`pandas` for filtering, joining, and reshaping tabular data;
`geopandas` for reading and transforming the world map;
`matplotlib` for plotting the maps.
Install the required Python packages:
``` bash
pip install pandas geopandas matplotlib
```
Keep the input datasets and script in the same working directory, or
update the input/output paths in `create_maps.py` to match your local
setup. Run:
``` bash
python create_maps.py
```
The script creates the three main figures and
`solar_share_change_2013_2023.csv`.
Input datasets
The analysis expects these supplied files:
``` text
owid_energy_solar.csv
wdi_multi.csv
world_ne110.gpkg
countries.csv
```
---
Bonus --- Population cartogram (up to 5 marks)
Objective
The bonus map uses the 2023 population variable from `wdi_multi.csv` to
resize countries, while the fill colour represents each country's 2023
solar electricity share.
Method
The R script `bonus_cartogram.R`:
Filters the solar dataset to 2023 and removes missing values and
aggregate `OWID_` rows.
Extracts 2023 population values from `wdi_multi.csv`.
Joins the solar and population data to the Natural Earth world map
using `ISO_A3_EH`.
Excludes Antarctica and transforms the map to Equal Earth
(EPSG:8857).
Uses the contiguous cartogram method to resize countries according
to population.
Colours each country by its solar electricity share and saves the
output as `Bonus_population_cartogram.png`.
Interpretation
A population cartogram changes the size of countries according to their
population rather than their geographical area. Countries with larger
populations become visually larger, while less populated countries
shrink. The fill colour represents the 2023 solar electricity share.
This allows the map to communicate both population size and solar-energy
performance.
The cartogram also changes the visual impression of the world: countries
that occupy relatively little land but have large populations become
more prominent, while large, sparsely populated countries shrink. It
therefore provides a different perspective from a conventional
geographical map.
Running the bonus script
The bonus requires R and the following packages:
``` r
install.packages(c("sf", "dplyr", "readr", "cartogram", "ggplot2"))
```
Place `bonus_cartogram.R` and the required input datasets in the working
directory, then run:
``` r
source("bonus_cartogram.R")
```
The script saves the generated figure as:
``` text
Bonus_population_cartogram.png
```
Technical note: The script uses `cartogram_cont()` from the current
CRAN `cartogram` package for contiguous cartogram generation.
---
Conclusion
The analysis found that `ISO_A3_EH` was the most effective of the three
tested join keys, matching 169 map units. The projection comparison
showed that Web Mercator substantially distorts continent-area
comparisons, while Equal Earth provides a more appropriate equal-area
view. Between 2013 and 2023, solar electricity share increased in 148
mapped countries, decreased in one, and remained unchanged in 20. The
bonus population cartogram adds another perspective by representing
population through country size and solar share through colour.
