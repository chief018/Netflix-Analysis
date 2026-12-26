import pandas as pd
from analysis_utils import ROOT
with pd.ExcelWriter(ROOT / "Excel_Analysis" / "Netflix_Analysis.xlsx", engine="openpyxl") as writer:
    for path in sorted(ROOT.glob("Task_*/*.csv")):
        pd.read_csv(path).to_excel(writer, sheet_name=path.stem[:31], index=False)
        sheet = writer.sheets[path.stem[:31]]
        sheet.freeze_panes = "A2"
        for column in sheet.columns:
            sheet.column_dimensions[column[0].column_letter].width = 26
