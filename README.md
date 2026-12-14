# The Class 9 Cliff: Data Preparation and Dashboard Framework (Tableau, Week 2)

This is Week 2 of my Tableau Data Storytelling internship. My project tells the story of school dropout in India using UDISE+, the Ministry of Education's official school data. In Week 1 I chose the dataset and planned a six-part story. This week I cleaned and reshaped the data so it is ready for Tableau, and designed the layout of my two dashboards and the story.

**Report:** [`report/Week 2 - Data Preparation and Dashboard Framework - Urmila Sirokha.pdf`](report/Week%202%20-%20Data%20Preparation%20and%20Dashboard%20Framework%20-%20Urmila%20Sirokha.pdf) (also as `.docx`)
**Tableau-ready workbook:** [`excel/UDISE 2025-26 Tableau Data.xlsx`](excel/UDISE%202025-26%20Tableau%20Data.xlsx)

## The story in one line

India keeps almost every child in school up to Class 8, but dropout jumps to 9.5% in Classes 9 and 10, and only about 52 of every 100 children who start Class 1 reach Class 12.

## Source data

| Source | What it contains | Raw size |
|---|---|---|
| UDISE+ 2025-26, Table 6.13 | Dropout rate by level and gender, by State/UT | 37 x 10 |
| UDISE+ 2025-26, Table 6.15 | Retention to Class 5, 8, 10 and 12 | 37 x 5 |
| UDISE+ 2025-26, Tables 6.14 and 6.15 (India) | Transition and retention by gender | 7 x 5 |
| UDISE+ 2025-26, Table 2.2 | Schools, enrolment, teachers, pupil-teacher ratio | 37 x 6 |
| UDISE+ 2025-26, Table 2.5 | Schools with girls' toilets, electricity, internet, computers, drinking water | 37 x 7 |
| Rajya Sabha Q1131 (10 Dec 2025) | Dropout by level, 2022-23 to 2024-25 | 37 x 10 |
| Lok Sabha Q5964 (30 Mar 2026) | Secondary dropout for all students, girls, SC and ST, 2024-25 | 37 x 5 |

All 2025-26 figures are from the **Existing Structure** report (Classes 1-5, 6-8, 9-10), released by the Ministry of Education on 7 July 2026. The raw tables in `data/raw/` are copied from the published PDFs and never edited.

## What I did

1. **Standardised names.** The sources spell three State/UT names differently (for example "Jammu & Kashmir" and "Jammu and Kashmir"). One lookup table fixes 15 names across 5 tables.
2. **Checked the data.** 30 checks: 26 passed and 4 flagged values to read with care.
3. **Reshaped wide tables to long format**, so Tableau has one value column that can be filtered by level, gender and year.
4. **Added fields** for region, short code, sort order, tile-map position, facility percentages and data-quality flags.
5. **Built one Excel workbook** with 7 data sheets that Tableau can connect to, plus a data dictionary and the check results.

### Validation highlights

| Check | Result |
|---|---|
| 36 States/UTs + India in every table, no duplicates, every name matched | Passed |
| No blank cells | Passed |
| Total lies between Boys and Girls | Passed, 0 exceptions |
| 2024-25 secondary dropout identical in two Parliament answers | Passed, 37 of 37 rows |
| Pupil-teacher ratio equals enrolment / teachers | Passed |
| Dropout values of exactly 0.0 | Flagged: 19 values |
| Retention capped at 100.0 | Flagged: 17 values in 10 States/UTs |
| Retention that rises at a later class | Flagged: 7 cases |
| Secondary dropout moving more than 10 points in a year | Flagged: Bihar, West Bengal, Jharkhand, Meghalaya |

Flagged values are official, so I kept them and marked them with `Flag_` columns instead of changing them. The dashboards will show them in grey with a note.

![Large year-to-year swings](images/big_swings.png)

## Tableau data model

![Data flow](images/data_flow.png)

| Sheet | Rows | One row per |
|---|---|---|
| Dropout | 666 | State/UT x year x level x gender |
| Retention | 148 | State/UT x class reached |
| Social_Groups | 148 | State/UT x group (2024-25) |
| State_Profile | 37 | State/UT (schools, teachers, facilities, secondary dropout) |
| National | 39 | All-India indicator |
| Waffle | 100 | Cell in the 10 x 10 waffle chart |
| State_Lookup | 37 | State/UT (name, code, region, type, tile position) |

## Dashboard framework

**Dashboard 1: National picture**

![Dashboard 1 framework](images/sketch_dashboard1.png)

**Dashboard 2: State explorer**

![Dashboard 2 framework](images/sketch_dashboard2.png)

**Story: six story points**

![Story framework](images/sketch_story.png)

## Run it yourself

```bash
pip install -r requirements.txt
python scripts/prepare.py data/raw data/clean
python scripts/build_workbook.py data/clean "excel/UDISE 2025-26 Tableau Data.xlsx" data/raw
python scripts/sketches.py images data/clean
```

`prepare.py` cleans and reshapes the raw tables and prints every check. `build_workbook.py` builds the Excel workbook (facility percentages are Excel formulas). `sketches.py` draws the layout sketches and charts.

## Files

| Path | What it is |
|---|---|
| `report/` | Week 2 report (Word and PDF) |
| `excel/UDISE 2025-26 Tableau Data.xlsx` | Cleaned workbook for Tableau, with Data_Dictionary, Checks and Name_Changes sheets |
| `data/raw/` | Source tables as published |
| `data/clean/` | Cleaned CSV files and `validation_checks.csv` |
| `scripts/` | Python scripts for cleaning, the workbook and the sketches |
| `images/` | Dashboard sketches, data flow diagram and the swings chart |

## Sources

- UDISE+ 2025-26 report, Existing Structure, Ministry of Education ([copy hosted by educationforallinindia.com](https://educationforallinindia.com/wp-content/uploads/2026/07/UDISE-Existing-Structure-2025-26.pdf)); portal: [udiseplus.gov.in](https://udiseplus.gov.in/)
- [Rajya Sabha Unstarred Question 1131, 10 December 2025](https://www.education.gov.in/sites/upload_files/mhrd/files/parliament_annexure_en/RSSQ_1131_en.pdf)
- [Lok Sabha Unstarred Question 5964, 30 March 2026](https://www.education.gov.in/sites/upload_files/mhrd/files/parliament_annexure_en/LSUQ_5964.pdf)
- [Arun C Mehta, Dropout, Transition and Retention Rates across India, 2025-26](https://educationforallinindia.com/?p=25589) (used to cross-check Table 6.13)

## Tools

Python (pandas, openpyxl, matplotlib), Excel, Tableau

---
Urmila Sirokha
