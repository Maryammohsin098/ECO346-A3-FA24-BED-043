# ECO346 Assignment 3 (Fall 2026), FA24-BED-043
Name: Maryam Mohsin
Roll No: FA24-BED-043  

N = 43, so k = ((43 - 1) mod 217) + 1 = 43. Focus country: **Comoros (COM)**, the 43rd row of `countries.csv`.
Language: Python. Data are read directly from the course repository.

## 1. Joining data to a world map
Report: countries remaining after removing aggregates; map units receiving a value under ISO_A3, ISO_A3_EH, ADM0_A3; best key; the two anti-joins; focus country value and map unit.

![Figure 1](figures/Q1_solar_2023_equal_earth.png)  
| Join key | Matched map units |
| :--- | :--- |
| ISO_A3|	167 |
|ISO_A3_EH | 169 |
| ADM0_A3 |	167 |  

- Map units without a value (excluding Antarctica): 7.
- Data rows without a matching map unit: 41.
- The seven unmatched map units are:
   `Western Sahara, French Southern and Antarctic Lands, Lesotho, Ukraine, Northern Cyprus, Somaliland and Kosovo.`
  
**Why ISO_A3 misses two large countries**   
The natural earth map assigns the placeholder code -99 to France and Norway under ISO_A3 instead of their standard ISO codes. ISO_A3_EH corrects this by using FRA and NOR. Most unmatched data rows represent small island nations and territories that are either not separately represented or are omitted in the map dataset due to their geographical scale.  

## 2. Projections change what a map says

![Figure 2](figures/Q2_projection_comparison.png)

|Continent |	Web Mercator |	Equal Earth |
| :--- | :--- | :--- |
|Africa | 10.24% |	22.18% |
|Asia |	14.37% |	23.14% |
|Europe |	31.13% |	17.08% |
|North America |	34.62% |	18.13% |
|Oceania |	3.27% |	6.30% |
|South America |	6.36% |	13.15% |  

**Which projection should a choropleth use, and why?**  
Web Mercator exaggerates the size of regions located farther from the equator. This makes Europe and North America appear much larger. For example, North America occupies 34.62% of mapped area in Web Mercator but only 18.13% in Equal Earth. Africa and Asia are also significantly understated in Web Mercator. Therefore, Equal Earth is more suitable for comparing continent sizes.  

## 3. Mapping change
![Figure 3](figures/Q3_solar_share_change.png)  

**Largest increase: `Palestine (PSE)`**  

|Year|	Solar share|
| :--- | :--- |
|2013|	0.000%|
|2023|	40.0%|
|Change|	+40.0 percentage points|  
  
  
**Focus country: `Comoros`**
|Year|	Solar share|
| :--- | :--- |
|2013|	0.0%|
|2023|	0.0%|
|Change|	0.0 percentage points|    

**Why choose diverging palette instead of sequential?**
A diverging palette is appropriate because the variable represents change. It can have both positive and negative values, with zero representing the midpoint.
However, a sequential palette would show only the magnitude of change instead of clearly distinguishing increase from decrease. A diverging palette communicates both the direction and magnitude of change.


## Bonus: Dorling cartogram
![Figure 4](bonus/fig4_bonus_dorling.svg)  

The cartogram resizes each country's geographical area according to its population, while its color represents its solar electricity share.
A population cartogram changes the size of countries according to their population rather than their geographical area. Countries with larger populations become visually larger, while less populated countries shrink. This allows the map to show both population size and solar energy performance. It also makes densely populated countries more visually prominent than they would appear on a conventional geographical map.  
