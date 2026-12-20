"""Build the HawkerSmart statistics and purpose presentation."""

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

GREEN = RGBColor(0x14, 0x80, 0x4A)
GREEN_DARK = RGBColor(0x0F, 0x6B, 0x3C)
ORANGE = RGBColor(0xE0, 0x7A, 0x1F)
RED = RGBColor(0xC0, 0x39, 0x2B)
CREAM = RGBColor(0xF4, 0xF7, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x5F, 0x6B, 0x76)
CARD = RGBColor(0xFF, 0xFF, 0xFF)

W = Inches(13.333)
H = Inches(7.5)


def set_run(run, text, size, bold, color, font="Calibri"):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font


def add_text(slide, left, top, width, height, text, size, bold, color, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    p = frame.paragraphs[0]
    p.alignment = align
    set_run(p.add_run(), text, size, bold, color)
    return box


def fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(1, left, top, width, height)
    fill(shape, color)
    return shape


def footer(slide, page, total):
    add_text(
        slide,
        Inches(0.45),
        Inches(7.12),
        Inches(10.2),
        Inches(0.28),
        "HawkerSmart  ·  SDG 12 and SDG 13  ·  Practice project, not a national result",
        11,
        False,
        MUTED,
    )
    add_text(
        slide,
        Inches(11.4),
        Inches(7.12),
        Inches(1.5),
        Inches(0.28),
        f"{page} / {total}",
        11,
        False,
        MUTED,
        PP_ALIGN.RIGHT,
    )


def header(slide, kicker, title):
    rect(slide, 0, 0, W, Inches(1.35), GREEN_DARK)
    add_text(slide, Inches(0.5), Inches(0.16), Inches(12), Inches(0.3), kicker, 14, True, RGBColor(0xC8, 0xF5, 0xDC))
    add_text(slide, Inches(0.5), Inches(0.48), Inches(12.2), Inches(0.7), title, 30, True, WHITE)


def card(slide, left, top, width, height, value, label, color):
    shape = rect(slide, left, top, width, height, color)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.16)
    frame.margin_right = Inches(0.12)
    frame.margin_top = Inches(0.16)
    p = frame.paragraphs[0]
    set_run(p.add_run(), value, 26, True, WHITE)
    p2 = frame.add_paragraph()
    set_run(p2.add_run(), label, 13, False, WHITE)
    return shape


def bullet(slide, left, top, width, height, lines, size=18):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(lines):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.level = 0
        p.space_after = Pt(8)
        set_run(p.add_run(), line, size, False, INK)
    return box


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build():
    total = 12
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # 1 Title
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, GREEN_DARK)
    rect(s, 0, 0, Inches(0.28), H, ORANGE)
    add_text(s, Inches(0.7), Inches(1.35), Inches(11.5), Inches(0.4), "INTERNATIONAL CODING SHOWCASE 2026–2027", 16, True, RGBColor(0xC8, 0xF5, 0xDC))
    add_text(s, Inches(0.7), Inches(1.9), Inches(12), Inches(1.0), "HawkerSmart", 60, True, WHITE)
    add_text(s, Inches(0.7), Inches(3.0), Inches(11), Inches(0.55), "Predict  |  Prevent  |  Measure  |  Reward", 26, True, RGBColor(0xF6, 0xC4, 0x7A))
    add_text(s, Inches(0.7), Inches(3.8), Inches(11), Inches(1.1), "A Singapore hawker tool that uses past sales, weather, and the calendar\nto cook closer to what customers will buy.", 20, False, WHITE)
    add_text(s, Inches(0.7), Inches(5.4), Inches(11), Inches(0.8), "Main goal: UN SDG 12  Responsible Consumption and Production\nLinked goal: UN SDG 13  Climate Action", 18, False, RGBColor(0xE7, 0xF6, 0xEE))
    notes(s, "Open with your name and the motto. Say this project is about wasting less food at a hawker stall.")

    # 2 Inspiration
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "INTRODUCTION AND INSPIRATION", "The waste numbers point to one stall")
    bullet(
        s,
        Inches(0.55),
        Inches(1.7),
        Inches(7.4),
        Inches(4.6),
        [
            "Hawker food is part of daily life in Singapore.",
            "NEA lists hawker centres among the places that generate food waste.",
            "A stall often decides how much to cook from experience.",
            "Cook too much, and unsold food is thrown away.",
            "Singapore’s 2025 figures show that most food waste is still disposed of.",
        ],
        22,
    )
    shape = rect(s, Inches(8.2), Inches(1.85), Inches(4.5), Inches(4.4), GREEN)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.28)
    frame.margin_top = Inches(0.35)
    p = frame.paragraphs[0]
    set_run(p.add_run(), "The purpose", 18, True, RGBColor(0xC8, 0xF5, 0xDC))
    for line in [
        "Help one stall cook closer to real demand.",
        "Prevent food waste before the pot is full.",
        "Measure what was left, in plates and in kilograms.",
    ]:
        p2 = frame.add_paragraph()
        p2.space_before = Pt(14)
        set_run(p2.add_run(), line, 18, False, WHITE)
    footer(s, 2, total)
    notes(s, "This inspiration comes from the Singapore waste figures and the hawker stall. If you have your own true story, say that as well.")

    # 3 Big numbers
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "SINGAPORE STATISTICS  ·  2025", "Food waste is still a large pile")
    card(s, Inches(0.45), Inches(1.75), Inches(3.0), Inches(2.15), "790,000", "tonnes of food waste generated", GREEN)
    card(s, Inches(3.6), Inches(1.75), Inches(3.0), Inches(2.15), "649,000", "tonnes disposed of, not recycled", RED)
    card(s, Inches(6.75), Inches(1.75), Inches(3.0), Inches(2.15), "18%", "recycling rate, same since 2022", ORANGE)
    card(s, Inches(9.9), Inches(1.75), Inches(2.95), Inches(2.15), "about 11%", "of all waste generated in Singapore", GREEN_DARK)
    add_text(
        s,
        Inches(0.5),
        Inches(4.2),
        Inches(12.3),
        Inches(1.3),
        "About 4 in every 5 tonnes of food waste were disposed of. Recycling stayed at 18% even while the total rose from 784,000 tonnes in 2024 to 790,000 tonnes in 2025.",
        20,
        False,
        INK,
    )
    add_text(s, Inches(0.5), Inches(5.7), Inches(12.3), Inches(1.1), "Source: National Environment Agency, Food waste management page, statistics for 2021 to 2025.", 14, False, MUTED)
    footer(s, 3, total)
    notes(s, "Point at 649,000. That is the food that was not recycled.")

    # 4 Chart
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "FIVE-YEAR PICTURE", "Generated food waste stayed high")
    data = CategoryChartData()
    data.categories = ["2021", "2022", "2023", "2024", "2025"]
    data.add_series("Generated", (817, 813, 755, 784, 790))
    data.add_series("Disposed", (663, 667, 623, 646, 649))
    chart_shape = s.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(0.4),
        Inches(1.55),
        Inches(8.3),
        Inches(5.0),
        data,
    )
    chart = chart_shape.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    plot = chart.plots[0]
    plot.gap_width = 80
    series = chart.series
    series[0].format.fill.solid()
    series[0].format.fill.fore_color.rgb = GREEN
    series[1].format.fill.solid()
    series[1].format.fill.fore_color.rgb = ORANGE
    value_axis = chart.value_axis
    value_axis.has_title = True
    value_axis.axis_title.text_frame.paragraphs[0].text = "Thousand tonnes"
    add_text(s, Inches(8.8), Inches(1.9), Inches(4.1), Inches(4.4), "2021 was the high year for food waste generated: 817,000 tonnes.\n\n2023 fell to 755,000 tonnes.\n\n2024 and 2025 climbed again, to 784,000 and then 790,000 tonnes.\n\nThe recycling rate stayed at 18% from 2022 to 2025.", 16, False, INK)
    footer(s, 4, total)
    notes(s, "2021 was the highest generated year in this set. The drop in 2023 did not last. The recycling rate stayed at 18% from 2022 to 2025.")

    # 5 Scale
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "MAKING THE NUMBER REAL", "About two bowls of food, every person, every day")
    card(s, Inches(0.5), Inches(1.8), Inches(6.0), Inches(2.3), "2 bowls", "of food per person each day", GREEN)
    card(s, Inches(6.8), Inches(1.8), Inches(6.0), Inches(2.3), "44,400", "double-decker buses of weight", ORANGE)
    add_text(
        s,
        Inches(0.55),
        Inches(4.4),
        Inches(12.2),
        Inches(2.2),
        "NEA’s Say YES to Waste Less guide uses these pictures for about 646,000 tonnes of food waste disposed of. In 2025, Singapore disposed of 649,000 tonnes, almost the same amount.\n\nThe guide also says this waste comes from food makers, households, markets, hawker centres, supermarkets, and food courts.",
        18,
        False,
        INK,
    )
    footer(s, 5, total)
    notes(s, "Do not say the two bowls are a new 2025 calculation. They come from NEA’s guide for about 646,000 tonnes.")

    # 6 Impact
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "IMPACT", "Wasted food costs space, money, and resources")
    items = [
        (GREEN, "Resources", "The water, energy, and work used to grow and cook the food are wasted with it."),
        (ORANGE, "Money", "The money spent to buy that food is wasted too."),
        (RED, "Semakau Landfill", "More than half of Singapore’s only landfill is filled. At current disposal rates it was expected to run out of space by 2035."),
        (GREEN_DARK, "A dirtier waste stream", "NEA says poorly managed food waste can smell, attract pests, and spoil other recyclables."),
    ]
    for index, (color, title, body) in enumerate(items):
        top = Inches(1.6) + Inches(index * 1.3)
        rect(s, Inches(0.5), top, Inches(0.16), Inches(1.1), color)
        add_text(s, Inches(0.9), top, Inches(11.8), Inches(0.4), title, 20, True, color)
        add_text(s, Inches(0.9), top + Inches(0.4), Inches(11.8), Inches(0.7), body, 16, False, INK)
    footer(s, 6, total)
    notes(s, "Semakau fact is from the Ministry of Sustainability and the Environment, 9 January 2024. The national goal is a 30% cut per person per day in waste sent there by 2030.")

    # 7 Hawker link
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "FROM THE COUNTRY TO ONE STALL", "Hawkers are named in the waste story")
    bullet(
        s,
        Inches(0.55),
        Inches(1.7),
        Inches(12.2),
        Inches(4.8),
        [
            "NEA lists hawker centres with the places that generate food waste.",
            "A stall cannot see the national 790,000 tonnes while it is cooking lunch.",
            "It can see its own plates: how many it cooked, how many it sold, and how many were left.",
            "That stall-level choice is where HawkerSmart starts.",
            "Centre-wide kilograms are recorded separately, so the same food is not counted twice.",
        ],
        22,
    )
    footer(s, 7, total)
    notes(s, "This is the bridge from the national statistic to your app.")

    # 8 Purpose
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "PURPOSE", "Four jobs, tied to the waste numbers")
    jobs = [
        ("Predict", "Use past sales, the day, the weather, and the calendar to estimate demand."),
        ("Prevent", "Cook the suggested plates, and offer a smaller first rice portion."),
        ("Measure", "Record prepared and sold plates, then show unsold food and its estimated cost."),
        ("Reward", "In this phase, reward means food and money saved, not a points system."),
    ]
    for index, (title, body) in enumerate(jobs):
        left = Inches(0.4) + Inches((index % 4) * 3.2)
        shape = rect(s, left, Inches(1.8), Inches(3.05), Inches(4.5), WHITE)
        shape.line.color.rgb = GREEN
        frame = shape.text_frame
        frame.word_wrap = True
        frame.margin_left = Inches(0.16)
        frame.margin_top = Inches(0.2)
        p = frame.paragraphs[0]
        set_run(p.add_run(), str(index + 1), 16, True, ORANGE)
        p2 = frame.add_paragraph()
        set_run(p2.add_run(), title, 22, True, GREEN_DARK)
        p3 = frame.add_paragraph()
        p3.space_before = Pt(10)
        set_run(p3.add_run(), body, 15, False, INK)
    footer(s, 8, total)
    notes(s, "SDG 12 is the main goal: consume and produce with less waste. SDG 13 is the climate link, because wasted food also wastes energy.")

    # 9 Expected stall improvement
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "EXPECTED IMPROVEMENT  ·  ONE LUNCH", "An example, not a tested national result")
    add_text(s, Inches(0.5), Inches(1.5), Inches(12.3), Inches(0.7), "Suppose customers buy 100 plates. The old guess cooks 20% extra. HawkerSmart uses a 5% safety buffer.", 18, False, INK)
    headers = ["", "Old guess", "HawkerSmart"]
    rows = [
        ["Plates cooked", "120", "105"],
        ["Plates sold", "100", "100"],
        ["Plates wasted", "20", "5"],
        ["Share of cooked plates wasted", "16.7%", "4.8%"],
    ]
    table_shape = s.shapes.add_table(5, 3, Inches(0.7), Inches(2.3), Inches(7.4), Inches(3.3))
    table = table_shape.table
    table.columns[0].width = Inches(3.2)
    table.columns[1].width = Inches(2.1)
    table.columns[2].width = Inches(2.1)
    for col, text in enumerate(headers):
        cell = table.cell(0, col)
        cell.text = text
        cell.fill.solid()
        cell.fill.fore_color.rgb = GREEN_DARK
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(16)
                run.font.color.rgb = WHITE
                run.font.name = "Calibri"
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            cell = table.cell(r, c)
            cell.text = text
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r % 2 else RGBColor(0xE7, 0xF6, 0xEE)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER if c else PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.size = Pt(16)
                    run.font.bold = c == 2 and r == 3
                    run.font.color.rgb = GREEN_DARK if c == 2 and r == 3 else INK
                    run.font.name = "Calibri"
    shape = rect(s, Inches(8.4), Inches(2.3), Inches(4.4), Inches(3.3), GREEN)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.25)
    frame.margin_top = Inches(0.3)
    p = frame.paragraphs[0]
    set_run(p.add_run(), "15 fewer plates", 28, True, WHITE)
    p2 = frame.add_paragraph()
    p2.space_before = Pt(8)
    set_run(p2.add_run(), "wasted in this one example, if 100 plates really sell.", 18, False, WHITE)
    p3 = frame.add_paragraph()
    p3.space_before = Pt(12)
    set_run(p3.add_run(), "105 comes from 100 × 1.05, rounded up.", 16, False, RGBColor(0xC8, 0xF5, 0xDC))
    footer(s, 9, total)
    notes(s, "Say clearly that this is a worked example. The app has not been tested in a real stall yet.")

    # 10 Rice
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "EXPECTED IMPROVEMENT  ·  RICE", "A smaller first scoop, with more if asked")
    card(s, Inches(0.5), Inches(1.75), Inches(3.9), Inches(2.2), "150 g", "usual rice portion", GREEN_DARK)
    card(s, Inches(4.6), Inches(1.75), Inches(3.9), Inches(2.2), "120 g", "suggested first portion", GREEN)
    card(s, Inches(8.7), Inches(1.75), Inches(4.1), Inches(2.2), "2.4 kg", "less rice for 80 plates, if nobody asks for more", ORANGE)
    add_text(
        s,
        Inches(0.55),
        Inches(4.3),
        Inches(12.2),
        Inches(2.2),
        "80 plates × 30 grams = 2,400 grams, or 2.4 kg.\n\nThis is optional. It is not a rule. Some customers will ask for more rice, so the real saving can be smaller. Treat 2.4 kg as an estimate until a stall tests it.",
        20,
        False,
        INK,
    )
    footer(s, 10, total)
    notes(s, "NEA’s own guide tells people to ask for less rice or noodles if they cannot finish. This slide matches that idea.")

    # 11 What improvement means
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "WHAT IMPROVEMENT WOULD LOOK LIKE", "Small stall changes, not a claimed national cut")
    bullet(
        s,
        Inches(0.55),
        Inches(1.7),
        Inches(12.2),
        Inches(4.9),
        [
            "A stall cooks nearer to the predicted number, so fewer plates are left unsold.",
            "Staff can see waste the same day, instead of guessing at the end of the week.",
            "The owner can see the estimated cost of unsold food.",
            "The centre operator can record kilograms separately from stall plates.",
            "If many stalls prevent waste at the stove, less food has to be incinerated and sent toward Semakau.",
            "HawkerSmart does not claim it has already reduced Singapore’s 790,000 tonnes.",
        ],
        20,
    )
    footer(s, 11, total)
    notes(s, "The last line protects you. Do not promise a national saving you have not measured.")

    # 12 Sources
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "SOURCES", "The numbers come from public Singapore pages")
    bullet(
        s,
        Inches(0.55),
        Inches(1.55),
        Inches(12.2),
        Inches(4.7),
        [
            "NEA Food waste management: 2025 figures of 790,000 tonnes generated, 649,000 disposed, 140,000 recycled, 18% recycling, about 11% of total waste. https://www.nea.gov.sg/our-services/waste-management/3r-programmes-and-resources/food-waste-management",
            "NEA food guide: about 646,000 tonnes disposed of, shown as two bowls per person each day and 44,400 double-decker buses. Hawker centres are listed. https://www.nea.gov.sg/docs/default-source/envision/food-waste/nea_sytwl_foodhandyguide_final.pdf",
            "MSE, 9 January 2024: more than half of Semakau Landfill is filled, and at current rates it was expected to run out of space by 2035. https://www.mse.gov.sg/latest-news/written-reply-to-pq-on-extension-of-semakau-landfill-lifespan/",
            "NEA Say YES to Waste Less: national goal of 30% less waste sent to Semakau per person per day by 2030. https://www.nea.gov.sg/cgs/say-yes-to-waste-less",
        ],
        14,
    )
    add_text(s, Inches(0.55), Inches(6.35), Inches(12), Inches(0.5), "HawkerSmart  ·  Predict  |  Prevent  |  Measure  |  Reward", 18, True, GREEN_DARK)
    footer(s, 12, total)
    notes(s, "If a judge asks for a source, use this slide. The sample sales inside the app are practice data, not NEA data.")

    out = "HawkerSmart_presentation.pptx"
    prs.save(out)
    print(out)


if __name__ == "__main__":
    build()
