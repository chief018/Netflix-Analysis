AUTHOR = "Mohamed Saajidh M."

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from analysis_utils import ROOT, load_data, split_values


def page_footer(canvas, document):
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(18 * mm, 12 * mm, "FRAME INDEX | Netflix catalogue analytics")
    canvas.drawRightString(192 * mm, 12 * mm, f"Page {document.page}")
    canvas.restoreState()


def make_table(rows, widths):
    table = Table(rows, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111111")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cccccc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f4f4")]),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def build_report(path=None):
    data = load_data(path)
    total = len(data)
    type_counts = data["type"].value_counts()
    countries = split_values(data["country"])
    countries = countries[countries.ne("") & countries.str.casefold().ne("not given")].value_counts()
    categories = split_values(data["listed_in"])
    categories = categories[categories.ne("") & categories.str.casefold().ne("not given")].value_counts()
    ratings = data["rating"].replace("", "Missing").value_counts()
    release_years = data["release_year"].dropna()
    added = data["date_added"].dropna().dt.year.value_counts().sort_index()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleRed", parent=styles["Title"], textColor=colors.HexColor("#e50914"), alignment=TA_LEFT, fontSize=25, leading=30, spaceAfter=10))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], textColor=colors.HexColor("#e50914"), spaceBefore=10, spaceAfter=5))
    styles.add(ParagraphStyle(name="BodySmall", parent=styles["BodyText"], fontSize=9, leading=13, spaceAfter=5))
    doc = SimpleDocTemplate(str(ROOT / "Final_Report" / "Final_Report.pdf"), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=17 * mm, bottomMargin=20 * mm)
    story = [Paragraph("FRAME INDEX", styles["TitleRed"]), Paragraph("Executive Business Insights Report", styles["Heading1"]), Paragraph("Auspify Technologies | Project author: Mohamed Saajidh M.", styles["BodyText"]), Spacer(1, 6 * mm)]
    story += [Paragraph("Executive summary", styles["Section"]), Paragraph(f"The supplied catalogue contains <b>{total:,}</b> title rows. Movies account for <b>{int(type_counts.get('Movie', 0)):,}</b> ({type_counts.get('Movie', 0) / total:.1%}); TV Shows account for <b>{int(type_counts.get('TV Show', 0)):,}</b> ({type_counts.get('TV Show', 0) / total:.1%}). These figures describe catalogue representation, not viewing popularity, revenue, or profitability.", styles["BodySmall"])]
    story += [make_table([["Content type", "Titles", "Share"], *[[str(k), f"{int(v):,}", f"{v / total:.1%}"] for k, v in type_counts.items()]], [60 * mm, 50 * mm, 50 * mm]), Spacer(1, 5 * mm)]
    story += [Paragraph("Dataset quality", styles["Section"]), Paragraph(f"Records: {total:,}. Duplicate IDs: {int(data['show_id'].duplicated().sum()):,}. Empty country values: {int(data['country'].eq('').sum()):,}. The literal text `Not Given` is treated separately from blank values. No rows are removed by the analysis.", styles["BodySmall"]), PageBreak()]
    story += [Paragraph("Task 1 | Content portfolio", styles["Section"]), Paragraph("Movies make up the larger share of this snapshot. This describes the supplied catalogue only and does not establish audience preference.", styles["BodySmall"]), Paragraph("Task 2 | Global market representation", styles["Section"]), make_table([["Country", "Title associations"], *[[str(k), f"{int(v):,}"] for k, v in countries.head(10).items()]], [90 * mm, 70 * mm]), Paragraph("Country totals count title-country associations. Titles with several countries count once for each listed country. `Not Given` is excluded from the country ranking.", styles["BodySmall"]), PageBreak()]
    story += [Paragraph("Task 3 | Audience rating labels", styles["Section"]), make_table([["Rating label", "Titles"], *[[str(k), f"{int(v):,}"] for k, v in ratings.head(12).items()]], [90 * mm, 70 * mm]), Paragraph("Ratings describe labels attached to content and do not show actual viewer demographics. Missing ratings are listed separately.", styles["BodySmall"]), Paragraph("Task 4 | Growth and trends", styles["Section"]), Paragraph(f"Original release years range from {int(release_years.min()) if not release_years.empty else 'not available'} to {int(release_years.max()) if not release_years.empty else 'not available'}. Date-added counts are calculated separately by calendar year; release year is never used as a substitute for date added.", styles["BodySmall"]), make_table([["Year added", "Titles"], *[[str(k), f"{int(v):,}"] for k, v in added.tail(10).items()]], [90 * mm, 70 * mm]), PageBreak()]
    story += [Paragraph("Task 5 | Category representation", styles["Section"]), make_table([["Category", "Title associations"], *[[str(k), f"{int(v):,}"] for k, v in categories.head(12).items()]], [90 * mm, 70 * mm]), Paragraph("Category totals count title-category associations; a title may belong to multiple categories. The ranking is not a measure of popularity or commercial performance.", styles["BodySmall"]), Paragraph("Task 6 | Planning implications", styles["Section"]), Paragraph("Use the observed catalogue mix and country/category concentrations to frame further planning questions. Validate possible expansion or content gaps with viewing, audience, rights, and cost data. The supplied dataset cannot support claims about profitability, demand, or market share.", styles["BodySmall"]), Paragraph("KPI definitions", styles["Section"]), Paragraph("Catalogue titles = source rows with an ID. Content mix = titles of a type divided by all titles. Country representation = title-country associations. Category representation = title-category associations. Rating distribution = titles by recorded rating label. Release trend uses original release year; addition trend uses date_added.", styles["BodySmall"])]
    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return doc.filename


if __name__ == "__main__":
    print(build_report())
