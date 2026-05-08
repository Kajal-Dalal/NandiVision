from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import sys

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

BLUE   = RGBColor(0x25, 0x63, 0xEB)
DBLUE  = RGBColor(0x1E, 0x3A, 0x8A)
GREEN  = RGBColor(0x10, 0xB9, 0x81)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
GRAY   = RGBColor(0x64, 0x74, 0x8B)
DARK   = RGBColor(0x0F, 0x17, 0x2A)
AMBER  = RGBColor(0xF5, 0x9E, 0x0B)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)
CYAN   = RGBColor(0x0E, 0xA5, 0xE9)

blank = prs.slide_layouts[6]

def add_rect(slide, l, t, w, h, fill, alpha=None):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    s.line.fill.background()
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    return s

def add_text(slide, text, l, t, w, h, size, bold=False, color=WHITE, align=PP_ALIGN.LEFT, wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color

def add_bullet_box(slide, items, l, t, w, h, size=14, color=WHITE, icon="•"):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = f"{icon}  {item}"
        run.font.size = Pt(size)
        run.font.color.rgb = color

# ─────────────────────────────────────────────────────────────
# SLIDE 1 — TITLE
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, DBLUE)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0x1E,0x40,0xAF))
# Accent bar
add_rect(sl, 0, 6.8, 13.33, 0.7, BLUE)
# Green accent line
add_rect(sl, 0, 3.2, 13.33, 0.06, GREEN)
add_text(sl, "NandiVision AI", 1, 1.2, 11, 1.2, 54, True, WHITE, PP_ALIGN.CENTER)
add_text(sl, "Intelligent Livestock Breed Recognition System", 1, 2.5, 11, 0.7, 22, False, RGBColor(0xBF,0xDB,0xFE), PP_ALIGN.CENTER)
add_text(sl, "AI-Powered · 45+ Breeds · Real-time Analytics · ASP.NET Core + Python FastAPI", 1, 3.4, 11, 0.5, 14, False, RGBColor(0x93,0xC5,0xFD), PP_ALIGN.CENTER)
add_text(sl, "Kajal Dalal  |  2026", 1, 6.85, 11, 0.5, 13, False, RGBColor(0xBF,0xDB,0xFE), PP_ALIGN.CENTER)

# ─────────────────────────────────────────────────────────────
# SLIDE 2 — PROJECT OVERVIEW
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF1,0xF5,0xF9))
add_rect(sl, 0, 0, 13.33, 1.1, DBLUE)
add_rect(sl, 0, 1.1, 0.06, 6.4, BLUE)
add_text(sl, "Project Overview", 0.3, 0.2, 12, 0.7, 28, True, WHITE)
add_text(sl, "What is NandiVision AI?", 0.4, 1.3, 12, 0.5, 18, True, DARK)
add_text(sl, "NandiVision AI is a full-stack web application that uses computer vision and AI to identify cattle and buffalo breeds from uploaded photos. It provides instant breed identification with confidence scores, detailed breed information, and comprehensive analytics.", 0.4, 1.9, 8.5, 1.2, 13, False, GRAY)

# 3 feature boxes
boxes = [
    ("AI Engine", "HSV color analysis + texture features + background removal", BLUE),
    ("45+ Breeds", "Indian, Pakistani & International cattle and buffalo breeds", GREEN),
    ("Full Stack", "ASP.NET Core MVC + Python FastAPI + SQLite + SignalR", PURPLE),
]
for i, (title, desc, col) in enumerate(boxes):
    x = 0.4 + i * 4.3
    add_rect(sl, x, 3.3, 4.0, 1.8, col)
    add_text(sl, title, x+0.2, 3.45, 3.6, 0.5, 16, True, WHITE)
    add_text(sl, desc, x+0.2, 3.95, 3.6, 0.9, 11, False, WHITE)

add_text(sl, "Key Highlights", 0.4, 5.3, 12, 0.4, 16, True, DARK)
add_bullet_box(sl, [
    "Real-time breed identification in under 3 seconds",
    "Confidence scoring with color-coded results",
    "Full prediction history with search & filter",
    "Admin dashboard with live analytics charts",
], 0.4, 5.7, 12, 1.5, 12, GRAY)

# ─────────────────────────────────────────────────────────────
# SLIDE 3 — TECH STACK
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF8,0xFA,0xFC))
add_rect(sl, 0, 0, 13.33, 1.1, DBLUE)
add_text(sl, "Technology Stack", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

tech = [
    ("Frontend", ["ASP.NET Core MVC (Razor Views)", "Bootstrap 5 + Custom CSS", "Chart.js 4 (Analytics)", "SignalR (Real-time updates)", "Font Awesome 6 Icons"], BLUE),
    ("Backend", ["ASP.NET Core 10 (.NET 10)", "Entity Framework Core + SQLite", "ASP.NET Identity (Auth)", "Repository Pattern", "Dependency Injection"], GREEN),
    ("AI / Python API", ["Python 3.11 + FastAPI", "NumPy + Pillow (Image Analysis)", "HSV Color Histogram", "Background Removal Algorithm", "45+ Breed Profiles"], AMBER),
    ("Features", ["Dark / Light Mode", "Responsive Design", "Scroll Animations", "Particle Canvas", "Spotlight Search (Ctrl+/)"], PURPLE),
]
for i, (title, items, col) in enumerate(tech):
    x = 0.3 + (i % 2) * 6.5
    y = 1.4 + (i // 2) * 2.9
    add_rect(sl, x, y, 6.2, 2.6, col)
    add_text(sl, title, x+0.2, y+0.1, 5.8, 0.5, 16, True, WHITE)
    add_bullet_box(sl, items, x+0.2, y+0.6, 5.8, 1.8, 11, WHITE, "▸")

# ─────────────────────────────────────────────────────────────
# SLIDE 4 — AI CLASSIFIER
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF1,0xF5,0xF9))
add_rect(sl, 0, 0, 13.33, 1.1, RGBColor(0x06,0x4E,0x3B))
add_text(sl, "AI Breed Classifier", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

add_text(sl, "How the AI Works", 0.4, 1.3, 12, 0.5, 18, True, DARK)
steps = [
    ("1. Upload", "User uploads JPG/PNG/WebP image (up to 10MB)"),
    ("2. Preprocess", "Image resized to 160×160, background removed (grass, sky, soil)"),
    ("3. Feature Extract", "HSV color histogram, dark/bright pixel fractions, edge density, center-crop analysis"),
    ("4. Fast-Path Rules", "Jet-black → Murrah, White+low-sat → Ongole, Piebald → Holstein Friesian"),
    ("5. Score Profiles", "Each of 45 breed profiles scored against extracted features"),
    ("6. Result", "Top breed returned with confidence % and full breed encyclopedia"),
]
for i, (step, desc) in enumerate(steps):
    x = 0.4 + (i % 3) * 4.3
    y = 1.9 + (i // 3) * 2.0
    add_rect(sl, x, y, 4.0, 1.7, GREEN if i == 5 else BLUE)
    add_text(sl, step, x+0.15, y+0.1, 3.7, 0.45, 14, True, WHITE)
    add_text(sl, desc, x+0.15, y+0.55, 3.7, 1.0, 10, False, WHITE)

add_text(sl, "Background Removal: Green grass (hue 52-168°) · Blue sky (185-265°) · Brown soil (15-62°) · White walls (val>0.88)", 0.4, 6.9, 12.5, 0.4, 10, False, GRAY)

# ─────────────────────────────────────────────────────────────
# SLIDE 5 — BREEDS DATABASE
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF8,0xFA,0xFC))
add_rect(sl, 0, 0, 13.33, 1.1, DBLUE)
add_text(sl, "Breed Database — 45+ Breeds", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

categories = [
    ("Indian Buffalo (10)", ["Murrah","Nili-Ravi","Jaffarabadi","Surti","Mehsana","Bhadawari","Nagpuri","Pandharpuri","Toda","Chilika"], BLUE),
    ("Indian Cattle (14)", ["Gir","Sahiwal","Red Sindhi","Tharparkar","Kankrej","Ongole","Hariana","Rathi","Deoni","Hallikar","Amrit Mahal","Khillari","Nimari","Vechur"], GREEN),
    ("International Cattle (14)", ["Holstein Friesian","Jersey","Hereford","Angus","Simmental","Limousin","Charolais","Brown Swiss","Ayrshire","Guernsey","Shorthorn","Brahman","Wagyu","Zebu"], AMBER),
    ("International Buffalo (3)", ["Mediterranean Buffalo","Carabao","Swamp Buffalo"], PURPLE),
]
for i, (title, breeds, col) in enumerate(categories):
    x = 0.3 + (i % 2) * 6.5
    y = 1.3 + (i // 2) * 2.9
    add_rect(sl, x, y, 6.2, 0.5, col)
    add_text(sl, title, x+0.15, y+0.05, 5.9, 0.4, 14, True, WHITE)
    add_text(sl, "  ·  ".join(breeds), x+0.15, y+0.6, 5.9, 2.0, 10, False, DARK)

# ─────────────────────────────────────────────────────────────
# SLIDE 6 — KEY FEATURES
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0x0F,0x17,0x2A))
add_rect(sl, 0, 0, 13.33, 1.1, BLUE)
add_text(sl, "Key Features", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

features = [
    ("🔍 AI Breed ID", "Upload any photo → instant breed + confidence score in <3 seconds", BLUE),
    ("📊 Analytics", "6 interactive charts: trends, distribution, hourly, weekly, confidence ranges", GREEN),
    ("🌍 45+ Breeds", "Indian, Pakistani & International cattle and buffalo breeds", AMBER),
    ("🌙 Dark Mode", "Full dark/light theme with smooth transitions, persisted in localStorage", PURPLE),
    ("⚡ Animations", "Particle canvas, confetti, cursor glow, magnetic buttons, page transitions", CYAN),
    ("🔎 Spotlight", "Ctrl+/ opens VS Code-style command palette for quick navigation", RGBColor(0xF4,0x72,0xB6)),
    ("📱 Responsive", "Works on mobile, tablet, desktop — fully responsive layout", GREEN),
    ("📜 History", "Full prediction history with search, filter, grid/list view toggle", BLUE),
    ("🎯 Result Page", "Diet info, care guide, fun facts, breed stats, comparison bars", AMBER),
]
for i, (title, desc, col) in enumerate(features):
    x = 0.3 + (i % 3) * 4.35
    y = 1.3 + (i // 3) * 1.9
    add_rect(sl, x, y, 4.1, 1.7, RGBColor(0x1E,0x29,0x3B))
    s = sl.shapes.add_shape(1, Inches(x), Inches(y), Inches(0.06), Inches(1.7))
    s.fill.solid(); s.fill.fore_color.rgb = col; s.line.fill.background()
    add_text(sl, title, x+0.2, y+0.15, 3.7, 0.45, 13, True, WHITE)
    add_text(sl, desc, x+0.2, y+0.6, 3.7, 0.9, 10, False, RGBColor(0x94,0xA3,0xB8))

# ─────────────────────────────────────────────────────────────
# SLIDE 7 — SYSTEM ARCHITECTURE
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF1,0xF5,0xF9))
add_rect(sl, 0, 0, 13.33, 1.1, DBLUE)
add_text(sl, "System Architecture", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

# Architecture boxes
arch = [
    (0.3, 1.4, "Browser / Client", ["HTML + CSS + JS", "Bootstrap 5", "Chart.js", "SignalR Client"], BLUE),
    (3.8, 1.4, "ASP.NET Core MVC", ["Controllers", "Razor Views", "Identity Auth", "EF Core + SQLite"], DBLUE),
    (7.3, 1.4, "Python FastAPI", ["HSV Classifier", "Background Removal", "45 Breed Profiles", "REST /predict"], GREEN),
    (10.8, 1.4, "Database", ["SQLite (dev)", "AspNetUsers", "BreedPredictions", "BreedInfos"], AMBER),
]
for x, y, title, items, col in arch:
    add_rect(sl, x, y, 2.9, 3.2, col)
    add_text(sl, title, x+0.15, y+0.1, 2.6, 0.5, 13, True, WHITE)
    add_bullet_box(sl, items, x+0.15, y+0.65, 2.6, 2.3, 11, WHITE, "▸")

# Arrows
for ax in [3.2, 6.7, 10.2]:
    add_rect(sl, ax, 2.8, 0.6, 0.15, GRAY)
    add_text(sl, "→", ax+0.1, 2.65, 0.4, 0.4, 16, True, GRAY)

add_text(sl, "Data Flow", 0.4, 4.9, 12, 0.4, 16, True, DARK)
add_text(sl, "User uploads image → ASP.NET Controller validates & saves → Calls Python FastAPI /predict → AI returns breed + confidence → Saved to SQLite → Result page rendered with breed details, diet, care guide, fun facts", 0.4, 5.35, 12.5, 0.9, 12, False, GRAY)

# ─────────────────────────────────────────────────────────────
# SLIDE 8 — PAGES & UI
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0x0F,0x17,0x2A))
add_rect(sl, 0, 0, 13.33, 1.1, PURPLE)
add_text(sl, "Pages & UI Highlights", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

pages = [
    ("Home Page", ["Particle network canvas hero", "Typed breed name animation", "Live ticker with predictions", "3D tilt feature cards", "Breed explorer with search", "Testimonials marquee"], BLUE),
    ("Upload Page", ["Two-panel layout", "Drag & drop with AI scan overlay", "Step-by-step progress animation", "Format badges & tips panel", "Supported breeds quick view"], GREEN),
    ("Result Page", ["Dynamic hero (color by confidence)", "Animated SVG confidence ring", "Letter-by-letter breed reveal", "Diet, Stats, Care, Fun Fact tabs", "Comparison bars", "Confetti on high confidence"], AMBER),
    ("Analytics", ["6 Chart.js charts", "KPI cards with counters", "Breed performance table", "Insights & recommendations", "JSON export", "Scroll reveal animations"], PURPLE),
]
for i, (title, items, col) in enumerate(pages):
    x = 0.3 + (i % 2) * 6.5
    y = 1.3 + (i // 2) * 2.9
    add_rect(sl, x, y, 6.2, 2.7, RGBColor(0x1E,0x29,0x3B))
    add_rect(sl, x, y, 6.2, 0.5, col)
    add_text(sl, title, x+0.2, y+0.07, 5.8, 0.38, 14, True, WHITE)
    add_bullet_box(sl, items, x+0.2, y+0.6, 5.8, 1.9, 11, RGBColor(0xCB,0xD5,0xE1), "▸")

# ─────────────────────────────────────────────────────────────
# SLIDE 9 — BREED RESULT DETAILS
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF1,0xF5,0xF9))
add_rect(sl, 0, 0, 13.33, 1.1, RGBColor(0x06,0x4E,0x3B))
add_text(sl, "Breed Result — Rich Information", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

add_text(sl, "Each breed result includes 4 interactive tabs:", 0.4, 1.25, 12, 0.4, 15, True, DARK)

tabs = [
    ("🌿 Diet & Nutrition", ["What the breed eats (specific per breed)", "Water needs (30-60 L/day)", "Daily feed amount", "Feeding frequency & supplements"], GREEN),
    ("📊 Key Stats", ["Milk yield (e.g. 25-40 L/day for Holstein)", "Lifespan, body weight", "Temperament & climate", "Primary use (dairy/beef/draft)"], BLUE),
    ("❤️ Care Guide", ["Housing requirements", "Vaccination schedule", "Grooming & health checks", "Exercise & breeding info"], AMBER),
    ("💡 Fun Fact", ["Unique fact per breed", "Color, climate, use tags", "e.g. Wagyu farms play classical music", "e.g. Gir cattle exported to Brazil"], PURPLE),
]
for i, (title, items, col) in enumerate(tabs):
    x = 0.3 + (i % 2) * 6.5
    y = 1.8 + (i // 2) * 2.6
    add_rect(sl, x, y, 6.2, 2.4, col)
    add_text(sl, title, x+0.2, y+0.1, 5.8, 0.45, 14, True, WHITE)
    add_bullet_box(sl, items, x+0.2, y+0.6, 5.8, 1.6, 11, WHITE, "▸")

# ─────────────────────────────────────────────────────────────
# SLIDE 10 — SETUP & DEPLOYMENT
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0xF8,0xFA,0xFC))
add_rect(sl, 0, 0, 13.33, 1.1, DBLUE)
add_text(sl, "Setup & Running the Project", 0.3, 0.2, 12, 0.7, 28, True, WHITE)

add_rect(sl, 0.3, 1.3, 6.0, 2.8, BLUE)
add_text(sl, "1. Start Python AI API", 0.5, 1.4, 5.6, 0.45, 14, True, WHITE)
add_bullet_box(sl, [
    "cd NandiVision/AI_API",
    "pip install fastapi uvicorn pillow numpy",
    "python main.py",
    "API runs on http://localhost:8000",
    "Supports /predict, /health, /breeds endpoints",
], 0.5, 1.9, 5.6, 2.0, 11, WHITE, "▸")

add_rect(sl, 6.8, 1.3, 6.2, 2.8, GREEN)
add_text(sl, "2. Start .NET Web App", 7.0, 1.4, 5.8, 0.45, 14, True, WHITE)
add_bullet_box(sl, [
    "cd NandiVision",
    "dotnet run --project NandiVision.csproj",
    "App runs on http://localhost:5044",
    "SQLite DB auto-created on first run",
    "Seeds admin + user accounts automatically",
], 7.0, 1.9, 5.8, 2.0, 11, WHITE, "▸")

add_text(sl, "Default Credentials", 0.4, 4.3, 12, 0.4, 16, True, DARK)
add_rect(sl, 0.3, 4.75, 6.0, 1.5, DBLUE)
add_text(sl, "Admin Account", 0.5, 4.85, 5.6, 0.4, 13, True, WHITE)
add_text(sl, "Email: admin@nandivision.com\nPassword: Admin@123", 0.5, 5.3, 5.6, 0.8, 12, False, RGBColor(0xBF,0xDB,0xFE))

add_rect(sl, 6.8, 4.75, 6.2, 1.5, RGBColor(0x06,0x4E,0x3B))
add_text(sl, "User Account", 7.0, 4.85, 5.8, 0.4, 13, True, WHITE)
add_text(sl, "Email: aryandalal081@gmail.com\nPassword: Aryan@123", 7.0, 5.3, 5.8, 0.8, 12, False, RGBColor(0x6E,0xE7,0xB7))

add_text(sl, "Requirements: .NET 10 SDK  ·  Python 3.11+  ·  pip install python-pptx fastapi uvicorn pillow numpy", 0.4, 6.5, 12.5, 0.5, 11, False, GRAY)

# ─────────────────────────────────────────────────────────────
# SLIDE 11 — THANK YOU
# ─────────────────────────────────────────────────────────────
sl = prs.slides.add_slide(blank)
add_rect(sl, 0, 0, 13.33, 7.5, DBLUE)
add_rect(sl, 0, 0, 13.33, 7.5, RGBColor(0x1E,0x3A,0x8A))
add_rect(sl, 0, 3.3, 13.33, 0.06, GREEN)
add_rect(sl, 0, 6.8, 13.33, 0.7, BLUE)
add_text(sl, "Thank You", 1, 1.0, 11, 1.2, 54, True, WHITE, PP_ALIGN.CENTER)
add_text(sl, "NandiVision AI — Intelligent Livestock Breed Recognition", 1, 2.5, 11, 0.6, 20, False, RGBColor(0xBF,0xDB,0xFE), PP_ALIGN.CENTER)
add_text(sl, "Built with  ASP.NET Core 10  ·  Python FastAPI  ·  AI Visual Classifier  ·  45+ Breeds", 1, 3.4, 11, 0.5, 14, False, RGBColor(0x93,0xC5,0xFD), PP_ALIGN.CENTER)
add_text(sl, "http://localhost:5044", 1, 4.2, 11, 0.5, 16, True, GREEN, PP_ALIGN.CENTER)
add_text(sl, "Kajal Dalal  |  2026", 1, 6.85, 11, 0.4, 13, False, RGBColor(0xBF,0xDB,0xFE), PP_ALIGN.CENTER)

out = r"c:\Users\Kajal Dalal\Desktop\NandiVision_Presentation.pptx"
prs.save(out)
print(f"PPT saved: {out}")
