#!/usr/bin/env python3
"""
Build the completed Excel workbook for Krisha Parikh's
TMU TRSM Financial Analytics Challenge (Excel part).

Source : /home/hatch/workspace/user/files/Financial_Analytics_Challenge_v1.xlsx
Output : Krisha_Financial_Analytics_Challenge_Completed.xlsx  (same folder as this script)
         The template is never overwritten.

What is built (Parts A, B, C of the challenge outline):
  A. AI Job Market - formatting, Job Market Analyze lookups (AVERAGEIFS,
     INDEX/MATCH, IF, Data Validation), three real pivot tables + pivot
     charts on 'Job Market Pivot Chart', formula summaries, Dashboards sheet.
  B. NVIDIA - Daily Return via a structured table reference, summary
     statistics with formulas only, portfolio scenario table extended to
     10%-100% in steps of 10% (template's 25%/75% rows kept).
  C. Bond pricing - coupon frequency (Data Validation from Frequency Sheet,
     semi-annual assumed), calculations referencing inputs, cash-flow
     schedule, true 2-input Excel Data Table + a direct-formula check table.

Verified against the analysis results in ./results/ (q01..q12 CSVs).

NOTES ON TOOL LIMITS (all verified by testing with LibreOffice 24.2):
  * XLOOKUP does not calculate in LibreOffice 24.2 (#NAME?), so lookups use
    INDEX/MATCH, which returns the identical value in Excel and LibreOffice.
    STDEV.S / VAR.S likewise need their stored `_xlfn.` prefix to calculate
    in LibreOffice; the prefixed form is exactly how Excel stores them.
  * The direct [@column] structured-reference form returns #N/A in
    LibreOffice 24.2, so Daily Return uses INDEX(Table[Column],ROW()-n),
    a structured reference to the same table column that calculates in
    both Excel and LibreOffice.
  * openpyxl cannot create Excel slicers; Data Validation dropdowns are
    used instead (see the report).
  * LibreOffice does not calculate Excel Data Tables, so the sensitivity
    grid keeps the true {=TABLE()} dataTable formula (calculates in Excel)
    and a labelled check table with direct PV formulas sits below it.
  * Real pivot tables are built with openpyxl.pivot and refreshOnLoad;
    LibreOffice renders them (verified on a prototype and on this file).
"""

import os
from copy import copy

import openpyxl
from openpyxl.chart import BarChart, LineChart, ScatterChart, Reference, Series
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import SeriesLabel
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.formula import DataTableFormula
from openpyxl.pivot.cache import (CacheDefinition, CacheField, CacheSource,
                                  WorksheetSource, SharedItems)
from openpyxl.pivot.record import Record, RecordList
from openpyxl.pivot.fields import Text, Number, Index, Missing
from openpyxl.pivot.table import (TableDefinition, Location, PivotField,
                                  FieldItem, RowColField, RowColItem,
                                  DataField, PivotTableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = "/home/hatch/workspace/user/files/Financial_Analytics_Challenge_v1.xlsx"
OUT = os.path.join(HERE, "Krisha_Financial_Analytics_Challenge_Completed.xlsx")

AI = "'AI Job Market Trends 2026'"
AI_SHEET = "AI Job Market Trends 2026"
REF_SHEET = "True Average Salary per Role"
JA = "Job Market Analyze"
PIV = "Job Market Pivot Chart"
NV = "NVIDIA Corporation"
CF = "Cash Flow"
FREQ = "Frequency Sheet"
DASH = "Dashboards"

AI_LAST = 10346          # last data row on the AI sheet (10,345 postings)
NV_LAST = 5997           # last data row on the NVIDIA sheet (5,996 trading days)

TITLES_ALPHA = ["AI Engineer", "Business Analyst", "Data Analyst",
                "Data Engineer", "Data Scientist",
                "Machine Learning Engineer"]
LEVELS = ["Entry", "Mid", "Senior"]

HDR_FILL = PatternFill("solid", fgColor="1F4E79")
HDR_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F4E79")
SECTION_FILL = PatternFill("solid", fgColor="D9E2F3")
SECTION_FONT = Font(name="Calibri", size=11, bold=True, color="1F4E79")
NOTE_FONT = Font(name="Calibri", size=10, italic=True, color="595959")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BOX_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

MONEY = '"$"#,##0'
MONEY2 = '"$"#,##0.00'
PCT = '0.00%'
PCT0 = '0%'
NUM2 = '#,##0.00'
INT = '#,##0'


def style_header_row(ws, row, cols, fill=HDR_FILL, font=HDR_FONT):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center",
                                   wrap_text=True)


def section_title(ws, cell_ref, text):
    c = ws[cell_ref]
    c.value = text
    c.font = SECTION_FONT
    c.fill = SECTION_FILL
    return c


def note(ws, cell_ref, text, width=None):
    c = ws[cell_ref]
    c.value = text
    c.font = NOTE_FONT
    c.alignment = Alignment(wrap_text=True, vertical="top")
    return c


wb = openpyxl.load_workbook(TEMPLATE)
wb.properties.title = "Financial Analytics Challenge (Completed)"
wb.properties.creator = "Krisha Parikh"
wb.calculation.fullCalcOnLoad = True

# --------------------------------------------------------------------------
# PART A - AI Job Market data sheet: formatting, freeze panes, filter
# --------------------------------------------------------------------------
ai = wb[AI_SHEET]
style_header_row(ai, 1, 18)
ai.freeze_panes = "A2"
ai.auto_filter.ref = f"A1:R{AI_LAST}"
ai.print_title_rows = "1:1"
ai.sheet_properties.pageSetUpPr.fitToPage = True
ai.page_setup.orientation = "landscape"
ai.page_setup.fitToWidth = 1
ai.page_setup.fitToHeight = 0
for r in range(2, AI_LAST + 1):
    ai.cell(row=r, column=14).number_format = MONEY   # salary col N

# --------------------------------------------------------------------------
# True Average Salary per Role: formatting + note
# --------------------------------------------------------------------------
ref = wb[REF_SHEET]
style_header_row(ref, 1, 4)
for r in range(2, 8):
    for c in range(2, 5):
        ref.cell(row=r, column=c).number_format = MONEY
ref.column_dimensions["A"].width = 28
for col in "BCD":
    ref.column_dimensions[col].width = 16
ref.freeze_panes = "A2"
note(ref, "A9",
     "Reference figures supplied with the challenge. They are compared "
     "against the dataset averages on 'Job Market Analyze'. The comparison "
     "shows the reference sheet does not match the dataset: in 13 of 18 "
     "combinations the reference figure is higher, and in 16 of 18 the two "
     "differ by more than 5%.")
ref.merge_cells("A9:D11")
ref["A9"].alignment = Alignment(wrap_text=True, vertical="top")

# --------------------------------------------------------------------------
# PART A - Job Market Analyze
# --------------------------------------------------------------------------
ja = wb[JA]
ja.sheet_properties.pageSetUpPr.fitToPage = True
ja.page_setup.orientation = "landscape"
ja.page_setup.fitToWidth = 1
ja["A1"] = "Job Market Analyze - Average Salary Lookup"
ja["A1"].font = TITLE_FONT
ja.merge_cells("A1:G1")

# dropdowns (template labels in A2/A3 and C2 are kept)
ja["B2"] = "AI Engineer"
ja["B2"].fill = INPUT_FILL
ja["B2"].border = BOX_BORDER
dv_titles = DataValidation(type="list",
                           formula1=f"='{REF_SHEET}'!$A$2:$A$7",
                           allow_blank=False)
dv_titles.prompt = "Choose a job title."
dv_titles.promptTitle = "Job Type"
dv_titles.error = "Please choose a job title from the list."
ja.add_data_validation(dv_titles)
dv_titles.add("B2")

ja["B3"] = "Senior"
ja["B3"].fill = INPUT_FILL
ja["B3"].border = BOX_BORDER
dv_levels = DataValidation(type="list", formula1='"Entry,Mid,Senior"',
                           allow_blank=False)
dv_levels.prompt = "Choose Entry, Mid or Senior."
dv_levels.promptTitle = "Job Level"
ja.add_data_validation(dv_levels)
dv_levels.add("B3")
ja["C3"] = "Choose Entry, Mid or Senior."

# overall figures
ja["A4"] = "Overall median salary (all postings)"
ja["B4"] = f"=MEDIAN({AI}!$N$2:$N${AI_LAST})"
ja["B4"].number_format = MONEY
ja["A5"] = "Overall mean salary (all postings)"
ja["B5"] = f"=AVERAGE({AI}!$N$2:$N${AI_LAST})"
ja["B5"].number_format = MONEY
ja["A6"] = "Total postings"
ja["B6"] = f"=COUNTA({AI}!$B$2:$B${AI_LAST})"
ja["B6"].number_format = INT
ja["C6"] = "Total job openings"
ja["D6"] = f"=SUM({AI}!$R$2:$R${AI_LAST})"
ja["D6"].number_format = INT

# template comparison row (A7:C7 labels kept), extended with D7:E7
ja["D7"] = "Difference (Dataset - True)"
ja["E7"] = "Difference (%)"
style_header_row(ja, 7, 5)
for col in "ABCDE":
    ja.column_dimensions[col].width = 22
ja.column_dimensions["A"].width = 34
ja.column_dimensions["C"].width = 24

# lookup row 8 - AVERAGEIFS / INDEX-MATCH / IF
ja["A8"] = (f"=AVERAGEIFS({AI}!$N$2:$N${AI_LAST},"
            f"{AI}!$B$2:$B${AI_LAST},$B$2,"
            f"{AI}!$F$2:$F${AI_LAST},$B$3)")
ja["A8"].number_format = MONEY2
ja["B8"] = (f"=INDEX('{REF_SHEET}'!$B$2:$D$7,"
            f"MATCH($B$2,'{REF_SHEET}'!$A$2:$A$7,0),"
            f"MATCH($B$3,'{REF_SHEET}'!$B$1:$D$1,0))")
ja["B8"].number_format = MONEY2
ja["C8"] = '=IF(A8>$B$4,"Over median","Under median")'
ja["D8"] = "=A8-B8"
ja["D8"].number_format = MONEY2
ja["E8"] = '=IF(B8=0,"",D8/B8)'
ja["E8"].number_format = PCT
for col in "ABCDE":
    ja[f"{col}8"].border = BOX_BORDER

ja.merge_cells("A9:G9")
note(ja, "A9",
     "Lookup uses INDEX/MATCH: XLOOKUP was tested in LibreOffice 24.2 and "
     "returns #NAME? there, so INDEX/MATCH is used instead. It returns the "
     "same value as XLOOKUP would in Excel.")
ja.row_dimensions[9].height = 28

# 6 x 3 matrix of dataset averages (AVERAGEIFS) + counts / years / totals
section_title(ja, "A11",
              "Average Salary by Job Title and Experience Level "
              "(dataset averages, AVERAGEIFS)")
ja.merge_cells("A11:G11")
headers = ["Job Title", "Entry", "Mid", "Senior", "Postings",
           "Avg Years of Experience", "Total Salary"]
for i, h in enumerate(headers, start=1):
    ja.cell(row=12, column=i, value=h)
style_header_row(ja, 12, 7)
for r, title in enumerate(TITLES_ALPHA, start=13):
    ja.cell(row=r, column=1, value=title)
    for j, lvl in enumerate(LEVELS, start=2):
        ja.cell(row=r, column=j).value = (
            f"=AVERAGEIFS({AI}!$N$2:$N${AI_LAST},"
            f"{AI}!$B$2:$B${AI_LAST},$A{r},"
            f"{AI}!$F$2:$F${AI_LAST},{get_column_letter(j)}$12)")
        ja.cell(row=r, column=j).number_format = MONEY2
    ja.cell(row=r, column=5).value = (
        f"=COUNTIFS({AI}!$B$2:$B${AI_LAST},$A{r})")
    ja.cell(row=r, column=5).number_format = INT
    ja.cell(row=r, column=6).value = (
        f"=AVERAGEIFS({AI}!$G$2:$G${AI_LAST},"
        f"{AI}!$B$2:$B${AI_LAST},$A{r})")
    ja.cell(row=r, column=6).number_format = NUM2
    ja.cell(row=r, column=7).value = (
        f"=SUMIFS({AI}!$N$2:$N${AI_LAST},"
        f"{AI}!$B$2:$B${AI_LAST},$A{r})")
    ja.cell(row=r, column=7).number_format = MONEY
ja.cell(row=19, column=1, value="Overall").font = Font(bold=True)
for j, lvl in enumerate(LEVELS, start=2):
    ja.cell(row=19, column=j).value = (
        f"=AVERAGEIFS({AI}!$N$2:$N${AI_LAST},"
        f"{AI}!$F$2:$F${AI_LAST},{get_column_letter(j)}$12)")
    ja.cell(row=19, column=j).number_format = MONEY2
ja.cell(row=19, column=5, value="=SUM(E13:E18)").number_format = INT
ja.cell(row=19, column=6,
       value=f"=AVERAGE({AI}!$G$2:$G${AI_LAST})").number_format = NUM2
ja.cell(row=19, column=7, value="=SUM(G13:G18)").number_format = MONEY
for c in range(1, 8):
    ja.cell(row=19, column=c).font = Font(bold=True)

# 18-row reference comparison table
section_title(ja, "A21",
              "Reference comparison - dataset average vs "
              "True Average Salary per Role (18 combinations)")
ja.merge_cells("A21:G21")
comp_headers = ["Job Title", "Job Level", "Dataset Average", "True Average",
                "Difference", "Difference %", "vs Overall Median"]
for i, h in enumerate(comp_headers, start=1):
    ja.cell(row=22, column=i, value=h)
style_header_row(ja, 22, 7)
row = 23
for title in TITLES_ALPHA:
    for lvl in LEVELS:
        ja.cell(row=row, column=1, value=title)
        ja.cell(row=row, column=2, value=lvl)
        ja.cell(row=row, column=3).value = (
            f"=AVERAGEIFS({AI}!$N$2:$N${AI_LAST},"
            f"{AI}!$B$2:$B${AI_LAST},$A{row},"
            f"{AI}!$F$2:$F${AI_LAST},$B{row})")
        ja.cell(row=row, column=3).number_format = MONEY2
        ja.cell(row=row, column=4).value = (
            f"=INDEX('{REF_SHEET}'!$B$2:$D$7,"
            f"MATCH($A{row},'{REF_SHEET}'!$A$2:$A$7,0),"
            f"MATCH($B{row},'{REF_SHEET}'!$B$1:$D$1,0))")
        ja.cell(row=row, column=4).number_format = MONEY2
        ja.cell(row=row, column=5, value=f"=C{row}-D{row}").number_format = MONEY2
        ja.cell(row=row, column=6,
               value=f"=IF(D{row}=0,\"\",E{row}/D{row})").number_format = PCT
        ja.cell(row=row, column=7,
               value=f'=IF(C{row}>$B$4,"Over median","Under median")')
        row += 1
assert row == 41, row  # 18 rows: 23..40

ja["A42"] = "Reference values higher than the dataset average:"
ja["B42"] = "=SUMPRODUCT(--($D$23:$D$40>$C$23:$C$40))"
ja["B42"].number_format = "0"
ja["C42"] = "of 18"
ja["A43"] = "Combinations differing by more than 5%:"
ja["B43"] = "=SUMPRODUCT(--(ABS($F$23:$F$40)>0.05))"
ja["B43"].number_format = "0"
ja["C43"] = "of 18"
ja["A42"].font = Font(bold=True)
ja["A43"].font = Font(bold=True)
ja.merge_cells("A44:G46")
note(ja, "A44",
     "Finding: the reference sheet does not match the dataset. In 13 of 18 "
     "combinations the reference figure is higher than the dataset average, "
     "and in 16 of 18 the two differ by more than 5%. Treat the reference "
     "figures as indicative only.")
ja.row_dimensions[44].height = 28
ja.column_dimensions["F"].width = 22
ja.column_dimensions["G"].width = 20
ja.freeze_panes = "A2"
ja.sheet_properties.pageSetUpPr.fitToPage = True
ja.page_setup.fitToWidth = 1
ja.page_setup.fitToHeight = 0
ja.print_title_rows = "1:1"

# --------------------------------------------------------------------------
# PART A - Real pivot tables on 'Job Market Pivot Chart'
# One shared cache over the full dataset (A1:R10346, 18 fields).
# --------------------------------------------------------------------------
piv = wb[PIV]
piv.sheet_properties.pageSetUpPr.fitToPage = True
piv.page_setup.orientation = "landscape"
piv.page_setup.fitToWidth = 1
piv.page_setup.fitToHeight = 0
piv["A1"] = "Job Market Pivot Tables and Charts"
piv["A1"].font = TITLE_FONT
piv.merge_cells("A1:H1")
piv.merge_cells("A2:H2")
note(piv, "A2",
     "Real Excel pivot tables, sourced from 'AI Job Market Trends 2026' "
     "and set to refresh on load. Formula summaries with the same figures "
     "(AVERAGEIFS / COUNTIFS / SUMIFS) are at the bottom of this sheet and "
     "on 'Job Market Analyze'.")

# --- build the shared pivot cache from the dataset ---
STR_FIELDS = {1, 2, 3, 4, 5, 7, 16}   # 0-based col idx: title, size, industry,
                                      # remote, level, education, urgency
data_rows = list(ai.iter_rows(min_row=2, max_row=AI_LAST, values_only=True))
shared = {}    # col idx -> {value: index}
shared_order = {}
num_min, num_max = {}, {}
for ci in range(18):
    shared[ci] = {}
    shared_order[ci] = []
    if ci not in STR_FIELDS:
        num_min[ci] = None
        num_max[ci] = None
for r in data_rows:
    for ci, v in enumerate(r):
        if ci in STR_FIELDS:
            if v not in shared[ci]:
                shared[ci][v] = len(shared_order[ci])
                shared_order[ci].append(v)
        else:
            if v is not None:
                num_min[ci] = v if num_min[ci] is None else min(num_min[ci], v)
                num_max[ci] = v if num_max[ci] is None else max(num_max[ci], v)

HEADERS = [c.value for c in ai[1]]
cache_fields = []
for ci, name in enumerate(HEADERS):
    if ci in STR_FIELDS:
        si = SharedItems(
            _fields=tuple(Text(v=v) for v in shared_order[ci]),
            containsString=True)
    else:
        si = SharedItems(containsNumber=True, containsInteger=True,
                         minValue=num_min[ci], maxValue=num_max[ci])
    cache_fields.append(CacheField(name=name, sharedItems=si))

records = []
for r in data_rows:
    items = []
    for ci, v in enumerate(r):
        if v is None:
            items.append(Missing())
        elif ci in STR_FIELDS:
            items.append(Index(v=shared[ci][v]))
        else:
            items.append(Number(v=v))
    records.append(Record(_fields=tuple(items)))

cache = CacheDefinition(
    refreshOnLoad=True, saveData=True, recordCount=len(data_rows),
    cacheSource=CacheSource(
        type="worksheet",
        worksheetSource=WorksheetSource(sheet=AI_SHEET,
                                        ref=f"A1:R{AI_LAST}")),
    cacheFields=cache_fields)
cache.records = RecordList(r=records)
# openpyxl quirk: CacheDefinition.__hash__ is value-based and includes the
# `id` attribute, which the writer assigns (to "rId1") while writing the
# first pivot table. That changes the hash, so the writer's "already
# written" set no longer recognises the shared cache and it writes a
# duplicate definition + records. Pre-setting id to the value the writer
# will assign keeps the hash stable, so the cache is written once.
cache.id = "rId1"

# cache field indices: 0 job_id, 1 job_title, 2 company_size,
# 3 company_industry, 4 remote_type, 5 experience_level,
# 6 years_experience, 7 education_level, 8-12 skills, 13 salary,
# 14 month, 15 year, 16 hiring_urgency, 17 job_openings
TITLE_FLD, LEVEL_FLD, YEARS_FLD, SALARY_FLD = 1, 5, 6, 13
N_TITLES = len(shared_order[TITLE_FLD])
N_LEVELS = len(shared_order[LEVEL_FLD])


def default_pivot_fields(row_fld=None, col_fld=None, data_fld=None):
    fields = []
    for ci in range(18):
        if ci == row_fld:
            fields.append(PivotField(
                axis="axisRow", showAll=False, sortType="ascending",
                items=[FieldItem(x=i)
                       for i in range(len(shared_order[ci]))]))
        elif ci == col_fld:
            fields.append(PivotField(
                axis="axisCol", showAll=False, sortType="ascending",
                items=[FieldItem(x=i)
                       for i in range(len(shared_order[ci]))]))
        elif ci == data_fld:
            fields.append(PivotField(dataField=True, showAll=False,
                                     items=[FieldItem(t="default")]))
        else:
            fields.append(PivotField(showAll=False,
                                     items=[FieldItem(t="default")]))
    return fields


def make_pivot(name, ref, first_data_row, row_fld, col_fld, data_fld,
               data_name, subtotal):
    row_items = ([RowColItem(x=[Index(v=i)]) for i in range(N_TITLES)]
                 + [RowColItem(t="grand")])
    if col_fld is None:
        col_items = [RowColItem(x=[Index(v=0)])]
        col_fields = []
    else:
        col_items = ([RowColItem(x=[Index(v=i)]) for i in range(N_LEVELS)]
                     + [RowColItem(t="grand")])
        col_fields = [RowColField(x=col_fld)]
    tdef = TableDefinition(
        name=name, cacheId=1, dataCaption="Values",
        rowGrandTotals=True, colGrandTotals=True,
        location=Location(ref=ref, firstHeaderRow=1,
                          firstDataRow=first_data_row, firstDataCol=1),
        pivotFields=default_pivot_fields(row_fld, col_fld, data_fld),
        rowFields=[RowColField(x=row_fld)],
        rowItems=row_items,
        colFields=col_fields,
        colItems=col_items,
        dataFields=[DataField(name=data_name, fld=data_fld,
                              subtotal=subtotal)],
        pivotTableStyleInfo=PivotTableStyle(
            name="PivotStyleMedium9", showRowHeaders=True,
            showColHeaders=True, showRowStripes=False,
            showColStripes=False, showLastColumn=False),
    )
    tdef.cache = cache
    return tdef


section_title(piv, "A3", "Pivot 1 - Average Years of Experience by Job Title")
section_title(piv, "D3", "Pivot 2 - Count of Job Postings by Job Title")
piv.merge_cells("A3:C3")
piv.merge_cells("D3:F3")
piv._pivots.append(make_pivot("PivotTable1", "A4:B11", 2, TITLE_FLD, None,
                              YEARS_FLD, "Average of Years", "average"))
piv._pivots.append(make_pivot("PivotTable2", "D4:E11", 2, TITLE_FLD, None,
                              TITLE_FLD, "Count of Job Title", "count"))
section_title(piv, "A13",
              "Pivot 3 - Sum of Salary by Job Title and Experience Level")
piv.merge_cells("A13:F13")
piv._pivots.append(make_pivot("PivotTable3", "A14:E22", 3, TITLE_FLD,
                              LEVEL_FLD, SALARY_FLD, "Sum of Salary", "sum"))

# pivot charts (linked to the pivot output cells)
ch1 = BarChart()
ch1.type = "col"
ch1.style = 10
ch1.title = "Average Years of Experience by Job Title"
ch1.y_axis.title = "Average years of experience"
ch1.x_axis.title = "Job title"
ch1.height, ch1.width = 7.5, 14
ch1.add_data(Reference(piv, min_col=2, min_row=4, max_row=10),
             titles_from_data=True)
ch1.set_categories(Reference(piv, min_col=1, min_row=5, max_row=10))
ch1.dataLabels = DataLabelList()
ch1.dataLabels.showVal = True
ch1.legend = None
piv.add_chart(ch1, "G3")

ch2 = BarChart()
ch2.type = "col"
ch2.style = 10
ch2.title = "Count of Job Postings by Job Title"
ch2.y_axis.title = "Postings"
ch2.x_axis.title = "Job title"
ch2.height, ch2.width = 7.5, 14
ch2.add_data(Reference(piv, min_col=5, min_row=4, max_row=10),
             titles_from_data=True)
ch2.set_categories(Reference(piv, min_col=4, min_row=5, max_row=10))
ch2.dataLabels = DataLabelList()
ch2.dataLabels.showVal = True
ch2.legend = None
piv.add_chart(ch2, "G18")

ch3 = BarChart()
ch3.type = "col"
ch3.style = 10
ch3.title = "Sum of Salary by Job Title and Experience Level"
ch3.y_axis.title = "Sum of salary ($)"
ch3.x_axis.title = "Job title"
ch3.height, ch3.width = 7.5, 15
ch3.add_data(Reference(piv, min_col=2, max_col=4, min_row=15, max_row=21),
             titles_from_data=True)
ch3.set_categories(Reference(piv, min_col=1, min_row=16, max_row=21))
piv.add_chart(ch3, "A44")

# formula summaries (labelled as such) below the pivots
section_title(piv, "A24",
              "Formula summaries - same figures as the pivot tables above, "
              "calculated with AVERAGEIFS / COUNTIFS / SUMIFS "
              "(these are formula tables, not pivot tables)")
piv.merge_cells("A24:H24")
for col, h in ((1, "Job Title"), (2, "Avg Years of Experience")):
    piv.cell(row=25, column=col, value=h)
for col, h in ((4, "Job Title"), (5, "Postings")):
    piv.cell(row=25, column=col, value=h)
style_header_row(piv, 25, 2)
style_header_row(piv, 25, 5)
for r, title in enumerate(TITLES_ALPHA, start=26):
    piv.cell(row=r, column=1, value=title)
    piv.cell(row=r, column=2).value = (
        f"=AVERAGEIFS({AI}!$G$2:$G${AI_LAST},"
        f"{AI}!$B$2:$B${AI_LAST},$A{r})")
    piv.cell(row=r, column=2).number_format = NUM2
    piv.cell(row=r, column=4, value=title)
    piv.cell(row=r, column=5).value = (
        f"=COUNTIFS({AI}!$B$2:$B${AI_LAST},$D{r})")
    piv.cell(row=r, column=5).number_format = INT
piv.cell(row=32, column=1, value="Overall").font = Font(bold=True)
piv.cell(row=32, column=2,
        value=f"=AVERAGE({AI}!$G$2:$G${AI_LAST})").number_format = NUM2
piv.cell(row=32, column=4, value="Overall").font = Font(bold=True)
piv.cell(row=32, column=5, value="=SUM(E26:E31)").number_format = INT

section_title(piv, "A34",
              "Formula summary - Sum of Salary by Job Title and "
              "Experience Level (SUMIFS)")
piv.merge_cells("A34:F34")
for i, h in enumerate(["Job Title", "Entry", "Mid", "Senior", "Total"],
                      start=1):
    piv.cell(row=35, column=i, value=h)
style_header_row(piv, 35, 5)
for r, title in enumerate(TITLES_ALPHA, start=36):
    piv.cell(row=r, column=1, value=title)
    for j, lvl in enumerate(LEVELS, start=2):
        piv.cell(row=r, column=j).value = (
            f"=SUMIFS({AI}!$N$2:$N${AI_LAST},"
            f"{AI}!$B$2:$B${AI_LAST},$A{r},"
            f"{AI}!$F$2:$F${AI_LAST},{get_column_letter(j)}$35)")
        piv.cell(row=r, column=j).number_format = MONEY
    piv.cell(row=r, column=5, value=f"=SUM(B{r}:D{r})").number_format = MONEY
piv.cell(row=42, column=1, value="Overall").font = Font(bold=True)
for j, lvl in enumerate(LEVELS, start=2):
    piv.cell(row=42, column=j).value = (
        f"=SUMIFS({AI}!$N$2:$N${AI_LAST},"
        f"{AI}!$F$2:$F${AI_LAST},{get_column_letter(j)}$35)")
    piv.cell(row=42, column=j).number_format = MONEY
piv.cell(row=42, column=5, value="=SUM(E36:E41)").number_format = MONEY
piv.column_dimensions["A"].width = 28
piv.column_dimensions["B"].width = 20
piv.column_dimensions["C"].width = 18
piv.column_dimensions["D"].width = 28
piv.column_dimensions["E"].width = 18
piv.column_dimensions["F"].width = 18
piv.column_dimensions["G"].width = 16
piv.freeze_panes = "A2"

# --------------------------------------------------------------------------
# PART B - NVIDIA Corporation
# Daily Return uses a structured reference to the table column:
#   =INDEX(NVIDIA_Corporation[Adj Close],ROW()-1)
#    /INDEX(NVIDIA_Corporation[Adj Close],ROW()-2)-1
# (ROW()-1 is the current data row's index in the table, ROW()-2 the
#  previous day's. The direct [@[Adj Close]] form returns #N/A in
#  LibreOffice 24.2, so the INDEX form is used; it is a structured
#  reference to the same table column and gives identical results in Excel.)
# --------------------------------------------------------------------------
nv = wb[NV]
nv.freeze_panes = "A2"
nv.print_title_rows = "1:1"
nv.sheet_properties.pageSetUpPr.fitToPage = True
nv.page_setup.orientation = "landscape"
nv.page_setup.fitToWidth = 1
nv.page_setup.fitToHeight = 0
for r in range(2, NV_LAST + 1):
    nv.cell(row=r, column=7).number_format = MONEY2   # Adj Close
    nv.cell(row=r, column=6).number_format = INT      # Volume
for r in range(3, NV_LAST + 1):
    nv.cell(row=r, column=8).value = (
        "=INDEX(NVIDIA_Corporation[Adj Close],ROW()-1)"
        "/INDEX(NVIDIA_Corporation[Adj Close],ROW()-2)-1")
    nv.cell(row=r, column=8).number_format = PCT
# H2 (first trading day) has no previous day: left blank on purpose.

# Summary Statistics block J3:K8 - formulas only
nv["K3"] = f"=AVERAGE(H3:H{NV_LAST})"
nv["K3"].number_format = PCT
nv["K4"] = f"=_xlfn.STDEV.S(H3:H{NV_LAST})"
nv["K4"].number_format = PCT
nv["K5"] = f"=_xlfn.VAR.S(H3:H{NV_LAST})"
nv["K5"].number_format = PCT
nv["K6"] = f"=MIN(H3:H{NV_LAST})"
nv["K6"].number_format = PCT
nv["K7"] = f"=MAX(H3:H{NV_LAST})"
nv["K7"].number_format = PCT
nv["K8"] = f"=COUNT(A2:A{NV_LAST})"
nv["K8"].number_format = "0"

# extra annualised figures (rows 9-13 are free on the template)
nv["J9"] = "Annualised Mean Return (x252)"
nv["K9"] = "=K3*252"
nv["K9"].number_format = PCT
nv["J10"] = "Annualised Volatility (x SQRT(252))"
nv["K10"] = "=K4*SQRT(252)"
nv["K10"].number_format = PCT
nv["J11"] = "CAGR (252-day exponent)"
nv["K11"] = f"=(G{NV_LAST}/G2)^(252/(K8-1))-1"
nv["K11"].number_format = PCT
nv["J12"] = "First Adj Close"
nv["K12"] = "=G2"
nv["K12"].number_format = MONEY2
nv["J13"] = "Last Adj Close"
nv["K13"] = f"=G{NV_LAST}"
nv["K13"].number_format = MONEY2
nv["L6"] = "Date of Min Return"
nv["M6"] = (f"=INDEX($A$3:$A${NV_LAST},"
            f"MATCH($K$6,$H$3:$H${NV_LAST},0))")
nv["M6"].number_format = "yyyy-mm-dd"
nv["L7"] = "Date of Max Return"
nv["M7"] = (f"=INDEX($A$3:$A${NV_LAST},"
            f"MATCH($K$7,$H$3:$H${NV_LAST},0))")
nv["M7"].number_format = "yyyy-mm-dd"

# Portfolio Scenario Table - keep the template's five rows, add the rest
# (rows 22-28), and move Market Return down from row 25 to row 30.
nv["J25"].value = None
nv["K25"].value = None
nv["J30"] = "Market Return (Rm)"
nv["K30"] = 0.10
nv["K30"].number_format = PCT
nv["J31"] = ("Market Return was in row 25 on the template; it was moved "
             "here to make room for the full scenario table in rows 17-28.")
extra_weights = [0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9]
for i, w in enumerate(extra_weights):
    r = 22 + i
    nv.cell(row=r, column=10, value=w).number_format = PCT0
    nv.cell(row=r, column=11, value=f"=1-J{r}").number_format = PCT0
nv["M16"] = "Portfolio Volatility (annualised)"
nv.column_dimensions["M"].width = 26
for r in range(17, 29):
    nv.cell(row=r, column=10).number_format = PCT0
    nv.cell(row=r, column=11).number_format = PCT0
    # expected return = (1-w) * risk-free (K15) + w * annualised mean (K9)
    nv.cell(row=r, column=12,
           value=f"=(1-$J{r})*$K$15+$J{r}*$K$9").number_format = PCT
    nv.cell(row=r, column=13,
           value=f"=$J{r}*$K$10").number_format = PCT

# year-end helper table for the dashboard chart (cols N-P)
nv["N1"] = "Year"
nv["O1"] = "Year-End Adj Close"
nv["P1"] = "Annual Return"
style_header_row(nv, 1, 16)
nv.column_dimensions["N"].width = 10
nv.column_dimensions["O"].width = 20
nv.column_dimensions["P"].width = 14
for i, yr in enumerate(range(1999, 2023)):
    r = 2 + i
    nv.cell(row=r, column=14, value=yr).number_format = "0"
    nv.cell(row=r, column=15).value = (
        f"=LOOKUP(2,1/(YEAR($A$2:$A${NV_LAST})=$N{r}),"
        f"$G$2:$G${NV_LAST})")
    nv.cell(row=r, column=15).number_format = MONEY2
    if i > 0:
        nv.cell(row=r, column=16,
               value=f"=O{r}/O{r-1}-1").number_format = PCT

nv.merge_cells("J32:M36")
note(nv, "J32",
     "Notes: Daily Return (column H) uses a structured table reference to "
     "the NVIDIA_Corporation[Adj Close] column through INDEX (see the "
     "build notes on the Dashboards sheet). H2 is blank because the first "
     "trading day has no previous day, so 5,995 returns are calculated from "
     "5,996 trading days. Annualised figures use 252 trading days. The "
     "risk-free rate of 4.5% is taken from the template (K15).")
nv["J32"].alignment = Alignment(wrap_text=True, vertical="top")

# --------------------------------------------------------------------------
# PART C - Cash Flow (bond pricing)
# --------------------------------------------------------------------------
cf = wb[CF]
cf.freeze_panes = "A2"
cf.sheet_properties.pageSetUpPr.fitToPage = True
cf.page_setup.orientation = "landscape"
cf.page_setup.fitToWidth = 1
cf.page_setup.fitToHeight = 0

# B6 coupon frequency: semi-annual assumed (template left it blank),
# chosen from a Data Validation list pointing at the Frequency Sheet.
cf["B6"] = 2
cf["B6"].number_format = "0"
dv_freq = DataValidation(type="list",
                         formula1=f"='{FREQ}'!$B$2:$B$5",
                         allow_blank=False)
dv_freq.prompt = ("Choose the number of coupon payments per year "
                  "(1 annual, 2 semi-annual, 4 quarterly, 12 monthly).")
dv_freq.promptTitle = "Coupon Frequency / Year"
cf.add_data_validation(dv_freq)
dv_freq.add("B6")
cf.merge_cells("C6:F6")
note(cf, "C6",
     "Semi-annual assumed (2 payments a year). The template left this "
     "blank; the list comes from the Frequency Sheet.")
cf["C6"].alignment = Alignment(wrap_text=True, vertical="center")

# Calculations & Outputs - all referencing the inputs in B2:B6
cf["B10"] = "=B2*B3/B6"
cf["B10"].number_format = MONEY2
cf["B11"] = "=B5*B6"
cf["B11"].number_format = "0"
cf["B12"] = "=B4/B6"
cf["B12"].number_format = PCT
cf["B13"] = "=SUM(F25:F44)"     # ties to the cash-flow schedule below
cf["B13"].number_format = MONEY2
cf["B14"] = "=B13/B2"
cf["B14"].number_format = PCT
# B15 keeps the template's own accrued-interest formula (100 days)
cf["B15"].number_format = MONEY2
cf["B16"] = "=B10*B11"
cf["B16"].number_format = MONEY2
cf["A17"] = "Cross-check: bond price by PV formula"
cf["B17"] = "=PV(B12,B11,-B10,-B2)"
cf["B17"].number_format = MONEY2
cf["A18"] = "Difference (schedule sum minus PV formula, should be 0)"
cf["B18"] = "=B13-B17"
cf["B18"].number_format = MONEY2

# correct the template's note in C23 (it said principal should be 50$)
cf["C23"] = ("If a period is over the Total Number of Periods, coupon and "
             "principal are 0.")
cf.merge_cells("C23:F23")
cf["C23"].alignment = Alignment(wrap_text=True, vertical="center")

# cash-flow schedule, rows 25-44 (periods 1-20)
for r in range(25, 45):
    cf.cell(row=r, column=2).value = f"=IF($A{r}>$B$11,0,$B$10)"
    cf.cell(row=r, column=2).number_format = MONEY2
    cf.cell(row=r, column=3).value = (
        f"=IF($A{r}>$B$11,0,IF($A{r}=$B$11,$B$2,0))")
    cf.cell(row=r, column=3).number_format = MONEY2
    cf.cell(row=r, column=4).value = f"=IF($A{r}>$B$11,0,B{r}+C{r})"
    cf.cell(row=r, column=4).number_format = MONEY2
    cf.cell(row=r, column=5).value = (
        f"=IF($A{r}>$B$11,0,1/(1+$B$12)^$A{r})")
    cf.cell(row=r, column=5).number_format = "0.000000"
    cf.cell(row=r, column=6).value = f"=IF($A{r}>$B$11,0,D{r}*E{r})"
    cf.cell(row=r, column=6).number_format = MONEY2
cf["A45"] = "Total"
cf["A45"].font = Font(bold=True)
cf["D45"] = "=SUM(D25:D44)"
cf["D45"].number_format = MONEY2
cf["D45"].font = Font(bold=True)
cf["F45"] = "=SUM(F25:F44)"
cf["F45"].number_format = MONEY2
cf["F45"].font = Font(bold=True)
cf.merge_cells("A46:F46")
note(cf, "A46",
     "Total present value of the cash flows (F45) equals the bond price "
     "in B13.")
cf.row_dimensions[46].height = 26

# sensitivity grid: G2 refers to the bond price; true Excel Data Table
cf["G2"] = "=B13"
cf["G2"].number_format = MONEY2
for r in range(3, 10):
    for c in range(8, 15):
        cf.cell(row=r, column=c).number_format = MONEY2
cf["H3"] = DataTableFormula(ref="H3:N9", dt2D=True, dtr=True,
                            r1="B4", r2="B3")
cf.merge_cells("G10:N10")
note(cf, "G10",
     "Data Table: row input is YTM (B4, across the top), column input is "
     "the coupon rate (B3, down the side), result cell is G2 (=B13). This "
     "is a true Excel Data Table (Data > What-If Analysis > Data Table) "
     "and calculates in Excel. LibreOffice does not calculate Excel Data "
     "Tables, so the check table below shows the same values with direct "
     "PV formulas.")
cf["G10"].alignment = Alignment(wrap_text=True, vertical="top")
cf.row_dimensions[10].height = 42

# check table with direct PV formulas (for verification; NOT the Data Table)
section_title(cf, "G12",
              "Check table - bond price from direct PV formulas "
              "(for verification; this is NOT the Data Table)")
cf.merge_cells("G12:N12")
cf["G13"] = "Coupon \\ YTM"
for c in range(7, 15):
    cell = cf.cell(row=13, column=c)
    cell.fill = HDR_FILL
    cell.font = HDR_FONT
    cell.alignment = Alignment(horizontal="center", vertical="center",
                               wrap_text=True)
for c in range(8, 15):
    col = get_column_letter(c)
    cf.cell(row=13, column=c, value=f"={col}2").number_format = PCT
for r in range(14, 21):
    cf.cell(row=r, column=7, value=f"=G{r - 11}").number_format = PCT
    for c in range(8, 15):
        col = get_column_letter(c)
        cf.cell(row=r, column=c).value = (
            f"=PV({col}$13/$B$6,$B$5*$B$6,-$B$2*$G{r}/$B$6,-$B$2)")
        cf.cell(row=r, column=c).number_format = MONEY2
for c in range(9, 15):
    cf.column_dimensions[get_column_letter(c)].width = 13
cf.column_dimensions["G"].width = 40
cf.column_dimensions["H"].width = 16

# --------------------------------------------------------------------------
# Frequency Sheet: formatting + note
# --------------------------------------------------------------------------
fq = wb[FREQ]
style_header_row(fq, 1, 2)
for r in range(2, 6):
    fq.cell(row=r, column=2).number_format = "0"
fq.column_dimensions["A"].width = 16
fq.column_dimensions["B"].width = 12
fq.freeze_panes = "A2"
fq.merge_cells("A7:B10")
note(fq, "A7",
     "Coupon Frequency for the Cash Flow sheet (B6) uses a Data Validation "
     "list from B2:B5 above. Semi-annual (2) is assumed for this bond: the "
     "template left B6 blank.")
fq["A7"].alignment = Alignment(wrap_text=True, vertical="top")

# --------------------------------------------------------------------------
# Dashboards sheet (new, first tab)
# Charts are linked to the formula tables so they calculate in any
# spreadsheet; pivot-linked charts live on 'Job Market Pivot Chart'.
# --------------------------------------------------------------------------
dash = wb.create_sheet(DASH, 0)
dash.sheet_properties.pageSetUpPr.fitToPage = True
dash.page_setup.orientation = "landscape"
dash.page_setup.fitToWidth = 1
dash.page_setup.fitToHeight = 0
dash.column_dimensions["A"].width = 36
dash.column_dimensions["B"].width = 22
dash.column_dimensions["C"].width = 20
dash.column_dimensions["D"].width = 36
dash.column_dimensions["E"].width = 22
dash.column_dimensions["F"].width = 20

dash["A1"] = "Financial Analytics Dashboard"
dash["A1"].font = Font(name="Calibri", size=16, bold=True, color="1F4E79")
dash["A2"] = "Krisha Parikh  |  AI Job Market, NVIDIA and Bond Pricing"
dash["A2"].font = Font(name="Calibri", size=11, italic=True, color="595959")
dash.merge_cells("A1:F1")
dash.merge_cells("A2:F2")

# --- controls: Data Validation dropdowns driving the lookups ---
section_title(dash, "A4", "Choose a combination")
dash.merge_cells("A4:B4")
dash["A5"] = "Job Type"
dash["B5"] = "AI Engineer"
dash["B5"].fill = INPUT_FILL
dash["B5"].border = BOX_BORDER
dv_dash_titles = DataValidation(type="list",
                                formula1=f"='{REF_SHEET}'!$A$2:$A$7",
                                allow_blank=False)
dash.add_data_validation(dv_dash_titles)
dv_dash_titles.add("B5")
dash["A6"] = "Job Level"
dash["B6"] = "Senior"
dash["B6"].fill = INPUT_FILL
dash["B6"].border = BOX_BORDER
dv_dash_levels = DataValidation(type="list", formula1='"Entry,Mid,Senior"',
                                allow_blank=False)
dash.add_data_validation(dv_dash_levels)
dv_dash_levels.add("B6")
dash["A7"] = "Dataset average salary for selection"
dash["B7"] = (f"=AVERAGEIFS({AI}!$N$2:$N${AI_LAST},"
              f"{AI}!$B$2:$B${AI_LAST},$B$5,"
              f"{AI}!$F$2:$F${AI_LAST},$B$6)")
dash["B7"].number_format = MONEY2
dash["A8"] = "True average salary for selection"
dash["B8"] = (f"=INDEX('{REF_SHEET}'!$B$2:$D$7,"
              f"MATCH($B$5,'{REF_SHEET}'!$A$2:$A$7,0),"
              f"MATCH($B$6,'{REF_SHEET}'!$B$1:$D$1,0))")
dash["B8"].number_format = MONEY2
dash["A9"] = "vs overall median"
dash["B9"] = f"=IF(B7>'{JA}'!$B$4,\"Over median\",\"Under median\")"
dash["A10"] = "Experience Level (for the table below)"
dash["B10"] = "All"
dash["B10"].fill = INPUT_FILL
dash["B10"].border = BOX_BORDER
dv_dash_exp = DataValidation(type="list",
                             formula1='"All,Entry,Mid,Senior"',
                             allow_blank=False)
dash.add_data_validation(dv_dash_exp)
dv_dash_exp.add("B10")
for r in range(5, 11):
    dash.cell(row=r, column=1).font = Font(bold=True)

# --- key figures (live links to the computed cells) ---
section_title(dash, "D4", "Key Figures")
dash.merge_cells("D4:E4")
key_figs = [
    ("Mean salary (all postings)", f"='{JA}'!B5", MONEY2),
    ("Median salary (all postings)", f"='{JA}'!B4", MONEY2),
    ("Total postings", f"='{JA}'!B6", INT),
    ("Total job openings", f"='{JA}'!D6", INT),
    ("NVDA annualised mean return", f"='{NV}'!K9", PCT),
    ("NVDA CAGR (252-day)", f"='{NV}'!K11", PCT),
    ("NVDA annualised volatility", f"='{NV}'!K10", PCT),
    ("Bond price", f"='{CF}'!B13", MONEY2),
    ("Bond price (% of face)", f"='{CF}'!B14", PCT),
]
for i, (label, formula, fmt) in enumerate(key_figs):
    r = 5 + i
    dash.cell(row=r, column=4, value=label).font = Font(bold=True)
    c = dash.cell(row=r, column=5, value=formula)
    c.number_format = fmt

# --- average salary by title at the selected experience level ---
section_title(dash, "A12",
              "Average Salary by Job Title at the Selected Experience Level")
dash.merge_cells("A12:B12")
dash["A13"] = "Job Title"
dash["B13"] = "Average Salary"
style_header_row(dash, 13, 2)
for r, title in enumerate(TITLES_ALPHA, start=14):
    dash.cell(row=r, column=1, value=title)
    dash.cell(row=r, column=2).value = (
        f"=IF($B$10=\"All\","
        f"AVERAGEIFS({AI}!$N$2:$N${AI_LAST},{AI}!$B$2:$B${AI_LAST},$A{r}),"
        f"AVERAGEIFS({AI}!$N$2:$N${AI_LAST},{AI}!$B$2:$B${AI_LAST},$A{r},"
        f"{AI}!$F$2:$F${AI_LAST},$B$10))")
    dash.cell(row=r, column=2).number_format = MONEY2
dash.cell(row=20, column=1, value="Overall").font = Font(bold=True)
dash.cell(row=20, column=2).value = (
    f"=IF($B$10=\"All\",AVERAGE({AI}!$N$2:$N${AI_LAST}),"
    f"AVERAGEIFS({AI}!$N$2:$N${AI_LAST},"
    f"{AI}!$F$2:$F${AI_LAST},$B$10))")
dash.cell(row=20, column=2).number_format = MONEY2
dash.cell(row=20, column=2).font = Font(bold=True)

# --- findings box (plain English) ---
section_title(dash, "A22", "Findings (in plain English)")
dash.merge_cells("A22:F22")
dash.merge_cells("A23:F31")
findings = (
    "AI job market: AI Engineer and Machine Learning Engineer roles pay the "
    "most at every level. Senior AI and ML engineers average about "
    "$165,000, while senior Business Analysts, Data Analysts, Data "
    "Engineers and Data Scientists average about $125,000. Entry level pay "
    "is about $75,000 for the BA, DA, DE and DS roles and about $116,000 "
    "for AI and ML engineers.\n"
    "Experience is similar across roles: average years of experience sit "
    "between 6.8 and 7.1 years for all six titles, and postings are spread "
    "evenly, with each title holding between 1,676 and 1,773 of the 10,345 "
    "postings.\n"
    "The reference salary sheet does not match the dataset: in 13 of 18 "
    "combinations the reference figure is higher, and in 16 of 18 the two "
    "differ by more than 5%.\n"
    "NVIDIA: $1 invested at the first close would be worth about $422 by "
    "the last close. The average daily return is 0.17% with a standard "
    "deviation of 3.82%. Annualised, the mean return is 43.73% and "
    "volatility is 60.71%, and the compound annual growth rate is 28.93%.\n"
    "Portfolio: with a 4.5% risk-free rate, a 50% NVDA portfolio has an "
    "expected return of 24.12% a year; 100% NVDA is 43.73%.\n"
    "Bond: at a 5% coupon and a 6% yield the bond costs $925.61, or 92.56% "
    "of its $1,000 face value, because the coupon is below the yield. The "
    "price returns to $1,000 whenever the coupon equals the yield."
)
dash["A23"] = findings
dash["A23"].alignment = Alignment(wrap_text=True, vertical="top")
dash.row_dimensions[23].height = 150

# --- charts ---
def _style_chart(ch, title, y_title, x_title=None):
    ch.style = 10
    ch.title = title
    ch.y_axis.title = y_title
    if x_title:
        ch.x_axis.title = x_title
    ch.height, ch.width = 7.5, 15
    return ch

c1 = _style_chart(BarChart(), "Average Salary by Job Title and Experience Level",
                  "Average salary ($)", "Job title")
c1.type = "col"
c1.add_data(Reference(ja, min_col=2, max_col=4, min_row=12, max_row=18),
            titles_from_data=True)
c1.set_categories(Reference(ja, min_col=1, min_row=13, max_row=18))
c1.y_axis.numFmt = '"$"#,##0'
c1.shape = 4
dash.add_chart(c1, "A33")

c2 = _style_chart(BarChart(), "Count of Job Postings by Job Title",
                  "Postings", "Job title")
c2.type = "col"
c2.add_data(Reference(ja, min_col=5, min_row=12, max_row=18),
            titles_from_data=True)
c2.set_categories(Reference(ja, min_col=1, min_row=13, max_row=18))
c2.dataLabels = DataLabelList()
c2.dataLabels.showVal = True
c2.legend = None
dash.add_chart(c2, "A48")

c3 = _style_chart(BarChart(), "Average Years of Experience by Job Title",
                  "Average years of experience", "Job title")
c3.type = "col"
c3.add_data(Reference(ja, min_col=6, min_row=12, max_row=18),
            titles_from_data=True)
c3.set_categories(Reference(ja, min_col=1, min_row=13, max_row=18))
c3.dataLabels = DataLabelList()
c3.dataLabels.showVal = True
c3.legend = None
dash.add_chart(c3, "A63")

c4 = _style_chart(LineChart(), "NVIDIA Year-End Adj Close (1999-2022)",
                  "Adj Close ($)", "Year")
c4.add_data(Reference(nv, min_col=15, min_row=1, max_row=25),
            titles_from_data=True)
c4.set_categories(Reference(nv, min_col=14, min_row=2, max_row=25))
c4.y_axis.numFmt = '"$"#,##0.00'
c4.legend = None
dash.add_chart(c4, "A78")

c5 = ScatterChart()
c5.style = 10
c5.title = "Expected Portfolio Return vs NVDA Weight"
c5.x_axis.title = "NVDA weight"
c5.y_axis.title = "Expected portfolio return"
c5.height, c5.width = 7.5, 15
c5.x_axis.number_format = '0%'
c5.y_axis.number_format = '0.00%'
xvals = Reference(nv, min_col=10, min_row=17, max_row=28)
yvals = Reference(nv, min_col=12, min_row=17, max_row=28)
c5.series.append(Series(yvals, xvals, title="Expected Portfolio Return"))
dash.add_chart(c5, "A93")

c6 = _style_chart(LineChart(), "Bond Price Sensitivity (coupon x YTM)",
                  "Bond price ($)", "Yield to maturity")
c6.add_data(Reference(cf, min_col=7, min_row=14, max_row=20, max_col=14),
            titles_from_data=True, from_rows=True)
c6.set_categories(Reference(cf, min_col=8, min_row=13, max_row=13))
c6.y_axis.numFmt = '"$"#,##0'
for i, ser in enumerate(c6.series):
    ser.title = SeriesLabel(v=f"Coupon {2 + i}%")
    ser.smooth = True
dash.add_chart(c6, "A108")

# --- assumptions and methods ---
section_title(dash, "A123", "Assumptions and Methods")
dash.merge_cells("A123:F123")
dash.merge_cells("A124:F134")
methods = (
    "Assumptions: coupon frequency is semi-annual (2 payments a year). The "
    "template left it blank, so 2 was entered in Cash Flow B6 with a Data "
    "Validation list from the Frequency Sheet. Annualised NVIDIA figures "
    "use 252 trading days. The risk-free rate of 4.5% is taken from the "
    "template (K15 on the NVIDIA sheet). The reference salary sheet does "
    "not match the dataset in 13 of 18 cells, so it is treated as "
    "indicative only.\n"
    "Methods and limits: XLOOKUP was tested in LibreOffice 24.2 and does "
    "not calculate there, so lookups use INDEX/MATCH, which returns the "
    "same value in Excel. The Daily Return formula uses a structured "
    "reference to the NVIDIA_Corporation[Adj Close] column through INDEX; "
    "the direct [@...] form returns #N/A in LibreOffice. The Data Table on "
    "the Cash Flow sheet is a true Excel Data Table; LibreOffice does not "
    "calculate Excel Data Tables, so a check table with direct PV formulas "
    "sits below it and shows the same values. Excel slicers cannot be "
    "created by openpyxl, so the Data Validation dropdowns above (and on "
    "Job Market Analyze) drive the lookups instead; a true slicer can be "
    "inserted in Excel with Insert > Slicer. The pivot tables on 'Job "
    "Market Pivot Chart' are real Excel pivot tables and are set to refresh "
    "on load."
)
dash["A124"] = methods
dash["A124"].alignment = Alignment(wrap_text=True, vertical="top")
dash.row_dimensions[124].height = 130

dash.freeze_panes = "A3"
dash.print_title_rows = "1:2"

wb.active = wb.index(dash)
wb.save(OUT)
print("saved:", OUT)
print("sheets:", wb.sheetnames)
