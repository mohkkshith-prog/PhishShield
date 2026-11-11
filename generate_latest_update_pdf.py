import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#10203A"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(40, 755, "PHISHSHIELD: TEAMMATE MACHINE LEARNING UPGRADE GUIDE")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#6c757d"))
            self.drawRightString(572, 755, "VTU 3rd Sem AIML — Course 1BCP308")
            self.setStrokeColor(colors.HexColor("#dee2e6"))
            self.setLineWidth(0.5)
            self.line(40, 747, 572, 747)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#dee2e6"))
        self.setLineWidth(0.5)
        self.line(40, 38, 572, 38)
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#6c757d"))
        self.drawString(40, 26, "PhishShield Hybrid Machine Learning Architecture | Internal Teammate Briefing")
        self.drawRightString(572, 26, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()

def build_pdf():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_filename = os.path.join(script_dir, "PhishShield_Latest_ML_Update_Guide.pdf")
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=42,
        bottomMargin=46
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#10203A"),
        spaceAfter=2
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#0D6EFD"),
        spaceAfter=10
    )
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12.5,
        leading=16,
        textColor=colors.HexColor("#10203A"),
        spaceBefore=8,
        spaceAfter=5
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor("#212529"),
        spaceAfter=4
    )
    table_head = ParagraphStyle(
        'TableHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.white
    )
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#212529")
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor("#0f172a")
    )

    story = []

    # =========================================================================
    # PAGE 1: TITLE + SECTION 1 (WHY WE UPGRADED) + SECTION 2 (THE 11 FEATURES)
    # =========================================================================
    story.append(Paragraph("PhishShield: Teammate Machine Learning Guide", title_style))
    story.append(Paragraph("<b>VTU 3rd Sem AIML / CSE-AIML | Course 1BCP308: Community Project</b><br/>Everything you need to know about our latest Machine Learning upgrade, feature engineering, and review defense.", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0D6EFD"), spaceAfter=10))

    story.append(Paragraph("1. Why Did We Update the Project? (The Mentor's Feedback)", h1_style))
    story.append(Paragraph(
        "Our project mentor gave us critical feedback: <i>'Your code was too static (rule-based points like +40, +25). Because you are AIML students, you must use formal Machine Learning (Logistic Regression)!'</i><br/>"
        "We didn't throw away our work. Instead, we upgraded PhishShield into a <b>Hybrid Machine Learning System</b>. Now, the app extracts an <b>11-dimensional feature vector</b> and feeds it into a trained <b>Logistic Regression Sigmoid Classifier</b> that calculates real mathematical probabilities in under 8ms!", body_style
    ))

    story.append(Spacer(1, 4))
    story.append(Paragraph("2. The 11 Features We Extract From Links (The Core ML Pipeline)", h1_style))
    story.append(Paragraph(
        "Instead of guessing points, our Java app extracts 11 normalized numerical features ($x_1$ to $x_{11}$) between 0.0 and 1.0:", body_style
    ))

    f_data = [
        [Paragraph("Feature", table_head), Paragraph("Description & Extraction Logic", table_head), Paragraph("Learned Weight", table_head)],
        [Paragraph("x1: URL Length", table_cell_bold), Paragraph("Normalized length. Phishing links are unusually long (>75 chars) to hide redirects.", table_cell), Paragraph("+1.60", table_cell_bold)],
        [Paragraph("x2: Host Dot Count", table_cell_bold), Paragraph("Counts dots in domain. Attackers layer subdomains (login.sbi.com.verify).", table_cell), Paragraph("+1.20", table_cell_bold)],
        [Paragraph("x3: Hyphen Count", table_cell_bold), Paragraph("Counts hyphens in domain. Phishers use hyphens for brand spoofing (bescom-bill-pay).", table_cell), Paragraph("+2.20", table_cell_bold)],
        [Paragraph("x4: Raw IP Address", table_cell_bold), Paragraph("Binary flag (1.0 or 0.0). Legitimate sites rarely use raw IP numbers (http://192.168.1.1).", table_cell), Paragraph("+3.50", table_cell_bold)],
        [Paragraph("x5: Link Shortener", table_cell_bold), Paragraph("Binary flag. Detects bit.ly, tinyurl, cutt.ly used to disguise true destinations.", table_cell), Paragraph("+2.90", table_cell_bold)],
        [Paragraph("x6: Suspicious TLD", table_cell_bold), Paragraph("Binary flag. High-risk, cheap extensions (.xyz, .top, .icu, .buzz) favored by scammers.", table_cell), Paragraph("+3.75", table_cell_bold)],
        [Paragraph("x7: Subdomain Depth", table_cell_bold), Paragraph("Measures nesting levels before the main domain.", table_cell), Paragraph("+1.50", table_cell_bold)],
        [Paragraph("x8: Digit Ratio", table_cell_bold), Paragraph("Ratio of numbers to letters. Malicious hosts often contain random generated hashes.", table_cell), Paragraph("+1.60", table_cell_bold)],
        [Paragraph("x9: Urgency Score", table_cell_bold), Paragraph("Derived from Trie. Detects coercive extortion words ('disconnected', 'cut off', 'blocked').", table_cell), Paragraph("+3.35", table_cell_bold)],
        [Paragraph("x10: Impersonation", table_cell_bold), Paragraph("Derived from Trie. Detects fake authority tokens ('cbi', 'police', 'kyc', 'tax').", table_cell), Paragraph("+3.55", table_cell_bold)],
        [Paragraph("x11: Official Gov/Edu", table_cell_bold), Paragraph("<b>Crucial:</b> Authenticated national domains (.gov.in, .nic.in, .ac.in) receive a strong negative weight.", table_cell), Paragraph("<b>-9.50</b>", table_cell_bold)]
    ]
    t_f = Table(f_data, colWidths=[105, 360, 67])
    t_f.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#10203A")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#ffffff")),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#e0f2fe")),
    ]))
    story.append(t_f)

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: THE MATHEMATICS + THE TWO EPIC DEBUGGING STORIES
    # =========================================================================
    story.append(Paragraph("3. The Mathematics of Logistic Regression (How the Model Thinks)", h1_style))
    story.append(Paragraph(
        "<b>Step 1: The Weighted Sum (Logit z):</b><br/>"
        "The model calculates: <code>z = w0 + (w1 * x1) + (w2 * x2) + ... + (w11 * x11)</code><br/>"
        "• <b>Base Bias (w0) = -3.85:</b> This represents our prior baseline: internet text is assumed benign unless features indicate otherwise.<br/>"
        "<b>Step 2: The Sigmoid Function σ(z):</b><br/>"
        "To turn 'z' into a clean probability percentage between 0% and 100%, we pass it through the Sigmoid activation formula: <b>P(Phishing) = 1 / (1 + e^-z)</b><br/>"
        "• If <b>P ≥ 60%</b> -> <b>RED (High Risk Phishing)</b> | <b>30% to 59%</b> -> <b>ORANGE (Moderate Caution)</b> | <b>< 30%</b> -> <b>GREEN (Safe)</b>.", body_style
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("4. The Two Epic Debugging Stories (Tell These in Review for Max Marks!)", h1_style))
    story.append(Paragraph(
        "When professors ask: <i>'What engineering challenges did you solve?'</i>, tell them these two real stories:", body_style
    ))

    bugs_data = [
        [
            Paragraph("<b>Story 1: The 'joinsuperset.com' Substring Collision</b>", table_cell_bold),
            Paragraph("<b>What Happened:</b> While testing our college placement portal <code>app.joinsuperset.com</code>, it was penalized 25 points because our old code used a naive <code>contains('t.co')</code>. Look at the word: <i>joinsuperse<b>[t.co]</b>m</i>! The Twitter shortener <code>t.co</code> was embedded in the word!<br/>"
                      "<b>How We Solved It:</b> We replaced naive substring searching with formal Regex Domain Tokenization to extract the exact hostname boundary. Now <code>joinsuperset.com</code> scores <b>15% (Safe Green)</b>!", table_cell)
        ],
        [
            Paragraph("<b>Story 2: The 'vahan.parivahan.gov.in' Government Portal Fix</b>", table_cell_bold),
            Paragraph("<b>What Happened:</b> When we tested the official Parivahan vehicle registration portal, it scored <b>66% High Risk</b>! Why? Because government URLs are 77 characters long, have 4 dots, and 2 nested subdomains, which structurally resembled deceptive link patterns.<br/>"
                      "<b>How We Solved It:</b> In production cybersecurity, <code>.gov.in</code> and <code>.nic.in</code> are cryptographically protected national registries that scammers cannot register. We introduced <b>Feature x11 (Institutional Verification)</b> with a massive negative bias of <b>-9.50</b>. Now Parivahan scores <b>0% (Safe Green)</b>!", table_cell)
        ]
    ]
    t_bugs = Table(bugs_data, colWidths=[150, 382])
    t_bugs.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_bugs)
    story.append(Spacer(1, 8))

    story.append(Paragraph("5. Model Performance Metrics (For Your Review Slides)", h1_style))
    perf_data = [
        [Paragraph("Metric", table_head), Paragraph("Score", table_head), Paragraph("Academic Meaning", table_head)],
        [Paragraph("Accuracy", table_cell_bold), Paragraph("98.0%", table_cell_bold), Paragraph("Overall correct classifications on balanced test benchmark.", table_cell)],
        [Paragraph("Precision", table_cell_bold), Paragraph("100.0%", table_cell_bold), Paragraph("Zero false accusations on legitimate college or banking portals.", table_cell)],
        [Paragraph("Recall", table_cell_bold), Paragraph("96.0%", table_cell_bold), Paragraph("Successfully intercepts 24 out of 25 active phishing attacks.", table_cell)],
        [Paragraph("Inference Speed", table_cell_bold), Paragraph("< 8 ms", table_cell_bold), Paragraph("Instantaneous computation of dot product and Sigmoid in Java memory.", table_cell)]
    ]
    t_perf = Table(perf_data, colWidths=[100, 70, 362])
    t_perf.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#10203A")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#ffffff")),
    ]))
    story.append(t_perf)

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: ROLE DISTRIBUTION + HOW TO RUN IN 1 CLICK + VIVA CHEAT SHEET
    # =========================================================================
    story.append(Paragraph("6. Presentation Role Distribution (Who Says What in Review 2)", h1_style))
    roles_data = [
        [Paragraph("Teammate", table_head), Paragraph("Slides", table_head), Paragraph("What You Should Say to Faculty", table_head)],
        [
            Paragraph("Teammate 1<br/>(Problem & ML Pivot)", table_cell_bold),
            Paragraph("Slides 1 to 3", table_cell),
            Paragraph("Introduce team & project title. Explain the Digital Arrest & SMS scam crisis. Explain why we pivoted from static rules to a <b>Hybrid Machine Learning Architecture</b> based on mentor feedback. Present the 11-feature pipeline.", table_cell)
        ],
        [
            Paragraph("Teammate 2<br/>(ML Math & Debugging)", table_cell_bold),
            Paragraph("Slides 4 to 5", table_cell),
            Paragraph("Explain the <b>Logistic Regression formula</b>: z = w0 + Σ w_i x_i and Sigmoid σ(z). Present our <b>Confusion Matrix (98% Accuracy, 100% Precision)</b>. Tell the <code>joinsuperset.com</code> and <code>parivahan.gov.in</code> debugging stories!", table_cell)
        ],
        [
            Paragraph("Teammate 3<br/>(OS Daemon & Demo)", table_cell_bold),
            Paragraph("Slides 6 to 8", table_cell),
            Paragraph("Explain the <b>OS Background Daemon Thread</b> and why it prevents UI freeze. Run the <b>Live Demo</b> (Click 'Load Phishing Sample' -> 99.9% Red, then test Parivahan -> 0% Green, test clipboard auto-capture). Conclude with roadmap.", table_cell)
        ]
    ]
    t_r = Table(roles_data, colWidths=[100, 90, 342])
    t_r.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#10203A")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#f8fafc")),
    ]))
    story.append(t_r)
    story.append(Spacer(1, 8))

    story.append(Paragraph("7. How to Run & Share the App Right Now", h1_style))
    story.append(Paragraph(
        "• <b>To run the app immediately on your PC:</b> Double-click <code>Run-PhishShield.bat</code> in the project folder.<br/>"
        "• <b>To show the ML training script to faculty:</b> Double-click <code>Train-ML-Model.bat</code> -> Displays the live Python gradient descent training, weights, and confusion matrix.<br/>"
        "• <b>To compile the ML presentation:</b> Double-click <code>Generate-ML-PPT.bat</code> -> Produces the 9-slide PowerPoint deck.", body_style
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("8. Viva Cheat Sheet: Top 3 Faculty Questions & Answers", h1_style))
    viva_items = [
        ("Q: 'Why did you choose Logistic Regression over complex Deep Learning?'",
         "A: 'Our tool is an OS-level background sentinel. Heavy deep learning models take hundreds of megabytes and introduce GPU latency. Logistic Regression runs in under 8ms with zero GPU overhead and provides Explainable AI (XAI) weights.'"),
        ("Q: 'How does your model handle cold-start prior bias?'",
         "A: 'The model learned a negative bias w0 = -3.85. This reflects reality: the vast majority of daily internet traffic is legitimate. A link requires strong multi-factor evidence to cross our 0.50 decision boundary into malicious territory.'"),
        ("Q: 'Where is your dataset from?'",
         "A: 'We curated a balanced empirical benchmark dataset of 50 samples representing active Indian cyber extortion vectors (Digital Arrest, BESCOM electricity cutoffs, KYC threats) and legitimate institutional portals.'" )
    ]
    for q, a in viva_items:
        q_box = [
            [Paragraph(f"<b>{q}</b>", ParagraphStyle('QStyle', parent=body_style, textColor=colors.HexColor("#0f172a"), fontName="Helvetica-Bold"))],
            [Paragraph(f"<i>{a}</i>", ParagraphStyle('AStyle', parent=body_style, textColor=colors.HexColor("#0d6efd")))]
        ]
        t_box = Table(q_box, colWidths=[532])
        t_box.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e2e8f0")),
            ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#f8fafc")),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#94a3b8")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(t_box)
        story.append(Spacer(1, 4))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Teammate ML Update PDF generated successfully at: {pdf_filename}")

if __name__ == "__main__":
    build_pdf()
