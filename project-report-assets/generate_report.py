from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "project-report-assets"
OUT = ROOT / "PrepTalk_Project_Report.docx"
NAVY = "23395B"
BLUE = "365A86"
TEAL = "2C7A7B"
PALE = "EAF0F6"
LIGHT = "F4F6F8"
INK = "202733"
MUTED = "586575"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, color=INK, size=9):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(str(text))
    r.bold = bold
    r.font.name = "Aptos"
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_table(doc, headers, rows, widths=None, font_size=8.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], header, True, "FFFFFF", font_size)
        shade(table.rows[0].cells[i], NAVY)
    set_repeat_table_header(table.rows[0])
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, item in enumerate(row):
            set_cell_text(cells[i], item, False, INK, font_size)
            if ridx % 2 == 1:
                shade(cells[i], LIGHT)
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_body(doc, text, style=None, italic=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.12
    if style is None:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.italic = italic
    return p


def add_bullets(doc, items, numbered=False):
    style = "List Number" if numbered else "List Bullet"
    for item in items:
        p = doc.add_paragraph(style=style)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.08
        p.add_run(item)


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(5)
    return p


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(MUTED)


def add_figure(doc, filename, label, width=6.25):
    path = ASSETS / filename
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.add_run().add_picture(str(path), width=Inches(width))
    caption(doc, label)


def add_page_field(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("PrepTalk Project Report  |  Page ")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string(MUTED)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)


def setup(doc):
    sec = doc.sections[0]
    sec.top_margin = Inches(0.72)
    sec.bottom_margin = Inches(0.72)
    sec.left_margin = Inches(0.82)
    sec.right_margin = Inches(0.82)
    sec.header_distance = Inches(0.35)
    sec.footer_distance = Inches(0.35)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    for name, size, color in [("Title", 28, NAVY), ("Heading 1", 17, NAVY), ("Heading 2", 12, BLUE), ("Heading 3", 10, TEAL)]:
        st = styles[name]
        st.font.name = "Aptos Display"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)
    header = sec.header.paragraphs[0]
    header.text = "PREPTALK  |  PROJECT REPORT"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.name = "Aptos"
        run.font.size = Pt(8)
        run.font.bold = True
        run.font.color.rgb = RGBColor.from_string(MUTED)
    add_page_field(sec.footer.paragraphs[0])
    doc.core_properties.title = "PrepTalk: Interview Practice and Feedback System"
    doc.core_properties.subject = "Full academic project report"
    doc.core_properties.author = "G Siva Ganesh; Raj Manandhar; SK Javeed"
    doc.core_properties.keywords = "PrepTalk, interview practice, React, Flask, MongoDB, speech analysis"


def chapter(doc, title):
    doc.add_page_break()
    heading(doc, title, 1)


def main():
    doc = Document()
    setup(doc)

    # Cover
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(62)
    r = p.add_run("PROJECT REPORT")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor.from_string(TEAL)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("PrepTalk")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(38)
    r.font.color.rgb = RGBColor.from_string(NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(35)
    r = p.add_run("An Interview Practice and Speech Feedback Web Application")
    r.font.size = Pt(15)
    r.font.color.rgb = RGBColor.from_string(BLUE)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Submitted by")
    r.bold = True
    r.font.size = Pt(12)
    for name in [
        "G SIVA GANESH  —  CH.SC.U4AIE24086",
        "RAJ MANANDHAR  —  CH.SC.U4AIE24090",
        "SK JAVEED  —  CH.SC.U4AIE24069",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(name)
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor.from_string(INK)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(28)
    p.add_run("Submitted to: __________________________________________\n").bold = True
    p.add_run("Department: ____________________________________________\n")
    p.add_run("Institution: _____________________________________________\n")
    p.add_run("Project Guide: __________________________________________\n")
    p.add_run("Academic Year: 2026–2027")
    for run in p.runs:
        run.font.size = Pt(10)
    doc.add_page_break()

    heading(doc, "CERTIFICATE", 1)
    add_body(doc, "This is to certify that the project report entitled “PrepTalk: An Interview Practice and Speech Feedback Web Application” is a record of the project work carried out by the students listed below, under the guidance and supervision of the undersigned. To the best of our knowledge, the work presented here is suitable for submission as an academic project report.")
    add_table(doc, ["Student name", "Register number"], [
        ["G SIVA GANESH", "CH.SC.U4AIE24086"],
        ["RAJ MANANDHAR", "CH.SC.U4AIE24090"],
        ["SK JAVEED", "CH.SC.U4AIE24069"],
    ], [3.7, 2.7], 9)
    add_body(doc, "\n\nProject Guide: ______________________________     Head of Department: ______________________________\n\nInstitution Seal: ______________________________     Date: ______________________________")

    doc.add_page_break()
    heading(doc, "DECLARATION", 1)
    add_body(doc, "We declare that the project titled “PrepTalk: An Interview Practice and Speech Feedback Web Application” is our work, completed as part of our academic project. The implementation and evaluation described in this report are based on the PrepTalk source code and observed application behavior. External libraries and services used by the application are acknowledged in the report. This report has not been submitted elsewhere for an award of a degree or qualification.")
    add_body(doc, "\n\nG SIVA GANESH — CH.SC.U4AIE24086     Signature: ____________________\n\nRAJ MANANDHAR — CH.SC.U4AIE24090     Signature: ____________________\n\nSK JAVEED — CH.SC.U4AIE24069     Signature: ____________________\n\nDate: ____________________     Place: ____________________")

    doc.add_page_break()
    heading(doc, "ACKNOWLEDGEMENT", 1)
    add_body(doc, "We express our sincere gratitude to our project guide, faculty members, department, and institution for their guidance, encouragement, and support throughout the development of PrepTalk. We also thank our peers and prospective users whose interview-practice needs helped shape the project workflow. Finally, we acknowledge the open-source communities behind React, Vite, Flask, PyMongo, and the browser media and speech-recognition interfaces used in the application.")

    doc.add_page_break()
    heading(doc, "ABSTRACT", 1)
    add_body(doc, "PrepTalk is a browser-based interview-practice application designed to help users rehearse behavioral interview responses and receive immediate, measurable feedback. A user selects or receives a question, records a spoken response in the browser, reviews and edits the speech-recognition transcript, and submits the response for analysis. The system calculates fluency, pace, answer structure using Situation–Task–Action–Result (STAR) indicators, and pause-control scores. Attempts are stored against an anonymous browser session and are summarized on a progress dashboard with averages, a score trend, and an attempt history.")
    add_body(doc, "The frontend is built with React and Vite. A Flask REST API provides question, attempt, analytics, session, and optional transcription endpoints. MongoDB is used when available, with an in-memory fallback for local demonstrations. The current feedback engine is deterministic and rule-based: it counts selected filler and crutch words, estimates words per minute, checks time gaps in speech segments, and searches for predefined STAR marker phrases. In an observed demonstration, a 149-word answer at 221.8 words per minute received a composite score of 73.9/100 (“Strong”), identifying pace as the main improvement area. The implementation therefore demonstrates an end-to-end practice workflow while clearly exposing the limitations of heuristic, keyword-based evaluation.")
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    rr = p.add_run("Keywords: ")
    rr.bold = True
    p.add_run("Interview preparation, speech recognition, transcript analysis, STAR method, React, Flask, MongoDB, analytics.")

    doc.add_page_break()
    heading(doc, "TABLE OF CONTENTS", 1)
    toc = [
        "Certificate", "Declaration", "Acknowledgement", "Abstract", "List of Figures and Tables", "Abbreviations",
        "Chapter 1 — Introduction", "Chapter 2 — Background and Existing System", "Chapter 3 — Requirements Analysis",
        "Chapter 4 — System Design", "Chapter 5 — Implementation", "Chapter 6 — Testing and Results",
        "Chapter 7 — Installation and User Guide", "Chapter 8 — Conclusion and Future Scope", "References", "Appendix A — Sample Analysis Output",
    ]
    add_bullets(doc, toc)
    add_body(doc, "Note: page numbers are intentionally not fixed so that they remain correct when institution-specific details are added or the report is edited.", italic=True)

    doc.add_page_break()
    heading(doc, "LIST OF FIGURES AND TABLES", 1)
    add_table(doc, ["Item", "Title"], [
        ["Figure 4.1", "PrepTalk logical architecture"],
        ["Figure 6.1", "Practice question and response interface"],
        ["Figure 6.2", "Response analysis results"],
        ["Figure 6.3", "Progress dashboard with demonstration attempts"],
        ["Table 3.1", "Functional requirements"],
        ["Table 3.2", "Non-functional requirements"],
        ["Table 4.1", "Backend API endpoints"],
        ["Table 4.2", "MongoDB document collections"],
        ["Table 5.1", "Composite score weights"],
        ["Table 6.1", "Verification and test summary"],
    ], [1.35, 5.05])
    heading(doc, "ABBREVIATIONS", 2)
    add_table(doc, ["Term", "Meaning"], [
        ["API", "Application Programming Interface"], ["CRUD", "Create, Read, Update, Delete"],
        ["HTTP", "Hypertext Transfer Protocol"], ["JSON", "JavaScript Object Notation"],
        ["REST", "Representational State Transfer"], ["STAR", "Situation, Task, Action, Result"],
        ["UI", "User Interface"], ["WPM", "Words Per Minute"],
    ], [1.35, 5.05])

    chapter(doc, "CHAPTER 1 — INTRODUCTION")
    heading(doc, "1.1 Background", 2)
    add_body(doc, "Interviews are a common part of academic, internship, and employment selection. Candidates often need repeated practice to communicate clearly, organize examples, maintain an appropriate speaking pace, and reduce distracting fillers. Traditional practice may depend on a human interviewer or self-evaluation, making frequent, consistent feedback difficult.")
    add_body(doc, "PrepTalk provides a lightweight self-practice environment. It combines a question bank, browser-based audio recording and speech recognition, editable transcripts, deterministic feedback metrics, and a progress history. The design prioritizes rapid feedback and privacy-conscious anonymous sessions rather than user accounts or cloud-based semantic evaluation.")
    heading(doc, "1.2 Problem Statement", 2)
    add_body(doc, "Learners need an accessible way to rehearse interview answers and receive repeatable feedback on measurable delivery and answer-structure indicators. Without a structured practice loop, it is difficult to identify recurring issues such as speaking too quickly, using filler words, omitting STAR components, or taking long pauses. PrepTalk addresses this gap by collecting a response, analyzing it consistently, and retaining a history for review.")
    heading(doc, "1.3 Objectives", 2)
    add_bullets(doc, [
        "Present a categorized, seedable bank of interview-practice questions.",
        "Capture spoken responses in the browser and expose an editable transcript.",
        "Calculate interpretable indicators for fluency, pacing, STAR structure, and pause control.",
        "Save attempts and provide aggregate progress and a score trend.",
        "Offer a modular REST backend and an optional audio-transcription endpoint.",
        "Support local development with MongoDB when available and a clearly disclosed in-memory fallback.",
    ])
    heading(doc, "1.4 Scope", 2)
    add_body(doc, "The current scope includes a single-user local practice workflow, anonymous session identification through a cookie, question filtering, browser recording, browser speech-recognition transcripts where supported, manual transcript correction, rule-based response scoring, persistent history through MongoDB, and an optional OpenAI Whisper transcription API endpoint. The implementation is intended for demonstration and learning; the scores are practice indicators, not a hiring decision or a semantic assessment of answer quality.")
    heading(doc, "1.5 Constraints and Assumptions", 2)
    add_bullets(doc, [
        "A modern browser with microphone permission is needed for audio recording; live speech recognition availability varies by browser.",
        "The speech-recognition service is browser-provided and may require network access, depending on browser behavior.",
        "Without a reachable MongoDB instance, attempts remain only in process memory and are lost after backend restart.",
        "Feedback depends on fixed word lists and phrase markers; equivalent wording and semantic meaning may not be recognized.",
        "The optional Whisper route requires an OPENAI_API_KEY and is not part of the default practice submission path.",
    ])

    chapter(doc, "CHAPTER 2 — BACKGROUND AND EXISTING SYSTEM")
    heading(doc, "2.1 Existing Practice Approaches", 2)
    add_body(doc, "Common interview preparation approaches include reading question lists, practicing alone, recording audio for later review, or conducting mock interviews with another person. These approaches can be effective but may lack immediate consistent measurement and an organized practice history. Generic speech tools may report delivery statistics but do not necessarily connect those statistics to interview prompts or STAR organization.")
    heading(doc, "2.2 Proposed System", 2)
    add_body(doc, "PrepTalk integrates prompt selection, browser recording, transcript correction, rule-based analysis, and attempt history into one web workflow. A local REST API mediates frontend requests. The scoring breakdown is visible rather than opaque, enabling the learner to understand why a response received its result.")
    add_table(doc, ["Aspect", "Conventional practice", "PrepTalk"], [
        ["Question workflow", "Often separate lists or ad hoc prompts", "Categorized seeded question bank with random selection"],
        ["Response capture", "Manual practice or separate recorder", "Browser microphone and MediaRecorder"],
        ["Transcript", "May need manual notes", "Speech-recognition transcript, editable by user"],
        ["Feedback", "Subjective or delayed", "Immediate metrics and component score breakdown"],
        ["Progress", "Manual tracking", "Attempt history, averages, and score trend"],
        ["Evaluation", "Human judgement", "Deterministic heuristics; not semantic evaluation"],
    ], [1.2, 2.55, 2.65])
    heading(doc, "2.3 Advantages", 2)
    add_bullets(doc, [
        "Low-friction repeat practice with a clear next-question workflow.",
        "Four distinct components make feedback more actionable than a single score.",
        "Users can correct transcription errors before submission.",
        "The analytics dashboard makes previous attempts easy to compare.",
        "The API and frontend are separated, and local fallback storage supports demos without MongoDB.",
    ])

    chapter(doc, "CHAPTER 3 — REQUIREMENTS ANALYSIS")
    heading(doc, "3.1 Stakeholders and Users", 2)
    add_body(doc, "The primary user is a learner preparing for a behavioral or general interview. A project evaluator or instructor may use the application to demonstrate web architecture, API integration, browser media capture, data persistence, and basic analytics. The system does not currently define administrator accounts or multi-user management screens.")
    heading(doc, "3.2 Functional Requirements", 2)
    add_table(doc, ["ID", "Requirement"], [
        ["FR-01", "Create or retrieve an anonymous user session using an HttpOnly cookie."],
        ["FR-02", "Return interview categories and a random or filtered question."],
        ["FR-03", "Record audio in the browser and display a live/final transcript when supported."],
        ["FR-04", "Allow the user to edit transcript text before submission."],
        ["FR-05", "Analyze transcript words, pace, filler/crutch terms, pauses, STAR markers, and sentence length."],
        ["FR-06", "Persist attempts and analytics rows for the current anonymous user."],
        ["FR-07", "List attempts with page and limit parameters and return an individual attempt subject to session ownership."],
        ["FR-08", "Show aggregate score, pace, filler-rate, trend, and attempt-history information."],
        ["FR-09", "Provide an optional audio-upload endpoint for Whisper transcription when configured."],
        ["FR-10", "Expose a health endpoint reporting API state and selected storage backend."],
    ], [0.85, 5.55], 8)
    heading(doc, "3.3 Non-Functional Requirements", 2)
    add_table(doc, ["Quality", "Requirement / design consideration"], [
        ["Usability", "Simple practice/progress navigation, visible recording state, editable transcript, readable result metrics."],
        ["Performance", "Local API operations and heuristic transcript analysis should return promptly for typical short answers."],
        ["Reliability", "Input validation, health endpoint, route-level error responses, and backend tests."],
        ["Privacy", "Anonymous identifier cookie; audio is not sent by the normal attempt submission flow."],
        ["Maintainability", "Flask blueprints, separate analysis module, database abstraction, and React components."],
        ["Portability", "Windows-compatible local start task and standard Python/Node development stack."],
        ["Security caveat", "Development defaults and unauthenticated fallback behavior are not production security controls."],
    ], [1.3, 5.1], 8)
    heading(doc, "3.4 Software and Hardware Requirements", 2)
    add_table(doc, ["Type", "Requirement"], [
        ["Operating system", "Windows 10/11 or another OS supported by Python and Node.js."],
        ["Backend", "Python with Flask, python-dotenv, and PyMongo; MongoDB is optional for local demo mode."],
        ["Frontend", "Node.js/npm, React 18, React Router, and Vite."],
        ["Browser", "Current Chrome or Edge recommended for media recording and speech recognition."],
        ["Hardware", "Microphone and a typical development computer; internet may be needed for browser recognition or optional Whisper."],
        ["Ports", "Flask API at localhost:5000; Vite development server at localhost:5173."],
    ], [1.4, 5.0], 8)

    chapter(doc, "CHAPTER 4 — SYSTEM DESIGN")
    heading(doc, "4.1 Architecture Overview", 2)
    add_body(doc, "PrepTalk uses a client–server design. The React application runs in the browser and communicates with the Flask API through HTTP requests. Vite proxies /api calls to Flask during development. Flask registers separate blueprints for questions, attempts, analytics, and transcription. Attempts are analyzed by a standalone Python module and written to MongoDB or the in-memory fallback. The optional transcription route forwards audio to OpenAI Whisper when configured.")
    add_table(doc, ["Browser / React UI", "Flask API", "Analysis and data"], [[
        "Practice and Progress routes\nRecorder and transcript editor\nQuestion/result/dashboard components\nFetch API client",
        "Session and health\nQuestions blueprint\nAttempts blueprint\nAnalytics blueprint\nTranscription blueprint",
        "Rule-based transcript analysis\nMongoDB collections\nIn-memory fallback\nOptional Whisper API",
    ]], [2.15, 2.15, 2.15], 8.5)
    caption(doc, "Figure 4.1 — Logical architecture from browser UI through the API to scoring and storage.")
    heading(doc, "4.2 Main Workflow", 2)
    add_bullets(doc, [
        "The frontend requests a session, question categories, and a random question.",
        "The user starts a response; the browser requests microphone access, records audio, and optionally runs speech recognition.",
        "The user stops recording, reviews or edits the transcript, and submits transcript text, elapsed duration, and speech-activity segments.",
        "The backend chooses the session user ID, validates non-empty transcript text, runs the analysis function, and saves an attempt plus analytics summary.",
        "The frontend displays score components, filler and pause summaries, STAR coverage, and the transcript.",
        "The Progress view requests analytics and paginated attempt data for the current user.",
    ], numbered=True)
    heading(doc, "4.3 Backend API", 2)
    add_table(doc, ["Method", "Endpoint", "Purpose"], [
        ["GET", "/api/health", "Return status and active storage backend."],
        ["GET", "/api/session", "Return/create anonymous user ID; set HttpOnly, SameSite=Lax cookie."],
        ["GET", "/api/questions", "Random question by default; optional category and listing mode."],
        ["GET", "/api/questions/categories", "Return available question categories."],
        ["POST", "/api/attempts", "Analyze and save transcript, duration, segments, and question metadata."],
        ["GET", "/api/attempts/<user_id>?page=&limit=", "Return newest-first user attempts with pagination."],
        ["GET", "/api/attempts/detail/<attempt_id>", "Return a single attempt when the session cookie owns it."],
        ["GET", "/api/analytics/<user_id>", "Return aggregate averages, trend points, and improving indicator."],
        ["POST", "/api/transcribe", "Optional audio upload and Whisper transcription; requires key/configuration."],
    ], [0.75, 2.75, 2.8], 7.7)
    heading(doc, "4.4 Data Model", 2)
    add_table(doc, ["Collection", "Important fields", "Purpose"], [
        ["questions", "_id, category, text", "Seeded interview prompt bank (20 questions across categories)."],
        ["attempts", "user_id, question_id, question_text, transcript, duration_seconds, created_at, analysis", "Full attempt and component-analysis result."],
        ["analytics", "user_id, attempt_id, created_at, composite, wpm, filler_rate, star_score, category", "Compact values for summaries and score trend."],
    ], [1.2, 3.2, 1.9], 7.8)
    add_body(doc, "Indexes are created for attempts by user and creation date, analytics by user and creation date, and questions by category when MongoDB is available. If MongoDB cannot be reached, an in-process collection implementation is used; its data is temporary and is cleared when the backend restarts.", italic=True)
    heading(doc, "4.5 Session and Access Model", 2)
    add_body(doc, "The backend issues a UUID in the prep_talk_user_id cookie with HttpOnly and SameSite=Lax settings. This is anonymous user separation, not an account system. The cookie is preferred when saving attempts and querying user history. Attempt detail checks that a session cookie exists and matches the attempt owner. Production deployment would require stronger authentication, secret management, HTTPS, and review of authorization behavior for all endpoints.")

    chapter(doc, "CHAPTER 5 — IMPLEMENTATION")
    heading(doc, "5.1 Frontend", 2)
    add_body(doc, "The frontend uses React 18 components and React Router. App.jsx coordinates Practice and Progress routes, loads session and health information, and maintains current question/attempt state. QuestionCard presents the prompt. Recorder uses getUserMedia and MediaRecorder for audio, SpeechRecognition or webkitSpeechRecognition for transcript capture where available, and provides a textarea for manual correction. ResultsPanel renders the composite and component bars, transcript, filler summary, pause count, and STAR coverage. Dashboard presents aggregate statistics, an SVG sparkline, and a table of attempts.")
    heading(doc, "5.2 Backend", 2)
    add_body(doc, "The Flask application loads environment configuration, initializes the database abstraction, seeds the question collection, creates indexes when MongoDB is available, and registers route blueprints. The database module exposes collection-like access for MongoDB and a lightweight fallback. The attempts route calls analyze_transcript and stores the full result with the attempt, plus a compact analytics record. The API returns JSON and serializes MongoDB ObjectId values for browser consumption.")
    heading(doc, "5.3 Browser Recording and Transcription", 2)
    add_body(doc, "When the user starts recording, the browser requests microphone access and constructs a MediaRecorder. Speech-recognition results update the visible transcript; recognition activity timestamps are grouped into segments when their gaps exceed 1.2 seconds. On stop, audio chunks are retained for playback in the client. The standard submit flow sends transcript, duration, and segments—not the audio blob. A separate /api/transcribe route supports optional audio upload, a configurable size limit, and OpenAI Whisper when OPENAI_API_KEY is available.")
    heading(doc, "5.4 Analysis Algorithm", 2)
    add_body(doc, "The analyzer normalizes transcript text, counts alphabetic words, recognizes a fixed set of strong filler words and multiword phrases, and tracks a separate list of crutch words. Speaking pace is word_count divided by duration in minutes, with a one-second minimum denominator. “Ideal” pace is defined by the project as 120–160 WPM. Long pauses are gaps between submitted speech segments of at least 1.5 seconds. STAR components are detected by phrase matching; order is checked by the first matching marker position for each component. A response is flagged as a possible run-on when mean sentence length exceeds 35 words.")
    add_table(doc, ["Component", "Current calculation"], [
        ["Fluency", "max(0, 100 − 12 × strong-filler rate/100 words − 4 × crutch-word rate/100 words)."],
        ["Pacing", "100 within 120–160 WPM; otherwise reduce by 2 points per WPM outside the target range, minimum 0."],
        ["STAR structure", "25 points per detected Situation, Task, Action, Result component; out-of-order detection caps component count at 2."],
        ["Pause control", "100 minus 8 points per pause ≥1.5 seconds, capped at a 40-point penalty."],
        ["Composite", "0.40 × fluency + 0.25 × pacing + 0.25 × STAR structure + 0.10 × pause control; rounded to one decimal."],
    ], [1.45, 4.95], 8)
    add_body(doc, "Tier labels: Excellent (85 and above), Strong (70–84.9), Developing (50–69.9), and Needs Work (below 50). These labels summarize heuristic indicators and should not be interpreted as a scientifically validated measure of communication ability.")
    heading(doc, "5.5 Technology Stack", 2)
    add_table(doc, ["Layer", "Technology"], [
        ["Frontend", "React 18, React Router 6, Vite 5, JavaScript, CSS"],
        ["Backend", "Python, Flask, Flask blueprints, python-dotenv"],
        ["Persistence", "MongoDB via PyMongo; in-memory fallback for local demo"],
        ["Browser media", "MediaDevices getUserMedia, MediaRecorder, SpeechRecognition/webkitSpeechRecognition"],
        ["Optional transcription", "OpenAI Whisper API through configured audio-upload endpoint"],
        ["Verification", "Python unittest suite; frontend production build available via npm script"],
    ], [1.55, 4.85])

    chapter(doc, "CHAPTER 6 — TESTING AND RESULTS")
    heading(doc, "6.1 Verification Summary", 2)
    add_body(doc, "The backend unittest suite was executed against the in-memory fallback configuration. All 7 tests passed. Coverage includes cookie/session behavior and rejection of oversized audio, attempt pagination, nested ObjectId JSON serialization, and STAR marker sequence handling. The frontend package defines development, build, and preview scripts; it does not define a frontend test script.")
    add_table(doc, ["Test area", "Verification", "Observed result"], [
        ["Session / cookie", "Session cookie is issued and a spoofed body user ID does not override an existing session cookie.", "Passed"],
        ["Audio upload validation", "Oversized audio payload is rejected by the transcription endpoint.", "Passed"],
        ["Attempt pagination", "Page/limit behavior returns the expected attempt subset and metadata.", "Passed"],
        ["JSON serialization", "Nested ObjectId values are converted to JSON-safe strings.", "Passed"],
        ["STAR sequence", "Valid marker sequence is recognized; invalid order is capped as designed.", "Passed"],
        ["Backend suite", "Four test modules; seven tests in total.", "7 passed"],
    ], [1.3, 4.25, 0.85], 7.7)
    heading(doc, "6.2 Demonstration Output", 2)
    add_body(doc, "A response was submitted through the running PrepTalk interface to demonstrate scoring. The UI showed a 149-word answer with 221.8 WPM and an overall “Strong” result. The pace component was 0 because the response exceeded the target pace; fluency was 97.3, STAR structure 100, and pause control 100, producing a 73.9 composite. This illustrates how the component breakdown indicates a specific coaching point rather than only presenting a total.")
    add_table(doc, ["Metric", "Observed demonstration"], [
        ["Overall tier / score", "Strong — 73.9 / 100"],
        ["Word count / duration / pace", "149 words / 40.3 seconds / 221.8 WPM (fast)"],
        ["Fluency", "97.3 / 100; 0 strong filler words; 1 tracked crutch word"],
        ["Pacing", "0 / 100; above target speaking-rate range"],
        ["STAR structure", "100 / 100; 4 of 4 markers detected"],
        ["Pause control", "100 / 100; no long pauses detected in this submission"],
        ["Dashboard", "2 attempts; average score 86.4; average pace 185.4 WPM"],
    ], [2.25, 4.15], 8)
    add_figure(doc, "practice-screen.png", "Figure 6.1 — Practice interface showing a categorized question and editable response area.", 6.25)
    add_figure(doc, "analysis-results.png", "Figure 6.2 — Live application result showing score breakdown, delivery indicators, and transcript.", 5.1)
    add_figure(doc, "progress-dashboard.png", "Figure 6.3 — Progress dashboard showing demonstration attempts, averages, score trend, and history.", 6.25)
    heading(doc, "6.3 Result Interpretation", 2)
    add_body(doc, "The demonstration produced complete STAR marker coverage, low filler incidence, and no detected long pauses. Its fast pace was penalized heavily, showing the influence of the pacing rule on the composite. The dashboard aggregates two demonstration attempts; the second synthetic API-created record at 149 WPM is included to make a score trend and two-row history visible for report screenshots. These entries are local demonstration data in the in-memory backend and disappear after a backend restart.")
    heading(doc, "6.4 Limitations of the Evaluation", 2)
    add_bullets(doc, [
        "Phrase matching can miss valid STAR explanations expressed with different vocabulary, and can credit a phrase without understanding its meaning.",
        "The current pacing rule can saturate at zero for very fast or slow responses; it does not model pauses, emphasis, or individual speaking differences beyond submitted timing.",
        "Browser speech recognition can be inaccurate; manual correction is supported but the system cannot verify the corrected transcript against audio.",
        "Pause estimates depend on speech-recognition activity segments and can vary with browser behavior.",
        "No frontend automated test suite or user study is included in the repository; the displayed sample is a functional demonstration, not a formal usability evaluation.",
    ])

    chapter(doc, "CHAPTER 7 — INSTALLATION AND USER GUIDE")
    heading(doc, "7.1 Local Setup", 2)
    add_body(doc, "Prerequisites are Python, Node.js/npm, and optionally MongoDB for persistent history. Open the project folder in VS Code and run the “PrepTalk: start all” task. The backend listens on localhost:5000 and the Vite frontend on localhost:5173. Alternatively, use the included start-preptalk.cmd launcher. Keep both service processes running while using the browser application.")
    add_body(doc, "Backend dependencies are listed in backend/requirements.txt; frontend packages and scripts are defined in frontend/package.json. MongoDB is optional for a local walkthrough. If MongoDB is unavailable, the health endpoint reports the in-memory fallback and saved data will not persist across backend restarts.")
    heading(doc, "7.2 User Workflow", 2)
    add_bullets(doc, [
        "Open the PrepTalk frontend in a supported browser and grant microphone access when prompted.",
        "Choose a category or leave the category at Any; review the displayed question or request a different question.",
        "Select Start Answer, speak naturally, and select Stop when finished.",
        "Review the recognized transcript and correct errors in the text area if needed.",
        "Select Submit for Analysis. Review the composite, component scores, feedback indicators, and transcript.",
        "Select Next Question to continue, or open Progress to compare past attempts.",
    ], numbered=True)
    heading(doc, "7.3 Configuration", 2)
    add_table(doc, ["Variable", "Purpose / default"], [
        ["MONGO_URI", "MongoDB connection URI; defaults to mongodb://localhost:27017."],
        ["MONGO_DB_NAME", "Database name; defaults to preptalk."],
        ["SECRET_KEY", "Flask secret configuration; development fallback is not suitable for production."],
        ["FRONTEND_ORIGIN", "Allowed frontend origin; defaults to http://localhost:5173."],
        ["OPENAI_API_KEY", "Enables optional Whisper transcription route."],
        ["MAX_AUDIO_BYTES", "Optional audio upload size limit; route defaults to 25 MiB."],
    ], [1.75, 4.65], 8)
    heading(doc, "7.4 Troubleshooting", 2)
    add_bullets(doc, [
        "Backend unavailable: confirm the Flask task is running on port 5000 and check the health endpoint.",
        "Question or history request fails: verify both services are running and that the Vite /api proxy is active.",
        "No speech transcript: try a current Chrome/Edge browser, allow microphone access, or type/correct the transcript manually.",
        "History resets: start MongoDB and set the connection configuration; in-memory fallback does not survive restart.",
        "Whisper route reports unavailable: configure OPENAI_API_KEY and check upload size and network connectivity.",
    ])

    chapter(doc, "CHAPTER 8 — CONCLUSION AND FUTURE SCOPE")
    heading(doc, "8.1 Conclusion", 2)
    add_body(doc, "PrepTalk implements an end-to-end interview rehearsal workflow joining question delivery, browser audio capture, editable speech-recognition transcripts, deterministic response metrics, attempt persistence, and progress visualization. The React/Vite and Flask/MongoDB design separates presentation, API routes, analysis, and persistence. The demonstrated result confirms that the system can expose understandable coaching indicators, including an explicit pace signal, and preserve attempts for comparison. The project is suitable as a local learning and demonstration application; its heuristic scores are not semantic judgements or validated employment assessments.")
    heading(doc, "8.2 Future Enhancements", 2)
    add_bullets(doc, [
        "Replace or augment keyword-only STAR detection with semantic sentence classification and feedback grounded in evidence from the transcript.",
        "Add configurable pace targets, pronunciation/clarity measures, and a more nuanced treatment of pauses and speaking style.",
        "Provide a user-controlled audio transcription workflow with consent, clear retention rules, and secure storage practices.",
        "Add account-based authentication, authorization tests, CSRF/CORS review, secure production configuration, and deployment documentation.",
        "Build frontend component and end-to-end tests, plus accessibility and responsive-layout checks.",
        "Allow question-bank administration, export of personal history, and richer comparison charts over time.",
        "Conduct a structured usability study and validate metric usefulness with learners and interview coaches.",
    ])

    doc.add_page_break()
    heading(doc, "REFERENCES", 1)
    refs = [
        "PrepTalk project source repository: README.md, backend/analysis.py, backend/app.py, backend/db.py, backend/routes_*.py, frontend/src/ and backend/tests/.",
        "React documentation, https://react.dev/ (accessed 02 November 2026).",
        "Vite documentation, https://vite.dev/ (accessed 02 November 2026).",
        "Flask documentation, https://flask.palletsprojects.com/ (accessed 02 November 2026).",
        "MongoDB PyMongo documentation, https://www.mongodb.com/docs/languages/python/pymongo-driver/ (accessed 02 November 2026).",
        "MDN Web Docs: MediaDevices.getUserMedia, MediaRecorder, and Web Speech API, https://developer.mozilla.org/ (accessed 02 November 2026).",
        "OpenAI API documentation: Audio transcription, https://platform.openai.com/docs/ (accessed 02 November 2026).",
    ]
    add_bullets(doc, refs, numbered=True)

    doc.add_page_break()
    heading(doc, "APPENDIX A — SAMPLE ANALYSIS OUTPUT", 1)
    add_body(doc, "The following summarized JSON fields reflect the primary UI demonstration screenshot (the 149-word response). Values are copied from the application response; the full transcript is shown in Figure 6.2.")
    sample = '{\n  "word_count": 149,\n  "duration_seconds": 40.3,\n  "wpm": 221.8,\n  "pace_verdict": "fast",\n  "fillers": {"strong_count": 0, "crutch_count": 1, "rate_per_100_words": 0},\n  "pauses": {"long_pause_count": 0, "threshold_seconds": 1.5},\n  "structure": {"star_score": 4, "detected": ["situation", "task", "action", "result"], "missing": []},\n  "scores": {"fluency": 97.3, "pacing": 0, "structure": 100, "pause_control": 100,\n              "composite": 73.9, "tier": "Strong"}\n}'
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.right_indent = Inches(0.2)
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(8)
    for line in sample.splitlines():
        r = p.add_run(line + "\n")
        r.font.name = "Consolas"
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string(NAVY)
    add_body(doc, "Scoring equation: Composite = 0.40(Fluency) + 0.25(Pacing) + 0.25(STAR structure) + 0.10(Pause control). The weights total 1.00. The value 73.9 results from the displayed component values after applying the project implementation's rounding.")
    heading(doc, "APPENDIX B — PROJECT FILE MAP", 1)
    add_table(doc, ["Path", "Responsibility"], [
        ["backend/app.py", "Flask app factory, configuration, session and health endpoints, blueprint registration."],
        ["backend/analysis.py", "Transcript metrics, STAR heuristics, score weighting, and tier classification."],
        ["backend/db.py", "MongoDB connection, serialization, and in-memory fallback."],
        ["backend/routes_questions.py", "Question retrieval and category endpoints."],
        ["backend/routes_attempts.py", "Attempt validation, analysis, persistence, detail, and pagination."],
        ["backend/routes_analytics.py", "Summary metrics and score trend endpoint."],
        ["backend/routes_transcribe.py", "Optional audio upload/transcription integration."],
        ["backend/seed_questions.py", "Initial question bank."],
        ["frontend/src/App.jsx", "Application shell and Practice/Progress route composition."],
        ["frontend/src/components/Recorder.jsx", "Browser microphone recording and transcript editing."],
        ["frontend/src/components/ResultsPanel.jsx", "Per-attempt score and feedback presentation."],
        ["frontend/src/components/Dashboard.jsx", "Aggregate statistics, trend, and history table."],
    ], [2.15, 4.25], 7.5)

    doc.save(OUT)
    print(f"Created {OUT}")


if __name__ == "__main__":
    main()
