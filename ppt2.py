from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree

DG=RGBColor(0x1A,0x3A,0x2A); MG=RGBColor(0x1F,0x4A,0x35); LG=RGBColor(0x2D,0x6A,0x4F)
GD=RGBColor(0xD4,0xA0,0x17); WH=RGBColor(0xFF,0xFF,0xFF); PW=RGBColor(0xE8,0xF5,0xE9)
BL=RGBColor(0x25,0x63,0xEB); DB=RGBColor(0x1E,0x3A,0x8A); GR=RGBColor(0x10,0xB9,0x81)
AM=RGBColor(0xF5,0x9E,0x0B); PU=RGBColor(0x8B,0x5C,0xF6); DK=RGBColor(0x0F,0x17,0x2A)
GY=RGBColor(0x64,0x74,0x8B); SL=RGBColor(0xF1,0xF5,0xF9); CY=RGBColor(0x0E,0xA5,0xE9)

prs=Presentation()
prs.slide_width=Inches(13.33)
prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]

def R(s,l,t,w,h,c):
    sh=s.shapes.add_shape(1,Inches(l),Inches(t),Inches(w),Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=c; sh.line.fill.background(); return sh

def T(s,txt,l,t,w,h,sz,bold=False,col=None,align=PP_ALIGN.LEFT,italic=False):
    col=col or WH
    tb=s.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h))
    tf=tb.text_frame; tf.word_wrap=True
    p=tf.paragraphs[0]; p.alignment=align
    r=p.add_run(); r.text=txt
    r.font.size=Pt(sz); r.font.bold=bold; r.font.italic=italic; r.font.color.rgb=col
    return tb

def add_anim(shape, delay=0, effect='appear'):
    try:
        sp_id=shape.shape_id
        slide_el=shape._element.getparent().getparent()
        timing=slide_el.find(qn('p:timing'))
        if timing is None:
            xml='''<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="whenNotActive" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst/></p:cTn></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'''
            timing=etree.fromstring(xml); slide_el.append(timing)
        seq=timing.find('.//' + qn('p:seq'))
        inner=seq.find(qn('p:cTn'))
        cl=inner.find(qn('p:childTnLst'))
        if cl is None: cl=etree.SubElement(inner,qn('p:childTnLst'))
        pid=str(sp_id*10+delay)
        anim=f'''<p:par xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cTn id="{pid}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="clickEffect"><p:stCondLst><p:cond delay="{delay*200}"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="{pid}1" dur="1" fill="hold"/><p:tgtEl><p:spTgt spid="{sp_id}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par>'''
        cl.append(etree.fromstring(anim))
    except: pass
