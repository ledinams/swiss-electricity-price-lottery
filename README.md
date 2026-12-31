# The Electricity Price Lottery

**Why do Swiss households pay very different prices for the same electricity, and did the energy crisis change the rules?**

Project of the module *Data Analytics* (w.BA.XX.3DA-WIN.XX), ZHAW School of Management and Law, autumn semester 2026.

Group 25: Amsal Ledinic, Eric Nobel, Umut Yüce

Repository: https://github.com/ledinams/swiss-electricity-price-lottery

---

## Research question

> Which structural factors explain the differences in household electricity prices between Swiss municipalities, and did their influence change between 2021 (before the energy crisis), 2024 (peak of the crisis) and 2027 (after the crisis)?

All prices refer to the standard household of the Federal Electricity Commission ElCom (category H4: 4,500 kWh per year, total price in Rp./kWh).

## Main results

| | Finding | Notebook |
|:--|:--|:--|
| 1 | In 2027 a standard household pays between CHF 475 (Ferrera GR) and CHF 2,065 (Kestenholz SO) per year for the same amount of electricity. | 4 |
| 2 | 95% to 97% of the price variance between the municipalities lies between the **grid operators**. The price is set by the operator, not by the municipality. At a border between two different operators the mean price difference is ten times as large as at a border within the area of one operator (3.45 vs. 0.35 Rp./kWh). | 4, 5 |
| 3 | **Structural twins** (188 pairs of neighbouring municipalities with the same structure but different operators) differ by 3.57 Rp./kWh on average. This is as much as between all neighbours with different operators. | 4 |
| 4 | The crisis **reversed** several relationships. Operators in mountain regions and larger operators were more expensive in 2021 and are cheaper since 2024. | 5 |
| 5 | **Hydropower** is the strongest structural factor. Its price advantage became about 2.6 times as large in the crisis and stayed at this level. | 5, 6 |
| 6 | All structural factors together explain only about **15%** of the price differences between the grid operators, in each of the three years. | 6 |
| 7 | A random forest for the municipalities reached an R-squared of 0.79. A grouped cross-validation showed that it had only learned to recognise the grid operators (data leakage). With unknown operators the R-squared was negative. | 6 |
| 8 | A k-means clustering finds three stable 'paths through the crisis': *shielded*, *hit and recovered*, *hit and still expensive*. The gap between the cheapest and the most expensive group grew from 1.8 Rp./kWh (2021) to 7.9 Rp./kWh (2027). | 7 |

## Data sources

All data were collected by ourselves through public web APIs (notebook 1). No ready-made data sets were downloaded.

| Source | Content | Access |
|:--|:--|:--|
| ElCom, Federal Electricity Commission | electricity tariffs of all grid operators per municipality, 2011 to 2027; official Swiss median | SPARQL endpoint `https://lindas.admin.ch/query` |
| swisstopo, Federal Office of Topography | municipalities 2026: area, population, coordinates, boundaries | SPARQL endpoint `https://geo.ld.admin.ch/query` |
| SFOE, Swiss Federal Office of Energy | statistics of the hydropower plants (location, expected production) | SPARQL endpoint `https://geo.ld.admin.ch/query` |
| FSO, Federal Statistical Office | spatial typologies of the municipalities; correspondence tables of all municipality mergers | REST API `https://www.agvchapp.bfs.admin.ch/api/communes` |

The data are open government data of the Swiss Confederation. Date of the data collection: 2 December 2026.

## Project structure

```
swiss-electricity-price-lottery/
├── notebooks/
│   ├── 01_data_collection.ipynb            data collection with Web APIs (SPARQL, REST)
│   ├── 02_data_preparation.ipynb           cleaning, harmonisation, integration of four sources, SQLite
│   ├── 03_database_postgresql.ipynb        PostgreSQL: keys, joins, aggregations, window functions, view
│   ├── 04_exploratory_data_analysis.ipynb  non-graphical and graphical EDA, maps, neighbours, structural twins
│   ├── 05_statistical_tests.ipynb          correlation analysis, ANOVA, chi-squared tests
│   ├── 06_regression_models.ipynb          linear regression, regression tree, random forest, benchmark
│   ├── 07_clustering.ipynb                 k-means clustering with stability checks, cluster map
│   └── project_functions.py                functions used in several notebooks (maps, formatting)
├── data/
│   ├── raw/                                data exactly as returned by the APIs (CSV)
│   └── processed/                          SQLite database, analysis tables (CSV), boundaries (GeoJSON)
├── figures/                                all figures of the notebooks (PNG) and the interactive map (HTML)
├── tools/run_notebook.py                   executes a notebook from the command line
├── run_data_collection.command             runs notebook 1 (double-click on macOS)
├── run_analysis.command                    runs notebooks 2 to 7 (double-click on macOS)
├── docker-compose.yml                      PostgreSQL database for notebook 3
└── requirements.txt                        Python libraries
```

## How to run the project

1. Install the libraries: `pip install -r requirements.txt`
2. Run the notebooks **in the order of their numbers**. Each notebook uses the results of the previous ones.
   - Notebook 1 collects the data from the web (about 3 minutes). The files in `data/raw` serve as a cache: if they exist, the data are not downloaded again (set `REFRESH = True` in the notebook to collect them again).
   - Notebook 3 needs a running PostgreSQL database: `docker compose up -d` (user `pgadmin`, password `geheim`, port 5432, as in the course repository).
3. Alternatively, on macOS: double-click `run_data_collection.command` and then `run_analysis.command`.

The database `data/processed/electricity_prices.db` contains six tables (`municipality`, `operator`, `tariff_observation`, `tariff`, `hydropower_plant`, `swiss_median`) and the view `v_operator_year` (one row per grid operator and year).

## Where the project requirements are fulfilled

**Minimum requirements**

| | Requirement | Where |
|:--|:--|:--|
| 1 | Data collection with web scraping or a Web API | Notebook 1: two SPARQL endpoints and one REST API, 41 web requests |
| 2 | Data preparation and integration of at least two sources | Notebook 2, sections 2 to 8: three documented cleaning rules, all municipality numbers translated to the state of 1 January 2026, joins on the municipality number and a spatial join (point in polygon). A record-flow table documents all rows lost and gained. |
| 3 | Storage in SQLite and SQL queries from Python | Notebook 2, section 9 (tables, view, three queries) |
| 4 | Exploratory data analysis, non-graphical and graphical | Notebook 4, sections 2 and 3 |
| 5 | Modelling with a question beyond a standard prediction task | Notebook 6: one regression model per year (2021, 2024, 2027) with identical variables; test of the change with interaction terms |
| 6 | Model evaluation with suitable measures of fit | Notebook 6: R-squared and RMSE on test data, 5-fold and grouped cross-validation, residual analysis, Breusch-Pagan test with robust standard errors |
| 7 | Correct interpretation of the results | Interpretation after every analysis step in notebooks 2 to 7 |
| 8 | Documentation of the use of AI | Final presentation (chapter 'Reflection on the use of AI') and `docs/AI_usage_log.md` in the submitted materials |
| 9 | Material available on Moodle | `materials_group_25.zip` |

**Additional points**

| Requirement | Where |
|:--|:--|
| Creativity | Two units of analysis (municipalities and grid operators), neighbours at municipal borders, structural twins, data-leakage check, benchmark map |
| PostgreSQL with joins and aggregations | Notebook 3: primary and foreign keys, joins, quantiles, window functions, common table expressions, view |
| Geographical data | Notebook 2 (spatial join), notebook 4 (static and interactive maps, neighbouring municipalities, spatial autocorrelation), notebooks 6 and 7 (benchmark map, cluster map) |
| Chi-squared test, ANOVA, correlation (with p-values) | Notebook 5, sections 3 to 5 (with Spearman, Levene, Kruskal-Wallis and Tukey tests and Cramér's V) |
| k-means clustering | Notebook 7 (elbow method, silhouette score, stability checks) |
| Code on a public GitHub repository | https://github.com/ledinams/swiss-electricity-price-lottery |

## Limitations

- The prices are tariffs for a standardised household, not the bills of real households.
- If several operators supply one municipality, their tariffs are averaged without weights.
- The models describe relationships, not causes. Important variables are not publicly available, above all the purchasing strategy of the operators and the ownership of the power plants.
- The hydropower variable measures the production located in a supply area, not the production owned by the grid operator.
- The tariffs of 2027 are the tariffs published by ElCom in autumn 2026.

## Use of AI

This project was developed with the support of the AI assistant Claude (Anthropic). The final presentation and the file `docs/AI_usage_log.md` (part of the materials submitted on Moodle) document what the AI was used for, its advantages and disadvantages, and the cases in which the AI was wrong.
