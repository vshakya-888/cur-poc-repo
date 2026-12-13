import zipfile, sys
from lxml import etree
W="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
ORD={
"pPr":"pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange".split(),
"rPr":"rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath".split(),
"tblPr":"tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription".split(),
"tcPr":"cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark".split(),
"sectPr":"headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid printerSettings".split(),
"trPr":"cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden".split(),
}
def check(path):
    z=zipfile.ZipFile(path); bad=0; total=0
    for name in z.namelist():
        if not name.startswith("word/") or not name.endswith(".xml"): continue
        root=etree.fromstring(z.read(name))
        for tag,order in ORD.items():
            for el in root.iter("{%s}%s"%(W,tag)):
                total+=1
                idx=[]
                for ch in el:
                    ln=etree.QName(ch).localname
                    if ln in order: idx.append(order.index(ln))
                if idx!=sorted(idx):
                    bad+=1
                    if bad<=5: print("  order violation in",name,tag,[etree.QName(c).localname for c in el])
    print(path.split('/')[-1][:50],"| property elements checked:",total,"| violations:",bad)
for f in sys.argv[1:]: check(f)
