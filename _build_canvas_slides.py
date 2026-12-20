"""Build a pictorial HawkerSmart deck aligned to the Lean Canvas model."""

from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ASSETS = Path(r"C:\Users\murug\.cursor\projects\c-Personal-projects-hawkerSmart\assets")
OUT = Path(r"C:\Personal\projects\HawkerSmart_presentation.pptx")

GREEN = RGBColor(0x14, 0x80, 0x4A)
GREEN_DARK = RGBColor(0x0F, 0x6B, 0x3C)
ORANGE = RGBColor(0xE0, 0x7A, 0x1F)
RED = RGBColor(0xC0, 0x39, 0x2B)
CREAM = RGBColor(0xF7, 0xF4, 0xEC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x5F, 0x6B, 0x76)
PALE = RGBColor(0xE7, 0xF6, 0xEE)
GOLD = RGBColor(0xF6, 0xC4, 0x7A)

W = Inches(13.333)
H = Inches(7.5)
TOTAL = 16


def set_run(run, text, size, bold, color):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Calibri"


def add_text(slide, left, top, width, height, text, size, bold, color, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    p.alignment = align
    set_run(p.add_run(), text, size, bold, color)
    return box


def fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    fill(shape, color)
    return shape


def round_rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    fill(shape, color)
    return shape


def footer(slide, page):
    add_text(
        slide,
        Inches(0.4),
        Inches(7.14),
        Inches(10.4),
        Inches(0.26),
        "HawkerSmart  ·  Lean Canvas  ·  SDG 12 and SDG 13  ·  Practice project",
        11,
        False,
        MUTED,
    )
    add_text(slide, Inches(11.3), Inches(7.14), Inches(1.6), Inches(0.26), f"{page} / {TOTAL}", 11, False, MUTED, PP_ALIGN.RIGHT)


def header(slide, kicker, title):
    rect(slide, 0, 0, W, Inches(1.22), GREEN_DARK)
    rect(slide, 0, Inches(1.22), W, Inches(0.08), ORANGE)
    add_text(slide, Inches(0.42), Inches(0.12), Inches(12.2), Inches(0.28), kicker, 13, True, RGBColor(0xC8, 0xF5, 0xDC))
    add_text(slide, Inches(0.42), Inches(0.42), Inches(12.4), Inches(0.68), title, 28, True, WHITE)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def picture(slide, name, left, top, width, height):
    return slide.shapes.add_picture(str(ASSETS / name), left, top, width, height)


def card_text(shape, lines, title_size=16, body_size=13, title_color=GREEN_DARK, body_color=INK):
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.14)
    frame.margin_right = Inches(0.12)
    frame.margin_top = Inches(0.1)
    for index, (text, bold, size, color) in enumerate(lines):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.space_after = Pt(4)
        set_run(p.add_run(), text, size, bold, color)


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # 1 Title
    s = prs.slides.add_slide(blank)
    picture(s, "hawker_title.jpg", 0, 0, W, H)
    rect(s, 0, 0, Inches(7.15), H, GREEN_DARK)
    rect(s, Inches(7.15), 0, Inches(0.12), H, ORANGE)
    add_text(s, Inches(0.5), Inches(1.15), Inches(6.3), Inches(0.35), "INTERNATIONAL CODING SHOWCASE 2026–2027", 14, True, GOLD)
    add_text(s, Inches(0.5), Inches(1.65), Inches(6.3), Inches(0.9), "HawkerSmart", 48, True, WHITE)
    add_text(s, Inches(0.5), Inches(2.6), Inches(6.3), Inches(0.45), "Predict  |  Prevent  |  Measure  |  Reward", 20, True, GOLD)
    add_text(
        s,
        Inches(0.5),
        Inches(3.3),
        Inches(6.3),
        Inches(1.3),
        "A Lean Canvas for a Singapore hawker tool that cooks closer to real demand.",
        18,
        False,
        WHITE,
    )
    add_text(s, Inches(0.5), Inches(4.9), Inches(6.3), Inches(0.4), "SDG 12  Responsible Consumption and Production", 16, False, RGBColor(0xE7, 0xF6, 0xEE))
    add_text(s, Inches(0.5), Inches(5.35), Inches(6.3), Inches(0.4), "SDG 13  Climate Action", 16, False, RGBColor(0xE7, 0xF6, 0xEE))
    add_text(s, Inches(0.5), Inches(6.7), Inches(6.3), Inches(0.35), "Illustration, not a photograph of a real stall", 12, False, RGBColor(0xC8, 0xF5, 0xDC))
    notes(s, "Open with your name and the motto. Say the picture is an illustration.")

    # 2 Introduction
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "INTRODUCTION, INSPIRATION AND PURPOSE", "Hawker food is everyday life. Waste starts at the stove.")
    picture(s, "solution_stall.jpg", Inches(0.4), Inches(1.55), Inches(5.5), Inches(5.3))
    items = [
        ("Inspiration", "A stall often decides how much to cook from experience. Singapore’s waste numbers show why that guess matters."),
        ("Purpose", "Help one stall cook closer to real demand, prevent waste before the pot is full, and measure what was left."),
        ("Who it is for now", "Stall staff, the stall owner, and the hawker-centre operator."),
    ]
    for index, (title, body) in enumerate(items):
        top = Inches(1.6) + Inches(index * 1.7)
        shape = round_rect(s, Inches(6.15), top, Inches(6.7), Inches(1.52), WHITE)
        shape.line.color.rgb = GREEN
        add_text(s, Inches(6.35), top + Inches(0.12), Inches(6.3), Inches(0.35), title, 18, True, GREEN_DARK)
        add_text(s, Inches(6.35), top + Inches(0.5), Inches(6.3), Inches(0.9), body, 14, False, INK)
    footer(s, 2)
    notes(s, "If you have your own true inspiration story, say that as well. The picture is an illustration.")

    # 3 Problem
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  PROBLEM", "Too much food is cooked, served, or forecast")
    picture(s, "problem_cook.jpg", Inches(0.35), Inches(1.55), Inches(6.3), Inches(5.25))
    problems = [
        ("Overproduction", "A stall cooks extra plates, then throws away what nobody buys."),
        ("Oversized portions", "A full first scoop can leave rice that the customer cannot finish."),
        ("Poor forecasting", "Rain, holidays, and weekends change demand. A fixed guess misses that."),
    ]
    for index, (title, body) in enumerate(problems):
        top = Inches(1.6) + Inches(index * 1.7)
        round_rect(s, Inches(6.9), top, Inches(5.95), Inches(1.52), WHITE)
        rect(s, Inches(6.9), top, Inches(0.14), Inches(1.52), ORANGE if index != 1 else RED)
        add_text(s, Inches(7.25), top + Inches(0.15), Inches(5.4), Inches(0.35), title, 18, True, GREEN_DARK)
        add_text(s, Inches(7.25), top + Inches(0.55), Inches(5.4), Inches(0.8), body, 14, False, INK)
    footer(s, 3)
    notes(s, "Point to the leftover plates, then to the customer at the empty counter. Both mistakes matter.")

    # 4 Global impact
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  GLOBAL IMPACT", "Wasted food is a climate cost and a money cost")
    picture(s, "global_impact.jpg", Inches(0.3), Inches(1.5), Inches(6.0), Inches(5.35))
    stats = [
        (GREEN, "1.05 billion", "tonnes of food wasted in 2022"),
        (ORANGE, "8–10%", "of global greenhouse gas emissions from food loss and waste"),
        (RED, "about US$1 trillion", "estimated yearly cost of food loss and waste"),
    ]
    for index, (color, value, label) in enumerate(stats):
        top = Inches(1.55) + Inches(index * 1.7)
        shape = round_rect(s, Inches(6.5), top, Inches(6.35), Inches(1.52), color)
        frame = shape.text_frame
        frame.word_wrap = True
        frame.margin_left = Inches(0.22)
        frame.margin_top = Inches(0.18)
        p = frame.paragraphs[0]
        set_run(p.add_run(), value, 26, True, WHITE)
        p2 = frame.add_paragraph()
        set_run(p2.add_run(), label, 14, False, WHITE)
    footer(s, 4)
    notes(s, "These global figures are from UNEP’s Food Waste Index Report 2024. The 8–10% figure covers food loss and waste together.")

    # 5 Singapore impact
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  SINGAPORE IMPACT", "Singapore wastes food and imports most of what it eats")
    cards = [
        (GREEN, "790,000 t", "food waste generated in 2025"),
        (RED, "649,000 t", "disposed of, not recycled"),
        (ORANGE, "18%", "recycling rate, unchanged since 2022"),
        (GREEN_DARK, "about 11%", "of all waste generated"),
        (GREEN, "over 90%", "of Singapore’s food is imported"),
        (RED, "2035", "Semakau was expected to run out of space"),
    ]
    for index, (color, value, label) in enumerate(cards):
        left = Inches(0.4) + Inches((index % 3) * 4.25)
        top = Inches(1.55) + Inches((index // 3) * 2.15)
        shape = round_rect(s, left, top, Inches(4.05), Inches(1.95), color)
        frame = shape.text_frame
        frame.word_wrap = True
        frame.margin_left = Inches(0.2)
        frame.margin_top = Inches(0.28)
        p = frame.paragraphs[0]
        set_run(p.add_run(), value, 28, True, WHITE)
        p2 = frame.add_paragraph()
        set_run(p2.add_run(), label, 14, False, WHITE)
    add_text(s, Inches(0.45), Inches(6.05), Inches(12.4), Inches(0.85), "Sources: NEA food waste statistics for 2025, SFA for food imports, and MSE for the Semakau date. About 4 in every 5 tonnes of 2025 food waste were disposed of.", 14, False, INK)
    footer(s, 5)
    notes(s, "NEA gives the 2025 waste figures. SFA says Singapore imports more than 90% of its food. MSE said in January 2024 that Semakau was expected to run out of space by 2035.")

    # 6 Chart
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "SINGAPORE STATISTICS", "Generated food waste stayed high")
    data = CategoryChartData()
    data.categories = ["2021", "2022", "2023", "2024", "2025"]
    data.add_series("Generated", (817, 813, 755, 784, 790))
    data.add_series("Disposed", (663, 667, 623, 646, 649))
    chart = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.3), Inches(1.5), Inches(8.4), Inches(5.35), data).chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.series[0].format.fill.solid()
    chart.series[0].format.fill.fore_color.rgb = GREEN
    chart.series[1].format.fill.solid()
    chart.series[1].format.fill.fore_color.rgb = ORANGE
    chart.value_axis.has_title = True
    chart.value_axis.axis_title.text_frame.paragraphs[0].text = "Thousand tonnes"
    add_text(
        s,
        Inches(8.85),
        Inches(1.8),
        Inches(4.1),
        Inches(4.6),
        "2021 was the high year: 817,000 tonnes generated.\n\n2023 fell to 755,000 tonnes.\n\n2025 rose again to 790,000 tonnes.\n\nRecycling stayed at 18% from 2022 to 2025.",
        16,
        False,
        INK,
    )
    footer(s, 6)
    notes(s, "The drop in 2023 did not last. Source: NEA food waste statistics, 2021 to 2025.")

    # 7 Scale
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "MAKING THE NUMBER REAL", "About two bowls of food, every person, every day")
    picture(s, "rice_bowls.jpg", Inches(0.35), Inches(1.55), Inches(6.1), Inches(5.2))
    shape = round_rect(s, Inches(6.7), Inches(1.6), Inches(6.15), Inches(1.7), GREEN)
    frame = shape.text_frame
    frame.margin_left = Inches(0.22)
    frame.margin_top = Inches(0.22)
    set_run(frame.paragraphs[0].add_run(), "2 bowls", 28, True, WHITE)
    p = frame.add_paragraph()
    set_run(p.add_run(), "of food per person each day", 16, False, WHITE)
    shape = round_rect(s, Inches(6.7), Inches(3.5), Inches(6.15), Inches(1.7), ORANGE)
    frame = shape.text_frame
    frame.margin_left = Inches(0.22)
    frame.margin_top = Inches(0.22)
    set_run(frame.paragraphs[0].add_run(), "44,400", 28, True, WHITE)
    p = frame.add_paragraph()
    set_run(p.add_run(), "double-decker buses of weight", 16, False, WHITE)
    add_text(
        s,
        Inches(6.7),
        Inches(5.4),
        Inches(6.15),
        Inches(1.4),
        "NEA’s guide uses these pictures for about 646,000 tonnes disposed of. In 2025 the amount was 649,000 tonnes. The bowls here are an illustration.",
        14,
        False,
        INK,
    )
    footer(s, 7)
    notes(s, "Do not call the two bowls a new 2025 calculation. They come from NEA’s guide.")

    # 8 Canvas overview
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS", "The business model on one page")
    tiles = [
        ("Problem", "Overcooking, large portions, weak demand guesses"),
        ("Solution", "Forecast plates, suggest portions, record waste"),
        ("Customers", "Hawkers now. Food courts and canteens later"),
        ("Channels", "Direct demo, schools, food groups, online"),
        ("Revenue", "Proposed later: subscription and analytics"),
        ("Costs", "Build, host, support, and outreach"),
        ("Key metrics", "Plates cooked, sold, left, and kilograms"),
        ("ROI", "Less food bought, less waste. Estimate only"),
        ("SDG", "SDG 12 first, with SDG 13 as the climate link"),
    ]
    for index, (title, body) in enumerate(tiles):
        left = Inches(0.35) + Inches((index % 3) * 4.3)
        top = Inches(1.5) + Inches((index // 3) * 1.8)
        shape = round_rect(s, left, top, Inches(4.1), Inches(1.62), WHITE)
        shape.line.color.rgb = GREEN
        add_text(s, left + Inches(0.16), top + Inches(0.12), Inches(3.8), Inches(0.35), title, 16, True, ORANGE)
        add_text(s, left + Inches(0.16), top + Inches(0.52), Inches(3.8), Inches(0.95), body, 13, False, INK)
    footer(s, 8)
    notes(s, "This page follows the Lean Canvas file. Revenue and wider customers are a proposed model, not what the prototype already does.")

    # 9 Solution
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  SOLUTION", "Forecast demand, then cook and measure")
    picture(s, "solution_stall.jpg", Inches(0.3), Inches(1.5), Inches(5.3), Inches(5.3))
    jobs = [
        ("1  Predict", "Use past sales, the day, weather, and the calendar."),
        ("2  Prevent", "Suggest plates to cook, and a smaller first rice portion."),
        ("3  Measure", "Record cooked and sold plates, unsold food, and cost."),
        ("4  Reward", "In this phase, reward means food and money saved."),
    ]
    for index, (title, body) in enumerate(jobs):
        top = Inches(1.5) + Inches(index * 1.3)
        round_rect(s, Inches(5.85), top, Inches(7.05), Inches(1.18), WHITE)
        add_text(s, Inches(6.05), top + Inches(0.12), Inches(6.7), Inches(0.32), title, 16, True, GREEN_DARK)
        add_text(s, Inches(6.05), top + Inches(0.48), Inches(6.7), Inches(0.55), body, 14, False, INK)
    footer(s, 9)
    notes(s, "The current app is a local prototype. It reads public weather and holiday reports. It does not use a database.")

    # 10 Customers and channels
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  CUSTOMERS AND CHANNELS", "Start with one hawker stall, then widen the circle")
    add_text(s, Inches(0.45), Inches(1.45), Inches(6), Inches(0.35), "Customer segments", 18, True, GREEN_DARK)
    customers = [
        ("Now", "Hawker stall staff, stall owners, centre operators"),
        ("Next", "Food courts and school canteens"),
        ("Later", "Restaurants and caterers"),
    ]
    for index, (title, body) in enumerate(customers):
        top = Inches(1.95) + Inches(index * 1.5)
        shape = round_rect(s, Inches(0.4), top, Inches(6.2), Inches(1.35), GREEN if index == 0 else WHITE)
        color_title = WHITE if index == 0 else GREEN_DARK
        color_body = WHITE if index == 0 else INK
        add_text(s, Inches(0.6), top + Inches(0.15), Inches(5.8), Inches(0.32), title, 16, True, color_title)
        add_text(s, Inches(0.6), top + Inches(0.55), Inches(5.8), Inches(0.6), body, 14, False, color_body)
    add_text(s, Inches(7.0), Inches(1.45), Inches(5.8), Inches(0.35), "Channels", 18, True, GREEN_DARK)
    channels = ["Direct demonstration of the app", "Schools and sustainability programmes", "Hawker and food associations", "Online sharing of the prototype"]
    for index, text in enumerate(channels):
        top = Inches(1.95) + Inches(index * 1.15)
        round_rect(s, Inches(6.95), top, Inches(5.9), Inches(1.02), WHITE)
        add_text(s, Inches(7.15), top + Inches(0.28), Inches(5.5), Inches(0.5), text, 15, False, INK)
    footer(s, 10)
    notes(s, "Say clearly that the prototype is for a hawker stall today. The wider segments are the canvas plan.")

    # 11 Revenue cost ROI
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  REVENUE, COST AND ROI", "A proposed model, and a stall saving that is still an estimate")
    blocks = [
        (GREEN, "Revenue later", "Subscriptions, analytics, and licences for larger operators. The student prototype does not charge anyone."),
        (ORANGE, "Costs", "Building the tool, hosting, maintenance, support, and outreach. The current app runs locally and reads public weather."),
        (GREEN_DARK, "Expected ROI", "A stall may buy less extra food and throw away less. Profit is not measured yet."),
    ]
    for index, (color, title, body) in enumerate(blocks):
        left = Inches(0.35) + Inches(index * 4.3)
        shape = round_rect(s, left, Inches(1.55), Inches(4.1), Inches(3.15), color)
        frame = shape.text_frame
        frame.word_wrap = True
        frame.margin_left = Inches(0.18)
        frame.margin_top = Inches(0.2)
        set_run(frame.paragraphs[0].add_run(), title, 18, True, WHITE)
        p = frame.add_paragraph()
        p.space_before = Pt(10)
        set_run(p.add_run(), body, 14, False, WHITE)
    add_text(
        s,
        Inches(0.45),
        Inches(4.95),
        Inches(12.4),
        Inches(1.8),
        "Worked example, not a tested result: if 100 plates sell, cooking 120 leaves 20 unsold. Cooking 105 leaves 5. That is 15 fewer wasted plates in this one lunch, if 100 plates really sell.",
        16,
        False,
        INK,
    )
    footer(s, 11)
    notes(s, "Do not say the app already earns subscription income. The 15-plate saving is an example.")

    # 12 Expected lunch
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "EXPECTED IMPROVEMENT  ·  ONE LUNCH", "An example, not a tested national result")
    add_text(s, Inches(0.45), Inches(1.45), Inches(12.3), Inches(0.45), "Customers buy 100 plates. The old guess cooks 20% extra. HawkerSmart uses a 5% safety buffer.", 16, False, INK)
    headers = ["", "Old guess", "HawkerSmart"]
    rows = [
        ["Plates cooked", "120", "105"],
        ["Plates sold", "100", "100"],
        ["Plates wasted", "20", "5"],
        ["Share wasted", "16.7%", "4.8%"],
    ]
    table = s.shapes.add_table(5, 3, Inches(0.5), Inches(2.1), Inches(7.6), Inches(4.3)).table
    table.columns[0].width = Inches(2.8)
    table.columns[1].width = Inches(2.4)
    table.columns[2].width = Inches(2.4)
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
            cell.fill.fore_color.rgb = WHITE if r % 2 else PALE
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER if c else PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.size = Pt(16)
                    run.font.bold = c == 2 and r == 3
                    run.font.color.rgb = GREEN_DARK if c == 2 and r == 3 else INK
                    run.font.name = "Calibri"
    shape = round_rect(s, Inches(8.4), Inches(2.1), Inches(4.45), Inches(4.3), GREEN)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.25)
    frame.margin_top = Inches(0.4)
    set_run(frame.paragraphs[0].add_run(), "15 fewer plates", 28, True, WHITE)
    p = frame.add_paragraph()
    p.space_before = Pt(12)
    set_run(p.add_run(), "wasted in this example, if 100 plates really sell.", 16, False, WHITE)
    p = frame.add_paragraph()
    p.space_before = Pt(14)
    set_run(p.add_run(), "105 comes from 100 × 1.05, rounded up.", 14, False, RGBColor(0xC8, 0xF5, 0xDC))
    footer(s, 12)
    notes(s, "Say this is a worked example. The app has not been tested in a real stall yet.")

    # 13 Rice
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "EXPECTED IMPROVEMENT  ·  RICE", "A smaller first scoop, with more if asked")
    picture(s, "rice_bowls.jpg", Inches(0.3), Inches(1.5), Inches(5.6), Inches(5.25))
    cards = [("150 g", "usual rice portion", GREEN_DARK), ("120 g", "suggested first portion", GREEN), ("2.4 kg", "less rice for 80 plates, if nobody asks for more", ORANGE)]
    for index, (value, label, color) in enumerate(cards):
        top = Inches(1.55) + Inches(index * 1.45)
        shape = round_rect(s, Inches(6.15), top, Inches(6.7), Inches(1.3), color)
        frame = shape.text_frame
        frame.margin_left = Inches(0.22)
        frame.margin_top = Inches(0.16)
        set_run(frame.paragraphs[0].add_run(), value, 24, True, WHITE)
        p = frame.add_paragraph()
        set_run(p.add_run(), label, 14, False, WHITE)
    add_text(s, Inches(6.15), Inches(6.0), Inches(6.7), Inches(0.9), "80 × 30 g = 2.4 kg. This is optional. Treat it as an estimate until a stall tests it.", 13, False, INK)
    footer(s, 13)
    notes(s, "NEA’s guide tells people to ask for less rice if they cannot finish. The saving can be smaller if customers ask for more.")

    # 14 Impact picture + SDG
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "SDG ALIGNMENT AND LAND IMPACT", "Less wasted food supports SDG 12 and SDG 13")
    picture(s, "semakau.jpg", Inches(0.3), Inches(1.48), Inches(6.3), Inches(4.85))
    add_text(s, Inches(0.4), Inches(6.4), Inches(6.1), Inches(0.32), "Illustration of limited landfill space", 12, False, MUTED)
    points = [
        ("SDG 12", "Cook and serve closer to what people will eat. Target 12.3 asks the world to cut food waste."),
        ("SDG 13", "Wasted food also wastes the energy used to grow, import, and cook it."),
        ("Semakau", "More than half of Singapore’s only landfill is filled. Food waste that is not recycled is incinerated, and the ash goes there."),
    ]
    for index, (title, body) in enumerate(points):
        top = Inches(1.55) + Inches(index * 1.7)
        round_rect(s, Inches(6.85), top, Inches(6.05), Inches(1.55), WHITE)
        add_text(s, Inches(7.05), top + Inches(0.12), Inches(5.7), Inches(0.32), title, 16, True, GREEN_DARK)
        add_text(s, Inches(7.05), top + Inches(0.5), Inches(5.7), Inches(0.9), body, 13, False, INK)
    footer(s, 14)
    notes(s, "The landfill picture is an illustration. The Semakau fact is from MSE, 9 January 2024.")

    # 15 Roadmap
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "LEAN CANVAS  ·  ROADMAP", "Prototype, then pilot, then more stalls")
    steps = [
        ("1", "Prototype", "The current app: predict, prevent, measure, and save CSV records."),
        ("2", "Pilot", "Test with one real stall and compare cooked, sold, and wasted plates."),
        ("3", "Multi-stall", "Add more stalls in one centre and keep centre kilograms separate."),
        ("4", "Scale-up", "Only after a pilot, consider food courts, canteens, and a paid model."),
    ]
    for index, (num, title, body) in enumerate(steps):
        left = Inches(0.35) + Inches(index * 3.25)
        round_rect(s, left, Inches(1.7), Inches(3.05), Inches(4.5), WHITE)
        circle = s.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(1.05), Inches(2.0), Inches(0.9), Inches(0.9))
        fill(circle, GREEN if index == 0 else ORANGE)
        frame = circle.text_frame
        frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        set_run(frame.paragraphs[0].add_run(), num, 22, True, WHITE)
        add_text(s, left + Inches(0.15), Inches(3.1), Inches(2.75), Inches(0.5), title, 18, True, GREEN_DARK, PP_ALIGN.CENTER)
        add_text(s, left + Inches(0.18), Inches(3.7), Inches(2.7), Inches(2.1), body, 13, False, INK, PP_ALIGN.CENTER)
    footer(s, 15)
    notes(s, "The project is at the prototype step. Do not say a pilot has already happened.")

    # 16 Sources
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, CREAM)
    header(s, "SOURCES", "The numbers come from public pages")
    sources = [
        "NEA Food waste management, 2021–2025. 2025: 790,000 tonnes generated, 649,000 disposed, 18% recycled, about 11% of total waste.",
        "NEA Say YES to Waste Less food guide. About 646,000 tonnes disposed of, shown as two bowls a day and 44,400 double-decker buses.",
        "MSE, 9 January 2024. More than half of Semakau Landfill is filled. At current rates it was expected to run out of space by 2035.",
        "SFA. Singapore imports more than 90% of its food.",
        "UNEP Food Waste Index Report 2024. 1.05 billion tonnes wasted in 2022. Food loss and waste: 8–10% of global greenhouse gases, about US$1 trillion a year.",
        "Pictures in this deck are illustrations generated for the slides. They are not photographs of a real stall or of Semakau.",
    ]
    for index, text in enumerate(sources):
        top = Inches(1.45) + Inches(index * 0.88)
        round_rect(s, Inches(0.4), top, Inches(12.5), Inches(0.78), WHITE)
        add_text(s, Inches(0.55), top + Inches(0.12), Inches(12.2), Inches(0.55), text, 13, False, INK)
    footer(s, 16)
    notes(s, "If a judge asks for a source, use this slide. Sample sales in the app are practice data, not NEA data.")

    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
