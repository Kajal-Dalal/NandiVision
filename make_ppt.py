from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import os, glob

# ── Colors ──────────────────────────────────────────────────
DG  = RGBColor(0x1A,0x3A,0x2A)   # dark green
MG  = RGBColor(0x1F,0x4A,0x35)   # mid green
LG  = RGBColor(0x2D,0x6A,0x4F)   # light green
GD  = RGBColor(0xD4,0xA0,0x17)   # gold
WH  = RGBColor(0xFF,0xFF,0xFF)   # white
PW  = RGBColor(0xE8,0xF5,0xE9)   # pale white
BL  = RGBColor(0x25,0x63,0xEB)   # blue
DB  = RGBColor(0x1E,0x3A,0x8A)   # dark blue
GR  = RGBColor(0x10,0xB9,0x81)   # green accent
AM  = RGBColor(0xF5,0x9E,0x0B)   # amber
PU  = RGBColor(0x8B,0x5C,0xF6)   # purple
DK  = RGBColor(0x0F,0x17,0x2A)   # dark
GY  = RGBColor(0x64,0x74,0x8B)   # gray
SL  = RGBColor(0xF1,0xF5,0xF9)   # slate bg

IMG_GIR='c:\Users\Kajal Dalal\Desktop\NandiVision\ppt_imgs\Gir.jpg'
IMG_JAFF='c:\Users\Kajal Dalal\Desktop\NandiVision\ppt_imgs\Jaffarabadi.jpg'
IMG_JERS='c:\Users\Kajal Dalal\Desktop\NandiVision\ppt_imgs\jersey.jpg'
IMG_SAH='c:\Users\Kajal Dalal\Desktop\NandiVision\ppt_imgs\Sahiwal.jpg'
IMG_ONG='c:\Users\Kajal Dalal\Desktop\NandiVision\ppt_imgs\Ongole.jpg'
IMG_MUR='c:\Users\Kajal Dalal\Desktop\NandiVision\ppt_imgs\murrah.jpg'

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

# ── Helpers ──────────────────────────────────────────────────
def R(s,l,t,w,h,c,alpha=None):
    sh=s.shapes.add_shape(1,Inches(l),Inches(t),Inches(w),Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=c; sh.line.fill.background(); return sh

def T(s,text,l,t,w,h,sz,bold=False,col=WH,align=PP_ALIGN.LEFT,italic=False,wrap=True):
    tb=s.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h))
    tf=tb.text_frame; tf.word_wrap=wrap
    p=tf.paragraphs[0]; p.alignment=align
    r=p.add_run(); r.text=text
    r.font.size=Pt(sz); r.font.bold=bold; r.font.italic=italic; r.font.color.rgb=col

def IMG(s,path,l,t,w,h):
    if path and os.path.exists(path):
        s.shapes.add_picture(path,Inches(l),Inches(t),Inches(w),Inches(h))

def add_entrance(shape, effect="appear", delay_ms=0):
    """Add entrance animation to a shape."""
    try:
        spTree = shape._element.getparent()
        slide_el = spTree.getparent()
        timing = slide_el.find(qn('p:timing'))
        if timing is None:
            timing = etree.SubElement(slide_el, qn('p:timing'))
        tnLst = timing.find(qn('p:tnLst'))
        if tnLst is None:
            tnLst = etree.SubElement(timing, qn('p:tnLst'))
        par = tnLst.find(qn('p:par'))
        if par is None:
            par_xml = f'''<p:par xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
              <p:cTn id="1" dur="indefinite" restart="whenNotActive" nodeType="tmRoot">
                <p:childTnLst><p:seq concurrent="1" nextAc="seek">
                  <p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst/>
                  </p:cTn></p:seq></p:childTnLst></p:cTn></p:par>'''
            par = etree.fromstring(par_xml)
            tnLst.append(par)
        seq = par.find('.//' + qn('p:seq'))
        if seq is None: return
        inner = seq.find(qn('p:cTn'))
        if inner is None: return
        childTnLst = inner.find(qn('p:childTnLst'))
        if childTnLst is None:
            childTnLst = etree.SubElement(inner, qn('p:childTnLst'))
        sp_id = shape.shape_id
        anim_xml = f'''<p:par xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
          xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
          <p:cTn id="{sp_id*10}" presetID="1" presetClass="entr" presetSubtype="0"
            fill="hold" grpId="0" nodeType="clickEffect">
            <p:stCondLst><p:cond delay="{delay_ms}"/></p:stCondLst>
            <p:childTnLst>
              <p:set><p:cBhvr><p:cTn id="{sp_id*10+1}" dur="1" fill="hold"/>
                <p:tgtEl><p:spTgt spid="{sp_id}"/></p:tgtEl>
                <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
              </p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>
            </p:childTnLst>
          </p:cTn></p:par>'''
        childTnLst.append(etree.fromstring(anim_xml))
    except: pass


# ═══════════════════════════════════════════════════════════
# SLIDE 1 — TITLE (LPU Style)
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,DG); R(sl,0,0,13.33,7.5,MG)
# Small decorative circle top-right (fixed size)
circ=sl.shapes.add_shape(9,Inches(11.8),Inches(0.2),Inches(1.3),Inches(1.3))
circ.fill.solid(); circ.fill.fore_color.rgb=LG
circ.line.color.rgb=GD; circ.line.width=Pt(1.5)
# Gold left bar
R(sl,0.35,0.9,0.06,5.5,GD)
# University
T(sl,'LOVELY PROFESSIONAL UNIVERSITY',0.6,0.25,9,0.4,9,True,GD)
# Gold AI box
R(sl,0.55,0.85,0.7,0.65,GD)
T(sl,'AI',0.62,0.9,0.56,0.5,18,True,DG,PP_ALIGN.CENTER)
# Title
T(sl,'IMAGE-BASED',0.6,1.55,9,0.9,44,True,WH)
T(sl,'CATTLE & BUFFALO',0.6,2.4,9,1.0,44,True,GD)
T(sl,'BREED RECOGNITION FOR INDIA',0.6,3.35,9,0.75,28,True,WH)
# Divider
R(sl,0.6,4.2,8.5,0.04,GD)
# Subtitle
T(sl,'CattleAI  \u00b7  Deep Learning for Indian Livestock',0.6,4.35,9,0.45,13,False,PW,PP_ALIGN.LEFT,True)
T(sl,'Sourav  \u00b7  Astitva Yadav  \u00b7  Sachin Dhankhar  \u00b7  Anshul Saini  \u00b7  Kajal',0.6,4.9,9,0.4,12,False,WH)
T(sl,'Guide: Sushil Lekhi, Asst. Professor  |  CSE-439  |  Jan\u2013May 2026',0.6,5.35,9,0.4,12,False,PW)
# Bottom bar
R(sl,0,6.85,13.33,0.65,LG)
T(sl,'School of Computer Science & Engineering',0.3,6.9,7,0.45,11,False,WH)
T(sl,'Project Group: 2RGC0262',7.5,6.9,5.5,0.45,11,False,WH,PP_ALIGN.RIGHT)

# ═══════════════════════════════════════════════════════════
# SLIDE 2 — PROJECT OVERVIEW with image
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,SL)
R(sl,0,0,13.33,1.1,DB)
R(sl,0,1.1,0.06,6.4,BL)
T(sl,'Project Overview',0.3,0.2,12,0.7,28,True,WH)
T(sl,'What is NandiVision AI?',0.4,1.3,7.5,0.5,18,True,DK)
T(sl,'NandiVision AI is a full-stack web application that uses computer vision and AI to identify cattle and buffalo breeds from uploaded photos. It provides instant breed identification with confidence scores, detailed breed information, and comprehensive analytics.',0.4,1.9,7.5,1.1,12,False,RGBColor(0x33,0x41,0x55))
boxes=[('AI Engine','HSV color analysis + texture + background removal',BL),
       ('45+ Breeds','Indian, Pakistani & International breeds',GR),
       ('Full Stack','ASP.NET Core + Python FastAPI + SQLite',PU)]
for i,(ti,de,co) in enumerate(boxes):
    x=0.4+i*2.55
    R(sl,x,3.2,2.4,1.6,co)
    T(sl,ti,x+0.12,3.28,2.2,0.45,13,True,WH)
    T(sl,de,x+0.12,3.75,2.2,0.85,10,False,WH)
T(sl,'Key Highlights',0.4,5.05,7.5,0.4,14,True,DK)
for i,item in enumerate(['Real-time breed ID in under 3 seconds','Confidence scoring with color-coded results','Full prediction history with search & filter','Admin dashboard with live analytics charts']):
    T(sl,f'\u25b8  {item}',0.4+((i%2)*3.8),5.5+(i//2)*0.45,3.6,0.4,11,False,RGBColor(0x33,0x41,0x55))
# Project image on right
IMG(sl,IMG_GIR,8.2,1.3,4.8,3.5)
R(sl,8.2,4.9,4.8,0.5,BL)
T(sl,'Gir Cattle \u2014 Identified with 91.5% confidence',8.3,4.95,4.6,0.4,10,False,WH)

# ═══════════════════════════════════════════════════════════
# SLIDE 3 — TECH STACK
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,RGBColor(0xF8,0xFA,0xFC))
R(sl,0,0,13.33,1.1,DB)
T(sl,'Technology Stack',0.3,0.2,12,0.7,28,True,WH)
tech=[('Frontend',['ASP.NET Core MVC (Razor)','Bootstrap 5 + Custom CSS','Chart.js 4 Analytics','SignalR Real-time','Font Awesome 6'],BL),
      ('Backend',['ASP.NET Core 10 (.NET 10)','Entity Framework + SQLite','ASP.NET Identity Auth','Repository Pattern','Dependency Injection'],DB),
      ('AI / Python API',['Python 3.11 + FastAPI','NumPy + Pillow','HSV Color Histogram','Background Removal','45+ Breed Profiles'],GR),
      ('UI Features',['Dark / Light Mode','Particle Canvas Hero','Spotlight Search Ctrl+/','Confetti on Results','Page Transitions'],PU)]
for i,(ti,items,co) in enumerate(tech):
    x=0.3+(i%2)*6.5; y=1.3+(i//2)*2.9
    R(sl,x,y,6.2,2.6,co)
    T(sl,ti,x+0.2,y+0.1,5.8,0.5,15,True,WH)
    for j,item in enumerate(items):
        T(sl,f'\u25b8  {item}',x+0.2,y+0.65+j*0.36,5.6,0.35,10.5,False,WH)

# ═══════════════════════════════════════════════════════════
# SLIDE 4 — AI CLASSIFIER with images
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,SL)
R(sl,0,0,13.33,1.1,RGBColor(0x06,0x4E,0x3B))
T(sl,'AI Breed Classifier',0.3,0.2,12,0.7,28,True,WH)
T(sl,'How the AI Works \u2014 6-Step Pipeline',0.4,1.25,12,0.45,16,True,DK)
steps=[('1. Upload','User uploads JPG/PNG/WebP up to 10MB',BL),
       ('2. Preprocess','Resize to 160\u00d7160, remove background',GR),
       ('3. Extract','HSV histogram, edge density, center-crop',AM),
       ('4. Fast-Path','Black\u2192Murrah, White\u2192Ongole, Piebald\u2192Holstein',PU),
       ('5. Score','45 breed profiles scored against features',BL),
       ('6. Result','Top breed + confidence % + encyclopedia',GR)]
for i,(st,de,co) in enumerate(steps):
    x=0.3+(i%3)*4.35; y=1.8+(i//3)*1.85
    R(sl,x,y,4.1,1.65,co)
    T(sl,st,x+0.15,y+0.1,3.8,0.45,13,True,WH)
    T(sl,de,x+0.15,y+0.58,3.8,0.95,10,False,WH)
T(sl,'Background Removal: Green grass (52-168\u00b0) \u00b7 Blue sky (185-265\u00b0) \u00b7 Brown soil (15-62\u00b0) \u00b7 White walls (val>0.88)',0.4,6.9,12.5,0.4,9.5,False,GY)

# ═══════════════════════════════════════════════════════════
# SLIDE 5 — BREED DATABASE with images
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,RGBColor(0xF8,0xFA,0xFC))
R(sl,0,0,13.33,1.1,DB)
T(sl,'Breed Database \u2014 45+ Breeds',0.3,0.2,12,0.7,28,True,WH)
cats=[('Indian Buffalo (10)',['Murrah','Nili-Ravi','Jaffarabadi','Surti','Mehsana','Bhadawari','Nagpuri','Pandharpuri','Toda','Chilika'],BL),
      ('Indian Cattle (14)',['Gir','Sahiwal','Red Sindhi','Tharparkar','Kankrej','Ongole','Hariana','Rathi','Deoni','Hallikar','Amrit Mahal','Khillari','Nimari','Vechur'],GR),
      ('International Cattle (14)',['Holstein Friesian','Jersey','Hereford','Angus','Simmental','Limousin','Charolais','Brown Swiss','Ayrshire','Guernsey','Shorthorn','Brahman','Wagyu','Zebu'],AM),
      ('International Buffalo (3)',['Mediterranean Buffalo','Carabao','Swamp Buffalo'],PU)]
for i,(ti,breeds,co) in enumerate(cats):
    x=0.3+(i%2)*6.5; y=1.3+(i//2)*2.85
    R(sl,x,y,6.2,0.48,co)
    T(sl,ti,x+0.15,y+0.06,5.9,0.38,13,True,WH)
    T(sl,'  \u00b7  '.join(breeds),x+0.15,y+0.58,5.9,2.0,9.5,False,DK)
# Breed images strip at bottom
for img,lbl,x in [(IMG_MUR,'Murrah',0.3),(IMG_GIR,'Gir',2.85),(IMG_JAFF,'Jaffarabadi',5.4),(IMG_JERS,'Jersey',7.95),(IMG_SAH,'Sahiwal',10.5)]:
    IMG(sl,img,x,5.8,2.3,1.4)
    R(sl,x,7.2,2.3,0.25,DK)
    T(sl,lbl,x,7.22,2.3,0.22,9,True,WH,PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════
# SLIDE 6 — KEY FEATURES (dark)
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,DK)
R(sl,0,0,13.33,1.1,BL)
T(sl,'Key Features',0.3,0.2,12,0.7,28,True,WH)
feats=[('\U0001f50d AI Breed ID','Upload any photo \u2192 instant breed + confidence in <3s',BL),
       ('\U0001f4ca Analytics','6 Chart.js charts: trends, distribution, hourly, weekly',GR),
       ('\U0001f30d 45+ Breeds','Indian, Pakistani & International cattle and buffalo',AM),
       ('\U0001f319 Dark Mode','Full dark/light theme, persisted in localStorage',PU),
       ('\u26a1 Animations','Particle canvas, confetti, cursor glow, page transitions',RGBColor(0x0E,0xA5,0xE9)),
       ('\U0001f50e Spotlight','Ctrl+/ opens VS Code-style command palette',RGBColor(0xF4,0x72,0xB6)),
       ('\U0001f4f1 Responsive','Works on mobile, tablet, desktop fully',GR),
       ('\U0001f4dc History','Search, filter, grid/list view toggle',BL),
       ('\U0001f3af Result Page','Diet, care guide, fun facts, comparison bars',AM)]
for i,(ti,de,co) in enumerate(feats):
    x=0.3+(i%3)*4.35; y=1.3+(i//3)*1.9
    R(sl,x,y,4.1,1.7,RGBColor(0x1E,0x29,0x3B))
    sh=sl.shapes.add_shape(1,Inches(x),Inches(y),Inches(0.06),Inches(1.7))
    sh.fill.solid(); sh.fill.fore_color.rgb=co; sh.line.fill.background()
    T(sl,ti,x+0.2,y+0.15,3.7,0.45,12,True,WH)
    T(sl,de,x+0.2,y+0.62,3.7,0.9,9.5,False,RGBColor(0x94,0xA3,0xB8))

# ═══════════════════════════════════════════════════════════
# SLIDE 7 — SYSTEM ARCHITECTURE
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,SL)
R(sl,0,0,13.33,1.1,DB)
T(sl,'System Architecture',0.3,0.2,12,0.7,28,True,WH)
arch=[(0.3,1.4,'Browser / Client',['HTML + CSS + JS','Bootstrap 5','Chart.js','SignalR Client'],BL),
      (3.8,1.4,'ASP.NET Core MVC',['Controllers','Razor Views','Identity Auth','EF Core + SQLite'],DB),
      (7.3,1.4,'Python FastAPI',['HSV Classifier','Background Removal','45 Breed Profiles','REST /predict'],GR),
      (10.8,1.4,'Database',['SQLite (dev)','AspNetUsers','BreedPredictions','BreedInfos'],AM)]
for x,y,ti,items,co in arch:
    R(sl,x,y,2.9,3.2,co)
    T(sl,ti,x+0.15,y+0.1,2.6,0.5,12,True,WH)
    for j,item in enumerate(items):
        T(sl,f'\u25b8  {item}',x+0.15,y+0.65+j*0.55,2.6,0.5,10,False,WH)
for ax in [3.2,6.7,10.2]:
    R(sl,ax,2.85,0.6,0.12,GY)
    T(sl,'\u2192',ax+0.08,2.7,0.44,0.4,16,True,GY)
T(sl,'Data Flow',0.4,4.85,12,0.4,15,True,DK)
T(sl,'User uploads image \u2192 ASP.NET Controller validates & saves \u2192 Calls Python FastAPI /predict \u2192 AI returns breed + confidence \u2192 Saved to SQLite \u2192 Result page rendered with breed details, diet, care guide, fun facts',0.4,5.3,12.5,0.9,11,False,GY)

# ═══════════════════════════════════════════════════════════
# SLIDE 8 — PAGES & UI with images
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,DK)
R(sl,0,0,13.33,1.1,PU)
T(sl,'Pages & UI Highlights',0.3,0.2,12,0.7,28,True,WH)
pages=[('Home Page',['Particle network canvas hero','Typed breed name animation','Live ticker with predictions','3D tilt feature cards','Breed explorer with search','Testimonials marquee'],BL),
       ('Upload Page',['Two-panel layout','Drag & drop with AI scan overlay','Step-by-step progress animation','Format badges & tips panel','Supported breeds quick view'],GR),
       ('Result Page',['Dynamic hero (color by confidence)','Animated SVG confidence ring','Letter-by-letter breed reveal','Diet, Stats, Care, Fun Fact tabs','Confetti on high confidence'],AM),
       ('Analytics',['6 Chart.js charts','KPI cards with counters','Breed performance table','Insights & recommendations','JSON export'],PU)]
for i,(ti,items,co) in enumerate(pages):
    x=0.3+(i%2)*6.5; y=1.3+(i//2)*2.9
    R(sl,x,y,6.2,2.7,RGBColor(0x1E,0x29,0x3B))
    R(sl,x,y,6.2,0.5,co)
    T(sl,ti,x+0.2,y+0.07,5.8,0.38,13,True,WH)
    for j,item in enumerate(items):
        T(sl,f'\u25b8  {item}',x+0.2,y+0.6+j*0.38,5.8,0.36,10,False,RGBColor(0xCB,0xD5,0xE1))

# ═══════════════════════════════════════════════════════════
# SLIDE 9 — BREED RESULT with real image
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,SL)
R(sl,0,0,13.33,1.1,RGBColor(0x06,0x4E,0x3B))
T(sl,'Breed Result \u2014 Rich Information',0.3,0.2,12,0.7,28,True,WH)
T(sl,'Each breed result includes 4 interactive tabs with detailed information:',0.4,1.25,12,0.4,14,True,DK)
tabs=[('\U0001f33f Diet & Nutrition',['What the breed eats (specific per breed)','Water needs (30-60 L/day)','Daily feed amount & frequency','Supplements & mineral needs'],GR),
      ('\U0001f4ca Key Stats',['Milk yield (e.g. 25-40 L/day for Holstein)','Lifespan, body weight','Temperament & climate','Primary use (dairy/beef/draft)'],BL),
      ('\u2764\ufe0f Care Guide',['Housing requirements','Vaccination schedule','Grooming & health checks','Exercise & breeding info'],AM),
      ('\U0001f4a1 Fun Fact',['Unique fact per breed','Color, climate, use tags','e.g. Wagyu farms play classical music','e.g. Gir cattle exported to Brazil'],PU)]
for i,(ti,items,co) in enumerate(tabs):
    x=0.3+(i%2)*6.5; y=1.8+(i//2)*2.55
    R(sl,x,y,6.2,2.35,co)
    T(sl,ti,x+0.2,y+0.1,5.8,0.45,13,True,WH)
    for j,item in enumerate(items):
        T(sl,f'\u25b8  {item}',x+0.2,y+0.6+j*0.4,5.8,0.38,10.5,False,WH)
# Real image
IMG(sl,IMG_JAFF,9.5,1.3,3.5,2.5)
R(sl,9.5,3.85,3.5,0.45,DK)
T(sl,'Jaffarabadi \u2014 88.0% confidence',9.55,3.9,3.4,0.38,9.5,False,WH)

# ═══════════════════════════════════════════════════════════
# SLIDE 10 — SETUP & DEPLOYMENT
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,RGBColor(0xF8,0xFA,0xFC))
R(sl,0,0,13.33,1.1,DB)
T(sl,'Setup & Running the Project',0.3,0.2,12,0.7,28,True,WH)
R(sl,0.3,1.3,6.0,2.8,BL)
T(sl,'1. Start Python AI API',0.5,1.4,5.6,0.45,14,True,WH)
for j,item in enumerate(['cd NandiVision/AI_API','pip install fastapi uvicorn pillow numpy','python main.py','API runs on http://localhost:8000','Supports /predict, /health, /breeds']):
    T(sl,f'\u25b8  {item}',0.5,1.9+j*0.36,5.6,0.34,10.5,False,WH)
R(sl,6.8,1.3,6.2,2.8,GR)
T(sl,'2. Start .NET Web App',7.0,1.4,5.8,0.45,14,True,WH)
for j,item in enumerate(['cd NandiVision','dotnet run --project NandiVision.csproj','App runs on http://localhost:5044','SQLite DB auto-created on first run','Seeds admin + user accounts automatically']):
    T(sl,f'\u25b8  {item}',7.0,1.9+j*0.36,5.8,0.34,10.5,False,WH)
T(sl,'Default Credentials',0.4,4.3,12,0.4,15,True,DK)
R(sl,0.3,4.75,6.0,1.5,DB)
T(sl,'Admin Account',0.5,4.85,5.6,0.4,12,True,WH)
T(sl,'Email: admin@nandivision.com\nPassword: Admin@123',0.5,5.3,5.6,0.8,11,False,RGBColor(0xBF,0xDB,0xFE))
R(sl,6.8,4.75,6.2,1.5,RGBColor(0x06,0x4E,0x3B))
T(sl,'User Account',7.0,4.85,5.8,0.4,12,True,WH)
T(sl,'Email: aryandalal081@gmail.com\nPassword: Aryan@123',7.0,5.3,5.8,0.8,11,False,RGBColor(0x6E,0xE7,0xB7))
T(sl,'Requirements: .NET 10 SDK  \u00b7  Python 3.11+  \u00b7  pip install python-pptx fastapi uvicorn pillow numpy',0.4,6.5,12.5,0.5,10,False,GY)

# ═══════════════════════════════════════════════════════════
# SLIDE 11 — THANK YOU
# ═══════════════════════════════════════════════════════════
sl = prs.slides.add_slide(blank)
R(sl,0,0,13.33,7.5,DG); R(sl,0,0,13.33,7.5,MG)
circ2=sl.shapes.add_shape(9,Inches(11.8),Inches(0.2),Inches(1.3),Inches(1.3))
circ2.fill.solid(); circ2.fill.fore_color.rgb=LG
circ2.line.color.rgb=GD; circ2.line.width=Pt(1.5)
R(sl,0,3.3,13.33,0.05,GD)
R(sl,0,6.85,13.33,0.65,LG)
T(sl,'Thank You',1,0.9,11,1.2,54,True,WH,PP_ALIGN.CENTER)
T(sl,'NandiVision AI \u2014 Intelligent Livestock Breed Recognition',1,2.4,11,0.6,20,False,PW,PP_ALIGN.CENTER)
T(sl,'ASP.NET Core 10  \u00b7  Python FastAPI  \u00b7  AI Visual Classifier  \u00b7  45+ Breeds',1,3.1,11,0.5,13,False,RGBColor(0x93,0xC5,0xFD),PP_ALIGN.CENTER)
T(sl,'http://localhost:5044',1,3.8,11,0.5,15,True,GD,PP_ALIGN.CENTER)
T(sl,'Sourav  \u00b7  Astitva Yadav  \u00b7  Sachin Dhankhar  \u00b7  Anshul Saini  \u00b7  Kajal',1,4.5,11,0.45,13,False,PW,PP_ALIGN.CENTER)
T(sl,'Guide: Sushil Lekhi, Asst. Professor  |  CSE-439  |  Jan\u2013May 2026',1,5.0,11,0.4,12,False,RGBColor(0x86,0xEF,0xAC),PP_ALIGN.CENTER)
T(sl,'School of Computer Science & Engineering',0.3,6.9,7,0.45,11,False,WH)
T(sl,'Project Group: 2RGC0262',7.5,6.9,5.5,0.45,11,False,WH,PP_ALIGN.RIGHT)

# ── Save ────────────────────────────────────────────────────
out = r'c:\Users\Kajal Dalal\Desktop\NandiVision_Final.pptx'
prs.save(out)
print(f'Saved: {out}  ({len(prs.slides)} slides)')



