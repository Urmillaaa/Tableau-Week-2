"""
Week 2: clean and reshape the UDISE+ tables for Tableau.

Reads the raw tables in raw/, standardises State/UT names, reshapes wide tables
to long format, adds lookup fields and flags, runs validation checks and
writes Tableau-ready CSV files to clean/.

Usage: python scripts/prepare.py raw clean
"""
import sys
from pathlib import Path
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
checks = []          # (check, result, detail)
changes = []         # change log rows

def check(name, ok, detail):
    checks.append({"Check": name, "Result": "Pass" if ok else "Flagged", "Detail": detail})

# ------------------------------------------------------------------ 1. Lookup
# One official spelling per State/UT, plus short code, region, type and tile-map position
LOOKUP = [
    # State, Code, Region, Type, Tile_Col, Tile_Row
    ("Andaman and Nicobar Islands", "AN", "Islands", "UT", 5, 7),
    ("Andhra Pradesh", "AP", "South", "State", 2, 6),
    ("Arunachal Pradesh", "AR", "North-East", "State", 8, 3),
    ("Assam", "AS", "North-East", "State", 6, 4),
    ("Bihar", "BR", "East", "State", 4, 3),
    ("Chandigarh", "CH", "North", "UT", 4, 1),
    ("Chhattisgarh", "CG", "Central", "State", 2, 4),
    ("Dadra and Nagar Haveli and Daman and Diu", "DN", "West", "UT", 0, 4),
    ("Delhi", "DL", "North", "UT", 3, 2),
    ("Goa", "GA", "West", "State", 0, 5),
    ("Gujarat", "GJ", "West", "State", 0, 3),
    ("Haryana", "HR", "North", "State", 2, 2),
    ("Himachal Pradesh", "HP", "North", "State", 3, 1),
    ("Jammu and Kashmir", "JK", "North", "UT", 3, 0),
    ("Jharkhand", "JH", "East", "State", 3, 4),
    ("Karnataka", "KA", "South", "State", 1, 5),
    ("Kerala", "KL", "South", "State", 1, 6),
    ("Ladakh", "LA", "North", "UT", 4, 0),
    ("Lakshadweep", "LD", "Islands", "UT", 0, 7),
    ("Madhya Pradesh", "MP", "Central", "State", 2, 3),
    ("Maharashtra", "MH", "West", "State", 1, 4),
    ("Manipur", "MN", "North-East", "State", 7, 5),
    ("Meghalaya", "ML", "North-East", "State", 5, 5),
    ("Mizoram", "MZ", "North-East", "State", 7, 6),
    ("Nagaland", "NL", "North-East", "State", 7, 4),
    ("Odisha", "OD", "East", "State", 3, 5),
    ("Puducherry", "PY", "South", "UT", 3, 7),
    ("Punjab", "PB", "North", "State", 2, 1),
    ("Rajasthan", "RJ", "North", "State", 1, 2),
    ("Sikkim", "SK", "North-East", "State", 5, 3),
    ("Tamil Nadu", "TN", "South", "State", 2, 7),
    ("Telangana", "TG", "South", "State", 2, 5),
    ("Tripura", "TR", "North-East", "State", 6, 6),
    ("Uttar Pradesh", "UP", "Central", "State", 3, 3),
    ("Uttarakhand", "UK", "Central", "State", 4, 2),
    ("West Bengal", "WB", "East", "State", 4, 4),
]
lookup = pd.DataFrame(LOOKUP, columns=["State", "Code", "Region", "Type", "Tile_Col", "Tile_Row"])
india = pd.DataFrame([("India", "IN", "All-India", "National", None, None)], columns=lookup.columns)
lookup_all = pd.concat([lookup, india], ignore_index=True)
lookup_all["Is_National"] = lookup_all["State"].eq("India")

# Spellings found in the sources that differ from the official one
ALIASES = {
    "Andaman & Nicobar Islands": "Andaman and Nicobar Islands",
    "Jammu & Kashmir": "Jammu and Kashmir",
    "Daman & Diu and Dadra & Nagar Haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "Dadra & Nagar Haveli and Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
}

def load(name, source):
    df = pd.read_csv(RAW / name)
    df.columns = [c.strip() for c in df.columns]
    df = df.rename(columns={df.columns[0]: "State"})
    df["State"] = df["State"].str.strip()
    renamed = df["State"].map(ALIASES)
    for old, new in df.loc[renamed.notna(), "State"].to_frame().assign(new=renamed.dropna()).itertuples(index=False):
        changes.append({"Step": "Standardise names", "Table": source, "Before": old, "After": new})
    df["State"] = renamed.fillna(df["State"])
    unmatched = sorted(set(df["State"]) - set(lookup_all["State"]))
    check(f"{source}: every State/UT matches the lookup", not unmatched,
          f"{len(df)} rows; unmatched: {', '.join(unmatched) if unmatched else 'none'}")
    check(f"{source}: 36 States/UTs plus India, no duplicates",
          len(df) == 37 and df["State"].is_unique, f"{len(df)} rows, {df['State'].nunique()} unique")
    return df

t613 = load("t6_13_dropout_2025_26.csv", "Table 6.13")
t615 = load("t6_15_retention_2025_26.csv", "Table 6.15")
t22 = load("t2_2_schools_teachers_2025_26.csv", "Table 2.2")
t25 = load("t2_5_infrastructure_2025_26.csv", "Table 2.5")
rs = load("rssq1131_dropout_2022_23_to_2024_25.csv", "RS Q1131")
ls = load("lsuq5964_secondary_by_group_2024_25.csv", "LS Q5964")
nat = pd.read_csv(RAW / "t6_14_t6_15_india_2025_26.csv")

# ------------------------------------------------------------------ 2. Missing values
for name, df in [("Table 6.13", t613), ("Table 6.15", t615), ("Table 2.2", t22), ("Table 2.5", t25),
                 ("RS Q1131", rs), ("LS Q5964", ls)]:
    n = int(df.isna().sum().sum())
    check(f"{name}: no blank cells", n == 0, f"{n} blank cells")

# ------------------------------------------------------------------ 3. Dropout: wide -> long
LEVELS = {"Primary": 1, "Upper Primary": 2, "Secondary": 3}
LEVEL_CLASSES = {"Primary": "Classes 1-5", "Upper Primary": "Classes 6-8", "Secondary": "Classes 9-10"}
d25 = t613.melt(id_vars="State", var_name="Column", value_name="Dropout_Rate")
d25["Level"] = d25["Column"].str.rsplit(" ", n=1).str[0]
d25["Gender"] = d25["Column"].str.rsplit(" ", n=1).str[1]
d25["Year"] = "2025-26"
d25["Source"] = "UDISE+ 2025-26, Table 6.13"

dp = rs.melt(id_vars="State", var_name="Column", value_name="Dropout_Rate")
dp["Year"] = dp["Column"].str[:7]
dp["Level"] = dp["Column"].str[8:]
dp["Gender"] = "Total"
dp["Source"] = "Rajya Sabha Q1131 (10 Dec 2025), UDISE+"

drop = pd.concat([d25, dp], ignore_index=True).drop(columns="Column")
drop["Level_Order"] = drop["Level"].map(LEVELS)
drop["Classes"] = drop["Level"].map(LEVEL_CLASSES)
drop["Year_Order"] = drop["Year"].str[:4].astype(int)
check("Dropout: values between 0 and 100", drop["Dropout_Rate"].between(0, 100).all(),
      f"min {drop['Dropout_Rate'].min()}, max {drop['Dropout_Rate'].max()}")

# Cross-check: 2024-25 secondary in RS Q1131 vs LS Q5964 (two separate Parliament answers)
x = rs[["State", "2024-25 Secondary"]].merge(ls[["State", "Overall"]], on="State")
mism = x[(x["2024-25 Secondary"] - x["Overall"]).abs() > 0.05]
check("2024-25 secondary dropout agrees in two Parliament answers", mism.empty,
      f"{len(x) - len(mism)} of {len(x)} rows identical")

# Flags
drop["Flag_Zero"] = drop["Dropout_Rate"].eq(0)
wide = t613.set_index("State")
outside = []
for lvl in LEVELS:
    b, g, tot = wide[f"{lvl} Boys"], wide[f"{lvl} Girls"], wide[f"{lvl} Total"]
    bad = (tot < pd.concat([b, g], axis=1).min(axis=1) - 0.15) | (tot > pd.concat([b, g], axis=1).max(axis=1) + 0.15)
    outside += [(s, lvl) for s in bad[bad].index]
check("Table 6.13: Total lies between Boys and Girls (0.1 rounding allowed)", not outside,
      f"{len(outside)} cases" + (": " + "; ".join(f"{s} {l}" for s, l in outside) if outside else ""))
drop["Flag_Total_Outside_Gender"] = [
    (s, l) in outside and g == "Total" and y == "2025-26"
    for s, l, g, y in zip(drop["State"], drop["Level"], drop["Gender"], drop["Year"])]

zeros = drop[(drop["Year"] == "2025-26") & drop["Flag_Zero"] & ~drop["State"].eq("India") & drop["Gender"].eq("Total")]
check("Exact 0.0 dropout values (2025-26, Total)", False,
      f"{len(zeros)} State/UT-level values are exactly 0.0 "
      f"({(zeros['Level'] == 'Primary').sum()} primary, {(zeros['Level'] == 'Upper Primary').sum()} upper primary)")

# Year-to-year swings in secondary dropout
sec = drop[(drop["Gender"] == "Total") & (drop["Level"] == "Secondary")].pivot(index="State", columns="Year", values="Dropout_Rate")
yrs = ["2022-23", "2023-24", "2024-25", "2025-26"]
sec = sec[yrs]
swing = sec.diff(axis=1).abs().max(axis=1)
big = swing[swing > 10].sort_values(ascending=False)
check("Secondary dropout: year-to-year change of more than 10 points", big.empty,
      f"{len(big)} States/UTs: " + ", ".join(f"{s} ({v:.1f})" for s, v in big.items()))
drop = drop.merge(big.rename("Max_Swing").reset_index(), on="State", how="left")
drop["Flag_Big_Swing"] = drop["Max_Swing"].notna() & drop["Level"].eq("Secondary") & drop["Gender"].eq("Total")
drop = drop.drop(columns="Max_Swing")

# ------------------------------------------------------------------ 4. Retention: wide -> long
STAGES = [("Primary (1 to 5) Total", "Class 5", 1), ("Elementary (1 to 8) Total", "Class 8", 2),
          ("Secondary (1 to 10) Total", "Class 10", 3), ("Higher Secondary (1 to 12) Total", "Class 12", 4)]
ret = t615.melt(id_vars="State", var_name="Column", value_name="Retention_Rate")
m = {c: (lab, o) for c, lab, o in STAGES}
ret["Reached"] = ret["Column"].map(lambda c: m[c][0])
ret["Stage_Order"] = ret["Column"].map(lambda c: m[c][1])
ret["Stage"] = ret["Column"].str.replace(" Total", "", regex=False)
ret = ret.drop(columns="Column")
ret["Children_per_100"] = ret["Retention_Rate"].round(0).astype(int)
ret["Flag_Capped_100"] = ret["Retention_Rate"].ge(100)
ret = ret.sort_values(["State", "Stage_Order"])
ret["Flag_Rises_Later"] = ret.groupby("State")["Retention_Rate"].diff().gt(0)
check("Retention: values between 0 and 100", ret["Retention_Rate"].between(0, 100).all(),
      f"min {ret['Retention_Rate'].min()}, max {ret['Retention_Rate'].max()}")
capped = ret[ret["Flag_Capped_100"]]
check("Retention: values capped at exactly 100.0", capped.empty,
      f"{len(capped)} values in {capped['State'].nunique()} States/UTs")
rises = ret[ret["Flag_Rises_Later"]]
check("Retention: never rises at a later stage", rises.empty,
      f"{len(rises)} cases: " + "; ".join(f"{s} ({r})" for s, r in zip(rises['State'], rises['Reached'])))

# ------------------------------------------------------------------ 5. Social groups (2024-25)
soc = ls.melt(id_vars="State", var_name="Group", value_name="Secondary_Dropout_Rate")
soc["Group"] = soc["Group"].replace({"Overall": "All students", "SC": "Scheduled Castes (SC)",
                                     "ST": "Scheduled Tribes (ST)"})
soc["Year"] = "2024-25"
soc["Flag_Zero"] = soc["Secondary_Dropout_Rate"].eq(0)
check("Social groups: values between 0 and 100", soc["Secondary_Dropout_Rate"].between(0, 100).all(),
      f"{int(soc['Flag_Zero'].sum())} values are exactly 0.0: " + ", ".join(soc.loc[soc['Flag_Zero'], 'State'] + " " + soc.loc[soc['Flag_Zero'], 'Group'].str.extract(r'\((\w+)\)')[0]))

# ------------------------------------------------------------------ 6. State profile (one row per State/UT)
prof = t22.rename(columns={"Pupil Teacher Ratio": "PTR", "Schools with Single Teachers": "Single_Teacher_Schools"})
fac = t25.rename(columns={"Total Schools": "Schools_T25"})
prof = prof.merge(fac, on="State")
check("Table 2.2 and Table 2.5 report the same number of schools", (prof["Schools"] == prof["Schools_T25"]).all(),
      f"{(prof['Schools'] == prof['Schools_T25']).sum()} of {len(prof)} rows match")
FAC = {"Functional Girls' Toilet": "Pct_Girls_Toilet", "Functional Electricity": "Pct_Electricity",
       "Internet Facility": "Pct_Internet",
       "Functional Computer facility for pedagogical purposes": "Pct_Computer",
       "Functional Drinking Water": "Pct_Drinking_Water"}
over = []
for col, new in FAC.items():
    over += list(prof.loc[prof[col] > prof["Schools"], "State"])
    prof[new] = (prof[col] / prof["Schools"] * 100).round(1)
check("Facilities: count never exceeds total schools", not over, f"{len(over)} cases")
prof["Pct_Single_Teacher"] = (prof["Single_Teacher_Schools"] / prof["Schools"] * 100).round(1)
recomputed_ptr = (prof["Enrolments"] / prof["Teachers"]).round(0)
diff = (recomputed_ptr - prof["PTR"]).abs()
check("PTR equals enrolment divided by teachers (rounded)", (diff <= 1).all(),
      f"largest difference {diff.max():.0f}")
prof = prof.drop(columns=["Schools_T25"] + list(FAC))
prof = prof.rename(columns={"Enrolments": "Enrolment"})
# Secondary dropout on the same row, for the story point 6 scatter plot
s25 = t613.set_index("State")
prof["Sec_Dropout_2025_26"] = prof["State"].map(s25["Secondary Total"])
prof["Sec_Dropout_Boys"] = prof["State"].map(s25["Secondary Boys"])
prof["Sec_Dropout_Girls"] = prof["State"].map(s25["Secondary Girls"])
prof["Sec_Dropout_2022_23"] = prof["State"].map(sec["2022-23"])
prof["Flag_Small_Enrolment"] = prof["Enrolment"].lt(100_000)
prof = lookup_all.merge(prof, on="State", how="right")

# ------------------------------------------------------------------ 7. National table
nat_long = nat.melt(id_vars=["Table", "Measure"], var_name="Gender", value_name="Value")
nat_drop = drop[(drop["State"] == "India")][["Year", "Level", "Gender", "Dropout_Rate"]].copy()
nat_drop["Measure"] = "Dropout " + nat_drop["Level"]
nat_drop = nat_drop.rename(columns={"Dropout_Rate": "Value"})
nat_drop["Table"] = nat_drop["Year"].map(lambda y: "6.13" if y == "2025-26" else "RS Q1131")
nat_long["Year"] = "2025-26"
national = pd.concat([nat_long, nat_drop.drop(columns="Level")], ignore_index=True)[["Year", "Measure", "Gender", "Value", "Table"]]

# ------------------------------------------------------------------ 8. Waffle scaffold
waffle = pd.DataFrame({"Cell": range(1, 101)})
waffle["Waffle_Row"] = (waffle["Cell"] - 1) // 10 + 1
waffle["Waffle_Col"] = (waffle["Cell"] - 1) % 10 + 1

# ------------------------------------------------------------------ 9. Attach lookup + write
def with_lookup(df):
    return lookup_all[["State", "Code", "Region", "Type", "Is_National"]].merge(df, on="State", how="right")

drop = with_lookup(drop)[["State", "Code", "Region", "Type", "Is_National", "Year", "Year_Order", "Level",
                         "Level_Order", "Classes", "Gender", "Dropout_Rate", "Flag_Zero",
                         "Flag_Total_Outside_Gender", "Flag_Big_Swing", "Source"]]
drop = drop.sort_values(["Is_National", "State", "Year_Order", "Level_Order", "Gender"], ascending=[False, True, True, True, True])
ret = with_lookup(ret)[["State", "Code", "Region", "Type", "Is_National", "Stage", "Reached", "Stage_Order",
                       "Retention_Rate", "Children_per_100", "Flag_Capped_100", "Flag_Rises_Later"]]
soc = with_lookup(soc)[["State", "Code", "Region", "Type", "Is_National", "Year", "Group",
                       "Secondary_Dropout_Rate", "Flag_Zero"]]

drop.to_csv(OUT / "dropout_long.csv", index=False)
ret.to_csv(OUT / "retention_long.csv", index=False)
soc.to_csv(OUT / "social_groups_2024_25.csv", index=False)
prof.to_csv(OUT / "state_profile_2025_26.csv", index=False)
national.to_csv(OUT / "national_2025_26.csv", index=False)
waffle.to_csv(OUT / "waffle_scaffold.csv", index=False)
lookup_all.to_csv(OUT / "state_lookup.csv", index=False)
pd.DataFrame(checks).to_csv(OUT / "validation_checks.csv", index=False)
pd.DataFrame(changes).drop_duplicates().to_csv(OUT / "name_changes.csv", index=False)

print("ROWS", {k: len(v) for k, v in [("dropout", drop), ("retention", ret), ("social", soc),
                                      ("profile", prof), ("national", national), ("waffle", waffle)]})
for c in checks:
    print(f"[{c['Result']}] {c['Check']} -> {c['Detail']}")
print(pd.DataFrame(changes).drop_duplicates().to_string())
