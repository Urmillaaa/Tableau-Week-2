"""Builds the Tableau-ready Excel workbook from the cleaned CSV files.
Data sheets keep one header row and no merged cells, so Tableau reads them as tables."""
import sys
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

CLEAN, OUT = Path(sys.argv[1]), Path(sys.argv[2])
HEAD = PatternFill("solid", fgColor="1F3864")
HFONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
BODY = Font(name="Arial", size=10)
NOTE = Font(name="Arial", size=10, italic=True, color="595959")
TITLE = Font(name="Arial", size=14, bold=True, color="1F3864")
thin = Side(style="thin", color="D9D9D9")

wb = Workbook()
wb.remove(wb.active)

def write_table(name, df, widths=None, formats=None):
    ws = wb.create_sheet(name)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False):
        ws.append([None if (isinstance(v, float) and pd.isna(v)) else (v.item() if hasattr(v, "item") else v) for v in row])
    for c in ws[1]:
        c.fill, c.font = HEAD, HFONT
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.font = BODY
    for i, col in enumerate(df.columns, 1):
        w = (widths or {}).get(col, max(10, min(40, len(col) + 2, int(pd.Series(df[col]).astype(str).str.len().fillna(8).max()) + 2)))
        ws.column_dimensions[get_column_letter(i)].width = w
        if formats and col in formats:
            for cell in ws.iter_rows(min_row=2, min_col=i, max_col=i):
                cell[0].number_format = formats[col]
    ws.freeze_panes = "B2"
    ws.row_dimensions[1].height = 30
    return ws

drop = pd.read_csv(CLEAN / "dropout_long.csv")
ret = pd.read_csv(CLEAN / "retention_long.csv")
soc = pd.read_csv(CLEAN / "social_groups_2024_25.csv")
prof = pd.read_csv(CLEAN / "state_profile_2025_26.csv")
nat = pd.read_csv(CLEAN / "national_2025_26.csv")
waffle = pd.read_csv(CLEAN / "waffle_scaffold.csv")
lookup = pd.read_csv(CLEAN / "state_lookup.csv")
checks = pd.read_csv(CLEAN / "validation_checks.csv")
names = pd.read_csv(CLEAN / "name_changes.csv")
raw25 = pd.read_csv(Path(sys.argv[3]) / "t2_5_infrastructure_2025_26.csv")

write_table("Dropout", drop, formats={"Dropout_Rate": "0.0"})
write_table("Retention", ret, formats={"Retention_Rate": "0.0"})
write_table("Social_Groups", soc, formats={"Secondary_Dropout_Rate": "0.0"})

# State profile: keep the facility counts and compute the percentages with formulas
raw25 = raw25.rename(columns={"State/UT": "State"})
alias = {"Andaman & Nicobar Islands": "Andaman and Nicobar Islands", "Jammu & Kashmir": "Jammu and Kashmir",
         "Daman & Diu and Dadra & Nagar Haveli": "Dadra and Nagar Haveli and Daman and Diu"}
raw25["State"] = raw25["State"].replace(alias)
counts = raw25.rename(columns={"Functional Girls' Toilet": "Girls_Toilet_Schools",
                               "Functional Electricity": "Electricity_Schools",
                               "Internet Facility": "Internet_Schools",
                               "Functional Computer facility for pedagogical purposes": "Computer_Schools",
                               "Functional Drinking Water": "Drinking_Water_Schools"}).drop(columns="Total Schools")
base_cols = ["State", "Code", "Region", "Type", "Is_National", "Tile_Col", "Tile_Row", "Schools", "Enrolment",
             "Teachers", "PTR", "Single_Teacher_Schools"]
p = prof[base_cols + ["Sec_Dropout_2025_26", "Sec_Dropout_Boys", "Sec_Dropout_Girls", "Sec_Dropout_2022_23",
                      "Flag_Small_Enrolment"]].merge(counts, on="State")
cnt_cols = ["Girls_Toilet_Schools", "Electricity_Schools", "Internet_Schools", "Computer_Schools", "Drinking_Water_Schools"]
pct_cols = ["Pct_Girls_Toilet", "Pct_Electricity", "Pct_Internet", "Pct_Computer", "Pct_Drinking_Water", "Pct_Single_Teacher"]
order = base_cols + cnt_cols + pct_cols + ["Sec_Dropout_2025_26", "Sec_Dropout_Boys", "Sec_Dropout_Girls",
                                          "Sec_Dropout_2022_23", "Flag_Small_Enrolment"]
for c in pct_cols:
    p[c] = None
p = p[order]
ws = write_table("State_Profile", p, formats={c: "#,##0" for c in ["Schools", "Enrolment", "Teachers",
                                                                     "Single_Teacher_Schools"] + cnt_cols})
col = {name: get_column_letter(i + 1) for i, name in enumerate(order)}
pairs = list(zip(pct_cols, cnt_cols + ["Single_Teacher_Schools"]))
for r in range(2, len(p) + 2):
    for pct, cnt in pairs:
        cell = ws[f"{col[pct]}{r}"]
        cell.value = f"=ROUND({col[cnt]}{r}/{col['Schools']}{r}*100,1)"
        cell.number_format = "0.0"
        cell.font = BODY

write_table("National", nat, formats={"Value": "0.0"})
write_table("Waffle", waffle)
write_table("State_Lookup", lookup)

# ---------------- documentation sheets ----------------
ws = wb.create_sheet("About", 0)
rows = [
    ("UDISE+ dropout data, prepared for Tableau", TITLE),
    ("Week 2 of the Tableau Data Storytelling internship: The Class 9 Cliff. Prepared by Urmila Sirokha, December 2026.", NOTE),
    ("", BODY),
    ("Data sheets (connect these in Tableau)", Font(name="Arial", bold=True, size=11, color="1F3864")),
    ("Dropout: dropout rate by State/UT, year (2022-23 to 2025-26), level and gender. Long format, 666 rows.", BODY),
    ("Retention: share of children who start Class 1 and are still in school at Class 5, 8, 10 and 12 (2025-26). 148 rows.", BODY),
    ("Social_Groups: secondary dropout for all students, girls, SC and ST (2024-25). 148 rows.", BODY),
    ("State_Profile: one row per State/UT with schools, teachers, facilities (percentages are formulas) and secondary dropout. 37 rows.", BODY),
    ("National: all-India dropout, transition and retention figures. 39 rows.", BODY),
    ("Waffle: 100 numbered cells used to draw the 10 x 10 waffle chart. 100 rows.", BODY),
    ("State_Lookup: one official name per State/UT with short code, region, type and tile-map position. 37 rows.", BODY),
    ("", BODY),
    ("Documentation sheets", Font(name="Arial", bold=True, size=11, color="1F3864")),
    ("Data_Dictionary, Checks (validation results), Name_Changes (spellings that were standardised).", BODY),
    ("", BODY),
    ("Sources", Font(name="Arial", bold=True, size=11, color="1F3864")),
    ("UDISE+ 2025-26, Existing Structure report, Ministry of Education (released 7 July 2026): Tables 2.2, 2.5, 6.13, 6.14, 6.15.", BODY),
    ("Rajya Sabha Unstarred Question 1131, answered 10 December 2025: State/UT dropout rates 2022-23 to 2024-25 (UDISE+).", BODY),
    ("Lok Sabha Unstarred Question 5964, answered 30 March 2026: secondary dropout for girls, SC and ST, 2024-25 (UDISE+).", BODY),
    ("", BODY),
    ("Notes", Font(name="Arial", bold=True, size=11, color="1F3864")),
    ("All rates are percentages (9.5 means 9.5%). The India row is kept and marked Is_National = TRUE; filter it out of maps and rankings.", BODY),
    ("Flag_ columns mark values to read with care (exact zeros, capped 100.0 retention, large year-to-year swings). No values were changed.", BODY),
    ("Data from 2022-23 onwards uses student-level records and is not comparable with earlier years, so the series starts in 2022-23.", BODY),
]
for i, (text, font) in enumerate(rows, 1):
    c = ws.cell(row=i, column=1, value=text)
    c.font = font
ws.column_dimensions["A"].width = 130

dd = [
    ("Dropout", "State", "Text", "Official State/UT name, or India", "Maharashtra"),
    ("Dropout", "Code", "Text", "Two-letter short code used for labels and the tile map", "MH"),
    ("Dropout", "Region", "Text", "North, Central, East, West, South, North-East, Islands (Zonal Council groups)", "West"),
    ("Dropout", "Type", "Text", "State, UT or National", "State"),
    ("Dropout", "Is_National", "Boolean", "TRUE for the India row", "FALSE"),
    ("Dropout", "Year", "Text", "Academic year", "2025-26"),
    ("Dropout", "Year_Order", "Whole number", "First calendar year, for sorting", "2025"),
    ("Dropout", "Level", "Text", "Primary, Upper Primary or Secondary", "Secondary"),
    ("Dropout", "Level_Order", "Whole number", "1, 2, 3 for sorting", "3"),
    ("Dropout", "Classes", "Text", "Classes in the level", "Classes 9-10"),
    ("Dropout", "Gender", "Text", "Boys, Girls or Total (only Total before 2025-26)", "Girls"),
    ("Dropout", "Dropout_Rate", "Decimal (%)", "Share of students who left school during the year", "8.0"),
    ("Dropout", "Flag_Zero", "Boolean", "Value is exactly 0.0", "FALSE"),
    ("Dropout", "Flag_Total_Outside_Gender", "Boolean", "Total is not between Boys and Girls (none found)", "FALSE"),
    ("Dropout", "Flag_Big_Swing", "Boolean", "Secondary rate moved by more than 10 points in a year", "FALSE"),
    ("Dropout", "Source", "Text", "Where the value came from", "UDISE+ 2025-26, Table 6.13"),
    ("Retention", "Stage / Reached / Stage_Order", "Text / Text / Number", "Level of the cohort, class reached, and sort order", "Secondary (1 to 10) / Class 10 / 3"),
    ("Retention", "Retention_Rate", "Decimal (%)", "Share of children who start Class 1 and are still in school at that class", "69.8"),
    ("Retention", "Children_per_100", "Whole number", "Retention rounded, for the waffle chart", "70"),
    ("Retention", "Flag_Capped_100 / Flag_Rises_Later", "Boolean", "Value is exactly 100.0 / value is higher than the stage before", "FALSE"),
    ("Social_Groups", "Group", "Text", "All students, Girls, Scheduled Castes (SC), Scheduled Tribes (ST)", "Scheduled Tribes (ST)"),
    ("Social_Groups", "Secondary_Dropout_Rate", "Decimal (%)", "Secondary dropout for the group, 2024-25", "18.4"),
    ("State_Profile", "Schools / Enrolment / Teachers", "Whole number", "Totals from Table 2.2", "108,139 / 21,632,669 / 750,272"),
    ("State_Profile", "PTR", "Whole number", "Pupil-teacher ratio (enrolment per teacher)", "29"),
    ("State_Profile", "..._Schools", "Whole number", "Schools with the facility (Table 2.5)", "84,284"),
    ("State_Profile", "Pct_...", "Decimal (%)", "Facility count divided by schools x 100 (Excel formula)", "77.9"),
    ("State_Profile", "Sec_Dropout_...", "Decimal (%)", "Secondary dropout copied onto the state row, for the scatter plot", "9.0"),
    ("State_Profile", "Flag_Small_Enrolment", "Boolean", "Fewer than 100,000 students: rates can jump on small numbers", "FALSE"),
    ("State_Profile", "Tile_Col / Tile_Row", "Whole number", "Grid position for an optional tile map", "1 / 4"),
    ("National", "Measure / Gender / Value", "Text / Text / Decimal", "All-India indicator, gender and value", "Retention to Class 12 / Girls / 55.0"),
    ("Waffle", "Cell / Waffle_Row / Waffle_Col", "Whole number", "Cell number 1-100 and its grid position", "52 / 6 / 2"),
]
write_table("Data_Dictionary", pd.DataFrame(dd, columns=["Sheet", "Field", "Type", "Meaning", "Example"]),
            widths={"Sheet": 16, "Field": 34, "Type": 20, "Meaning": 70, "Example": 34})
write_table("Checks", checks, widths={"Check": 60, "Result": 10, "Detail": 100})
write_table("Name_Changes", names, widths={"Step": 20, "Table": 14, "Before": 42, "After": 44})

wb.save(OUT)
print("saved", OUT)
