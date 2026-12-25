"""Build the Finance Staff user manual PDF."""
from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    CondPageBreak,
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "manual_images"
OUTPUT = ROOT / "GCF_Finance_Staff_User_Manual.pdf"

GREEN = HexColor("#174e3b")
GREEN_MID = HexColor("#2f6b52")
GREEN_SOFT = HexColor("#e7f0ea")
CREAM = HexColor("#f7f4ee")
INK = HexColor("#1d2a24")
MUTED = HexColor("#5b675f")
RULE = HexColor("#d5ddd6")
GOLD = HexColor("#b0893e")


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CoverKicker", fontName="Times-Bold", fontSize=11, leading=14,
        textColor=GOLD, alignment=TA_CENTER, tracking=1.2, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="CoverTitle", fontName="Times-Bold", fontSize=28, leading=32,
        textColor=GREEN, alignment=TA_CENTER, spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="CoverSub", fontName="Times-Roman", fontSize=13, leading=18,
        textColor=GREEN_MID, alignment=TA_CENTER, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="H1", fontName="Times-Bold", fontSize=18, leading=22,
        textColor=GREEN, spaceBefore=4, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="H2", fontName="Times-Bold", fontSize=13.5, leading=17,
        textColor=GREEN_MID, spaceBefore=12, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="H3", fontName="Times-Bold", fontSize=11.5, leading=15,
        textColor=INK, spaceBefore=8, spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="Body", fontName="Times-Roman", fontSize=10.5, leading=14.5,
        textColor=INK, alignment=TA_JUSTIFY, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="BulletBody", fontName="Times-Roman", fontSize=10.5, leading=14.5,
        textColor=INK, leftIndent=0, spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="Caption", fontName="Times-Italic", fontSize=9, leading=12,
        textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="Note", fontName="Times-Roman", fontSize=10, leading=13.5,
        textColor=INK, alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        name="TOCEntry", fontName="Times-Roman", fontSize=11.5, leading=18,
        textColor=INK,
    ))
    styles.add(ParagraphStyle(
        name="Footer", fontName="Times-Roman", fontSize=8.5, leading=10,
        textColor=MUTED,
    ))
    styles.add(ParagraphStyle(
        name="TableHead", fontName="Times-Bold", fontSize=9.5, leading=12,
        textColor=white,
    ))
    styles.add(ParagraphStyle(
        name="TableCell", fontName="Times-Roman", fontSize=9.5, leading=12.5,
        textColor=INK,
    ))
    styles.add(ParagraphStyle(
        name="Step", fontName="Times-Roman", fontSize=10.5, leading=14.5,
        textColor=INK, leftIndent=12, spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="CodeBlock", fontName="Courier", fontSize=8, leading=11,
        textColor=INK, backColor=CREAM, leftIndent=4, rightIndent=4,
        spaceBefore=2, spaceAfter=8,
    ))
    return styles


STYLES = make_styles()


def header_footer(canvas, doc):
    canvas.saveState()
    if doc.page == 1:
        canvas.restoreState()
        return
    canvas.setFillColor(GREEN)
    canvas.rect(0, letter[1] - 32, letter[0], 32, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Times-Bold", 9)
    canvas.drawString(0.7 * inch, letter[1] - 20, "Grace Christian Fellowship")
    canvas.setFont("Times-Roman", 9)
    canvas.drawRightString(letter[0] - 0.7 * inch, letter[1] - 20, "Finance Staff User Manual")
    canvas.setFillColor(GREEN)
    canvas.rect(0, 0, letter[0], 28, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Times-Roman", 8.5)
    canvas.drawString(0.7 * inch, 12, "finance.gcf-pa.org")
    canvas.drawRightString(letter[0] - 0.7 * inch, 12, f"Page {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(CREAM)
    canvas.rect(0, 0, letter[0], letter[1], fill=1, stroke=0)
    canvas.setFillColor(GREEN)
    canvas.rect(0, letter[1] - 18, letter[0], 18, fill=1, stroke=0)
    canvas.rect(0, 0, letter[0], 54, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Times-Roman", 9)
    canvas.drawCentredString(letter[0] / 2, 24, "Internal use  ·  Finance Staff")
    canvas.restoreState()


def screenshot(name, max_width=7.1 * inch, max_height=5.6 * inch):
    path = IMAGES / name
    img = Image(str(path))
    scale = min(max_width / img.imageWidth, max_height / img.imageHeight)
    img.drawWidth = img.imageWidth * scale
    img.drawHeight = img.imageHeight * scale
    img.hAlign = "CENTER"
    return img


def figure(name, caption, max_height=5.6 * inch):
    return KeepTogether([
        screenshot(name, max_height=max_height),
        Paragraph(caption, STYLES["Caption"]),
    ])


def note(text):
    data = [[Paragraph(text, STYLES["Note"])]]
    table = Table(data, colWidths=[7.1 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GREEN_SOFT),
        ("BOX", (0, 0), (-1, -1), 0.6, GREEN_MID),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return KeepTogether([Spacer(1, 4), table, Spacer(1, 10)])


def field_table(rows, left="Field", right="What to enter"):
    head = [
        Paragraph(left, STYLES["TableHead"]),
        Paragraph(right, STYLES["TableHead"]),
    ]
    data = [head]
    for field, detail in rows:
        data.append([
            Paragraph(field, STYLES["TableCell"]),
            Paragraph(detail, STYLES["TableCell"]),
        ])
    table = Table(data, colWidths=[1.8 * inch, 5.3 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN),
        ("BACKGROUND", (0, 1), (-1, -1), white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, CREAM]),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def bullets(items):
    flow = []
    for item in items:
        flow.append(ListItem(Paragraph(item, STYLES["BulletBody"]), leftIndent=12, bulletColor=GREEN))
    return ListFlowable(flow, bulletType="bullet", start="•", leftIndent=18, spaceAfter=8)


def steps(items):
    flow = []
    for index, item in enumerate(items, start=1):
        flow.append(Paragraph(f"<b>{index}.</b>  {item}", STYLES["Step"]))
    flow.append(Spacer(1, 6))
    return flow


def heading(text, style="H2"):
    return KeepTogether([
        CondPageBreak(130),
        Paragraph(text, STYLES[style]),
    ])


def build():
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=letter,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.55 * inch,
        title="GCF Finance Staff User Manual",
        author="Grace Christian Fellowship",
        subject="How Finance Staff enter people, record contributions, and print contribution letters",
    )
    story = []

    # Cover
    story.append(Spacer(1, 1.35 * inch))
    logo = Image(str(IMAGES / "logo.png"), width=1.35 * inch, height=1.63 * inch)
    logo.hAlign = "CENTER"
    story.append(logo)
    story.append(Spacer(1, 0.28 * inch))
    story.append(Paragraph("GRACE CHRISTIAN FELLOWSHIP", STYLES["CoverKicker"]))
    story.append(Paragraph("Finance Staff<br/>User Manual", STYLES["CoverTitle"]))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph(
        "How to enter people, record contributions,<br/>and print contribution letter PDFs",
        STYLES["CoverSub"],
    ))
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("Finance and Giving Portal", STYLES["CoverSub"]))
    story.append(Paragraph("https://finance.gcf-pa.org", STYLES["CoverSub"]))
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph("For Finance Staff users", STYLES["CoverSub"]))
    story.append(PageBreak())

    # Contents
    story.append(Paragraph("Contents", STYLES["H1"]))
    toc = [
        "1.  Getting started",
        "2.  Entering people",
        "3.  Entering contributions",
        "4.  Printing contribution letter PDFs",
        "5.  Quick reference",
    ]
    for line in toc:
        story.append(Paragraph(line, STYLES["TOCEntry"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "This manual is written for Finance Staff. Screenshots use sample records so you can see each screen. "
        "Your live portal will show the church’s real people and gifts.",
        STYLES["Body"],
    ))
    story.append(note(
        "<b>Keep giving records private.</b> Sign out when you leave the computer. "
        "Do not share your password. Contribution letters contain donor names, addresses, and gift amounts."
    ))

    # 1. Getting started
    story.append(Paragraph("1. Getting started", STYLES["H1"]))
    story.append(Paragraph(
        "Open the Finance and Giving Portal at <b>https://finance.gcf-pa.org</b>. "
        "Sign in with the email address or username and password issued to you. "
        "If you do not yet have an account, use Sign Up and wait for an administrator to approve the request.",
        STYLES["Body"],
    ))
    story.append(figure("01_login.png", "Figure 1. Sign-in screen for the Finance and Giving Portal.", max_height=4.4 * inch))
    story.extend(steps([
        "Go to https://finance.gcf-pa.org.",
        "Enter your email address or username.",
        "Enter your password.",
        "Click <b>Sign in</b>.",
    ]))
    story.append(Paragraph(
        "After you sign in, the Overview page shows year-to-date giving, the number of people records, "
        "the open fiscal year, and your role. The left sidebar is how you move between tasks.",
        STYLES["Body"],
    ))
    story.append(figure("02_overview.png", "Figure 2. Overview page after a Finance Staff sign-in.", max_height=4.6 * inch))
    story.append(heading("Sidebar for Finance Staff"))
    story.append(field_table([
        ("Overview", "Dashboard totals and shortcuts."),
        ("People", "Add, search, edit, and import contributor records."),
        ("Contributions", "Record, review, import, reconcile, void, or delete gifts."),
        ("Sub-funds", "Create the beneficiaries used when a gift is split."),
        ("Reports", "Review totals and download contribution letter PDFs."),
        ("Utilities", "Helpers that prepare CSV files from bank downloads."),
        ("Help", "Short reminders and a form for sending feedback."),
    ], left="Menu", right="Use it to"))
    story.append(Spacer(1, 8))
    story.append(note(
        "<b>Idle timeout.</b> The portal signs you out after 10 minutes of inactivity. "
        "Save your work before you step away. When you finish, click <b>Sign out</b> in the top-right corner."
    ))
    story.append(Paragraph(
        "Finance Staff can manage people, contributions, sub-funds, reports, and letters. "
        "User accounts, fiscal-year close, church settings, backups, and the audit log are handled by an administrator.",
        STYLES["Body"],
    ))

    # 2. People
    story.append(Paragraph("2. Entering people", STYLES["H1"]))
    story.append(Paragraph(
        "Every contribution must belong to a person in the directory. Add the person first, then record gifts. "
        "A complete mailing address is especially important, because contribution letters print the name and address from this record.",
        STYLES["Body"],
    ))
    story.append(heading("Find a person"))
    story.append(Paragraph(
        "Open <b>People</b> in the sidebar. Use the search box to look up a name, email address, record number, or relationship. "
        "Click a column heading to sort the list. An <b>R</b> mark next to a name means that person is linked to someone else.",
        STYLES["Body"],
    ))
    story.append(figure("03_people.png", "Figure 3. People directory with search, Import CSV, and Add person.", max_height=3.8 * inch))

    story.append(heading("Add a person"))
    story.extend(steps([
        "Open <b>People</b>.",
        "Click <b>+ Add person</b>.",
        "Enter the required fields: first name, last name, and member type.",
        "Enter phone, email, and the mailing address if you have them.",
        "If this person shares giving with a spouse or household member, enter the related record numbers in Relationship.",
        "Click <b>Save person</b>.",
    ]))
    story.append(figure("04_add_person.png", "Figure 4. Add person form. The record number is assigned when the record is saved.", max_height=5.5 * inch))
    story.append(Paragraph("Person fields", STYLES["H3"]))
    story.append(field_table([
        ("Record number", "Assigned automatically when you save. Numbers start at 1001 and stay with that person."),
        ("First name", "Required."),
        ("Last name", "Required."),
        ("Member type", "Required. Choose Member or Non-member."),
        ("Phone", "Optional."),
        ("Email", "Optional. Useful when two people share the same name."),
        ("Address line 1", "Street address. Needed for a mailable contribution letter."),
        ("Address line 2", "Apartment, suite, or other second line. Optional."),
        ("City", "City for the mailing address."),
        ("State", "Two-letter code, such as PA. You can type the code or pick it from the list."),
        ("ZIP code", "Five digits, or ZIP+4 as 12345-6789."),
        ("Relationship", "Optional. Letters, numbers, commas, and spaces. List related people by record number, for example 1002, 1003."),
    ]))
    story.append(Spacer(1, 8))
    story.append(note(
        "<b>Record numbers.</b> After you save a new person, open the record again if you need the assigned number. "
        "You will use that number when you search for the contributor on the Record contribution screen, "
        "and when you link household members."
    ))

    story.append(heading("Edit a person"))
    story.extend(steps([
        "Open <b>People</b> and find the person.",
        "Click <b>Edit</b>.",
        "Update the fields that changed.",
        "Enter a <b>Reason for this change</b>. The portal requires a short explanation for every edit.",
        "Click <b>Save person</b>.",
    ]))
    story.append(Paragraph(
        "The record number cannot be changed. If a person has moved, update the address before you print letters.",
        STYLES["Body"],
    ))

    story.append(heading("Delete a person"))
    story.append(Paragraph(
        "Click <b>Delete</b> only when the person has no contribution records. The portal asks you to confirm and to enter a reason. "
        "If gifts already exist, the person cannot be deleted. Correct or reassign those gifts first, or leave the person in the directory.",
        STYLES["Body"],
    ))

    story.append(heading("Import people from a CSV file"))
    story.append(Paragraph(
        "Use Import CSV when you have many names in Excel or Google Sheets. Save the spreadsheet as a CSV file before you upload it.",
        STYLES["Body"],
    ))
    story.extend(steps([
        "Open <b>People</b> and click <b>Import CSV</b>.",
        "Click <b>Download CSV template</b> if you need the column headings.",
        "Choose the CSV file and click <b>Import people</b>.",
        "If any row matches a person already in the portal, review the confirmation screen before you save the updates.",
        "Read the import report. Successful rows are saved. Failed rows can be downloaded, corrected, and imported again.",
    ]))
    story.append(figure("05_people_import.png", "Figure 5. Import people screen with the CSV template link.", max_height=3.4 * inch))
    story.append(Paragraph(
        "The CSV columns are: <b>first_name, last_name, member_type, email, phone, address_line1, address_line2, city, state, zip_code, relationship</b>. "
        "Member type must be Member or Non-member. State must be a two-letter code.",
        STYLES["Body"],
    ))
    story.append(Paragraph("Example:", STYLES["H3"]))
    story.append(Paragraph(
        "first_name,last_name,member_type,email,phone,address_line1,address_line2,city,state,zip_code<br/>"
        "Ada,Member,Member,ada@example.org,555-0100,100 Fellowship Way,,Sampletown,PA,19000<br/>"
        "Ben,Visitor,Non-member,ben@example.org,555-0101,12 Main St,Apt 2B,Bethlehem,PA,18017",
        STYLES["CodeBlock"],
    ))
    story.append(Spacer(1, 8))
    story.append(note(
        "<b>Matching records.</b> If a CSV row matches someone already in the portal, blank portal fields are filled from the CSV. "
        "A blank CSV cell leaves the portal value unchanged. When both sides have a value, the CSV value replaces the portal value. "
        "Review the confirmation list carefully before you click Update existing people."
    ))

    # 3. Contributions
    story.append(Paragraph("3. Entering contributions", STYLES["H1"]))
    story.append(Paragraph(
        "Record each gift against the person who gave it. The contributor must already exist under People. "
        "The gift date must fall inside an open fiscal year.",
        STYLES["Body"],
    ))
    story.append(figure("06_contributions.png", "Figure 6. Contributions list with Record contribution and Import CSV.", max_height=3.3 * inch))

    story.append(heading("Record a contribution"))
    story.extend(steps([
        "Open <b>Contributions</b> and click <b>+ Record contribution</b>. You can also use <b>+ Record contribution</b> on Overview.",
        "In Contributor, type a name or record number and select the matching person from the list.",
        "Confirm the fiscal year and the gift date.",
        "Enter the total gift amount.",
        "Choose the payment method: Check, Cash, Online, or Other.",
        "If the method is Check, you may enter the check number. For other methods the reference field is optional.",
        "Assign the gift to one or more funds. Fund amounts must add up to the total gift.",
        "If a fund should be shared among beneficiaries, add sub-funds. Sub-fund amounts must add up to that fund’s amount.",
        "Wait until the allocation bar says <b>Fully allocated</b>.",
        "Add an optional note, then click <b>Save contribution</b>.",
    ]))
    story.append(figure(
        "07_record_contribution.png",
        "Figure 7. Record contribution form. Search for the person, enter the total, and allocate every dollar to a fund.",
        max_height=5.7 * inch,
    ))
    story.append(heading("Contribution fields", "H3"))
    story.append(field_table([
        ("Contributor", "Required. Search by first, middle, or last name, or by record number. Click the matching person."),
        ("Fiscal year", "Required. Only an open year can receive new gifts."),
        ("Date", "Required. The date must fall within the selected fiscal year."),
        ("Total gift amount", "Required. Enter dollars and cents, such as 75.00."),
        ("Payment method", "Required. Check, Cash, Online, or Other."),
        ("Check number / reference", "Optional. The label changes with the payment method."),
        ("Fund and amount", "Required. Choose General Fund, Missions Fund, Building Fund, Benevolence Fund, or another active fund."),
        ("Sub-fund / beneficiary", "Optional. Use this when part of a fund gift is designated for a named beneficiary."),
        ("Note", "Optional. A short comment about the gift."),
    ]))
    story.append(Spacer(1, 8))
    story.append(heading("Split a gift across funds"))
    story.append(Paragraph(
        "A single check can support more than one fund. Enter the full amount in Total gift amount, then use <b>+ Add main fund</b> "
        "for each additional fund. Example: a $100.00 gift can be $70.00 to General Fund and $30.00 to Missions Fund. "
        "The portal will not save the gift until the fund amounts equal the total.",
        STYLES["Body"],
    ))
    story.append(Paragraph(
        "If a fund has beneficiaries, click <b>+ Add sub-fund</b>, choose the sub-fund, and enter that line’s amount. "
        "The sub-fund amounts must add up to the fund amount. Finance Staff maintain the sub-fund list under <b>Sub-funds</b> in the sidebar. "
        "Create a missing sub-fund there before you record the gift.",
        STYLES["Body"],
    ))
    story.append(note(
        "<b>Allocation check.</b> Watch the bar at the bottom of the fund section. "
        "It shows how much of the gift is allocated. Save only when it reads Fully allocated."
    ))

    story.append(heading("Correct, reconcile, void, or delete a gift"))
    story.append(Paragraph(
        "On the Contributions list, an active gift in an open year shows Edit, Reconcile, Void, and Delete. "
        "Each of these actions asks for a reason.",
        STYLES["Body"],
    ))
    story.append(field_table([
        ("Edit", "Change the contributor, date, amount, method, funds, or note. A reason is required."),
        ("Reconcile", "Mark the gift as matched to the bank deposit. Click Unreconcile if you marked it by mistake."),
        ("Void", "Keep the record but remove it from active totals and letters. Use this when a gift should not count."),
        ("Delete", "Permanently remove the contribution. This cannot be undone."),
    ], left="Action", right="What it does"))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Closed-year gifts cannot be edited. If a year is closed and a correction is still needed, ask an administrator.",
        STYLES["Body"],
    ))

    story.append(heading("Import contributions from a CSV file"))
    story.append(Paragraph(
        "Import CSV is useful for a batch of gifts. Every contributor must already be in People. "
        "If two people share the same name, include the email address so the portal can tell them apart.",
        STYLES["Body"],
    ))
    story.extend(steps([
        "Open <b>Contributions</b> and click <b>Import CSV</b>.",
        "Download the template if you need it.",
        "Choose the CSV file and click <b>Import contributions</b>.",
        "Review the import report. Download any failed rows, fix them, and import those rows again.",
    ]))
    story.append(figure("08_contributions_import.png", "Figure 8. Import contributions screen.", max_height=3.2 * inch))
    story.append(Paragraph(
        "The CSV columns are: <b>date, first_name, last_name, email, fund, amount, method, fiscal_year, reference, note</b>. "
        "Dates use YYYY-MM-DD. Method must be Check, Cash, Online, or Other. "
        "Fiscal year can be left blank when the date falls in an open year. "
        "This import records one fund per row. Use Record contribution when a gift must be split across funds or sub-funds.",
        STYLES["Body"],
    ))
    story.append(Paragraph(
        "Example:<br/>"
        "date,first_name,last_name,email,fund,amount,method,fiscal_year,reference,note<br/>"
        "2026-09-01,Ada,Member,ada@example.org,General Fund,40.00,Check,2026,1001,<br/>"
        "2026-09-02,Ben,Visitor,ben@example.org,Missions Fund,15.50,Cash,2026,,Sunday gift",
        STYLES["CodeBlock"],
    ))
    story.append(Spacer(1, 10))

    # 4. Letters
    story.append(Paragraph("4. Printing contribution letter PDFs", STYLES["H1"]))
    story.append(Paragraph(
        "Contribution letters are the year-end acknowledgment PDFs. Each PDF has two parts: "
        "a letter on church letterhead, and an itemized list of the gifts. "
        "Letters for a calendar year are dated January 31 of the following year. "
        "A 2026 letter is dated January 31, 2027.",
        STYLES["Body"],
    ))
    story.append(heading("Prepare the reports page"))
    story.extend(steps([
        "Open <b>Reports</b>.",
        "Choose the fiscal year for the letters.",
        "Leave From, To, payment method, and fund boxes empty if you want the full year.",
        "Click <b>Apply filters</b>.",
        "Confirm that Giving statements lists the people you expect.",
    ]))
    story.append(figure(
        "09_reports.png",
        "Figure 9. Reports page. Choose the fiscal year, apply filters, then click PDF beside a person’s name.",
        max_height=5.8 * inch,
    ))
    story.append(note(
        "<b>Filters affect the letter.</b> The PDF uses the same year, date range, and payment-method filters currently applied on Reports. "
        "For a standard annual letter, select only the fiscal year and click Apply filters before you download PDFs."
    ))

    story.append(heading("Download one person’s letter"))
    story.extend(steps([
        "On Reports, find the person under <b>Giving statements</b>.",
        "Click <b>PDF</b>.",
        "A window asks whether to combine this letter with other people.",
        "If the letter is for this person alone, leave only that person selected and click <b>Generate PDF</b>.",
        "The file downloads as <b>GCF_statement_</b> followed by an internal number, for example GCF_statement_1.pdf.",
        "Open the PDF, check the name, address, year, total, and itemized gifts, then print or save it.",
    ]))

    story.append(heading("Combine household members on one letter"))
    story.append(Paragraph(
        "Spouses or other related people can receive one combined letter. "
        "If Relationship already lists the other person’s record number, that person is checked automatically.",
        STYLES["Body"],
    ))
    story.append(figure(
        "10_combine_letter.png",
        "Figure 10. Combine window. Check every person to include, choose the name for the letter, then generate the PDF.",
        max_height=4.5 * inch,
    ))
    story.extend(steps([
        "Click PDF beside one of the household members.",
        "Search by name or record number if you need to find another person.",
        "Check every person whose gifts belong on this letter. The person you started from stays selected.",
        "If more than one person is selected, choose <b>Name on the giving letter</b>. That name and address print on the letter.",
        "Check <b>Remember this relationship</b> if the portal should keep this household link for next time.",
        "Click <b>Generate PDF</b>.",
    ]))
    story.append(Paragraph(
        "A combined letter adds the selected people’s gifts together. The itemized page lists each gift and names the contributor on each line.",
        STYLES["Body"],
    ))

    story.append(heading("What the PDF contains"))
    story.append(Paragraph(
        "Page 1 is the acknowledgment letter. It includes the letter date, mailing name and address, greeting, "
        "total amount for the year, tax wording, and the treasurer’s signature block. "
        "Page 2 is the itemized statement, with each gift’s date, fund, and amount, plus the year total.",
        STYLES["Body"],
    ))
    story.append(figure("12_statement_page1.png", "Figure 11. Sample contribution letter, page 1.", max_height=5.9 * inch))
    story.append(figure("12_statement_page2.png", "Figure 12. Sample itemized contribution page, page 2.", max_height=5.9 * inch))
    story.append(note(
        "<b>Check every letter before distribution.</b> Confirm the spelling of the name, the mailing address, the year, "
        "the total, and the itemized gifts. If the address is missing or incomplete, edit the person record and generate the PDF again. "
        "Voided gifts do not appear on the letter."
    ))
    story.append(heading("Print or save the PDF"))
    story.extend(steps([
        "Open the downloaded PDF in your PDF viewer.",
        "Review both pages.",
        "Print the letter, or save the file in the church’s secure finance folder.",
        "Repeat for the next person or household.",
    ]))
    story.append(Paragraph(
        "If the portal reports that it could not generate the giving letter, try again. "
        "If the problem continues, send a Help message and tell an administrator.",
        STYLES["Body"],
    ))

    # 5. Quick reference
    story.append(Paragraph("5. Quick reference", STYLES["H1"]))
    story.append(heading("Typical year-end sequence"))
    story.extend(steps([
        "Add or update people, including mailing addresses.",
        "Record any missing contributions and confirm fund splits.",
        "Reconcile gifts against deposits.",
        "Open Reports, choose the fiscal year, and apply filters.",
        "Generate each letter PDF, including combined household letters.",
        "Review every PDF, then print or file it.",
    ]))
    story.append(heading("If something does not work"))
    story.append(field_table([
        ("I cannot find the contributor.", "Add the person under People first. Then search again by name or record number."),
        ("The gift will not save.", "Confirm the person is selected, the year is open, the date is inside that year, and the allocation bar says Fully allocated."),
        ("The date is rejected.", "The gift date must fall within the selected fiscal year."),
        ("I cannot edit a gift.", "The year may be closed, or the gift may already be voided. Ask an administrator if a closed year needs a correction."),
        ("I cannot delete a person.", "That person still has contribution records."),
        ("The letter has no address.", "Edit the person, enter the mailing address, save, and generate the PDF again."),
        ("The letter total looks wrong.", "Check the fiscal year and filters on Reports. Voided gifts are excluded. Combined letters include every checked person."),
        ("I was signed out.", "The portal signs users out after 10 minutes of inactivity. Sign in again."),
        ("A CSV row failed.", "Download the failed-rows file from the import report, correct the listed problem, and import those rows again."),
    ], left="Problem", right="What to do"))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "For a short reminder while you work, open <b>Help</b> in the sidebar. "
        "Use Send feedback on that page to report a problem, ask a data question, or request access.",
        STYLES["Body"],
    ))
    story.append(figure("11_help.png", "Figure 13. Help page with common-task notes and the feedback form.", max_height=4.4 * inch))
    story.append(Paragraph(
        "Thank you for serving Grace Christian Fellowship by keeping contributor records accurate and preparing clear acknowledgment letters.",
        STYLES["Body"],
    ))

    def first_page(canvas, doc_):
        cover_page(canvas, doc_)

    def later_pages(canvas, doc_):
        header_footer(canvas, doc_)

    doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
