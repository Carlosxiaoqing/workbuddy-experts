#!/usr/bin/env python3
"""Draw optional original WorkBuddy listing card icons, no third-party assets."""
import struct,zlib
from pathlib import Path

N=512
BASE=Path(__file__).resolve().parent
COLORS={
 "rewrite-chinese":((21,37,69),(26,118,124),"pen"),
 "invoice-expense-sheet":((18,56,62),(16,133,113),"quote"),
 "lesson-plan-deck":((22,54,72),(35,137,107),"slides"),
 "pptx-text-restyle":((46,31,71),(132,78,144),"slides"),
 "excel-merge-review":((12,52,63),(27,135,113),"csv"),
 "image-pdf-to-excel":((22,43,77),(14,131,123),"scan_table"),
 "evidence-report":((21,44,66),(17,122,131),"evidence"),
 "word-template-format":((32,49,100),(48,102,188),"typeset"),
 "rename-plan-preflight":((32,48,85),(100,125,188),"rename"),
 "pptx-handoff-check":((77,41,61),(180,112,116),"slides"),
 "meeting-action-proof":((40,66,61),(84,155,132),"meeting"),
 "word-template-confirmed":((24,62,86),(65,129,176),"word"),
 "csv-import-fidelity":((23,60,58),(57,149,113),"csv"),
}

def write(key,bg,mid,mode):
    pixels=[[(bg[0]+int(9*x/N),bg[1]+int(14*y/N),bg[2]+int(12*x/N)) for x in range(N)] for y in range(N)]
    paper=(238,240,217)
    ink=(46,68,79)
    pale=(201,220,199)
    spark=(235,185,89)
    def xy(a,b,c,d,rounding,v):
        for y in range(b,d):
            for x in range(a,c):
                xx=max(a+rounding-x,0,x-(c-rounding-1))
                yy=max(b+rounding-y,0,y-(d-rounding-1))
                if xx*xx+yy*yy<=rounding*rounding:pixels[y][x]=v
    def point(a,b,r,v):
        for y in range(b-r,b+r+1):
            for x in range(a-r,a+r+1):
                if (x-a)**2+(y-b)**2<=r*r:pixels[y][x]=v
    def line(a,b,c,d,r,v):
        n=max(abs(c-a),abs(d-b),1)
        for i in range(n+1):
            t=i/n
            point(round(a+(c-a)*t),round(b+(d-b)*t),r,v)
    def check(cx,cy):
        point(cx,cy,49,pale)
        line(cx-21,cy+1,cx-5,cy+16,7,ink);line(cx-5,cy+16,cx+24,cy-18,7,ink)
    for a,b,r in ((102,124,6),(400,104,8),(408,414,6)):
        point(a,b,r,spark)
    if mode=="pen":
        xy(117,105,368,410,32,ink)
        xy(105,93,356,398,32,paper)
        for y,w in ((150,157),(196,116),(242,78)):
            xy(150,y,150+w,y+15,7,mid)
        line(146,340,169,318,7,mid)
        line(169,318,176,339,7,mid)
        line(176,339,207,322,7,mid)
        line(264,313,394,151,36,bg)
        line(264,313,394,151,27,spark)
        line(244,341,261,320,11,ink)
        line(340,171,394,215,6,bg)
        line(295,274,345,211,4,paper)
    elif mode=="quote":
        xy(136,124,370,380,26,ink);xy(126,112,360,369,24,paper)
        for y,w in ((164,125),(208,95),(251,105)):
            xy(155,y,155+w,y+12,6,mid)
        for y,w in ((176,29),(220,41),(265,52)):
            xy(304-w,y,328,y+11,5,spark)
        line(160,296,327,296,4,mid);check(345,348)
    elif mode=="rename":
        xy(102,144,374,243,26,pale);xy(136,266,407,365,25,paper)
        for a,b,c in ((132,175,325),(166,299,362)):
            xy(a,b,c,b+13,6,mid)
        line(310,207,342,207,5,ink);line(334,199,342,207,5,ink);line(342,207,334,215,5,ink);check(370,355)
    elif mode=="slides":
        xy(117,139,401,349,23,ink);xy(105,125,387,328,20,paper)
        line(128,299,359,299,3,mid)
        xy(140,171,249,185,6,mid)
        for a,b,c in ((156,245,184),(192,225,220),(228,207,256)):
            xy(a,b,c,293,5,mid)
        line(207,350,244,319,7,ink);line(280,350,244,319,7,ink);check(351,323)
    elif mode=="meeting":
        xy(127,145,376,365,32,ink);xy(112,128,365,350,32,paper)
        for a in (147,189,231):
            point(a,235,9,mid)
        line(149,346,134,377,11,paper);line(134,377,178,348,11,paper)
        check(345,319)
    elif mode=="word":
        xy(146,110,371,393,27,ink);xy(135,99,360,380,24,paper)
        for y,w in ((154,136),(189,110),(224,141),(259,102)):
            xy(164,y,164+w,y+12,6,mid)
        xy(169,298,292,329,8,pale)
        line(175,313,285,313,2,mid);check(345,351)
    elif mode=="zip":
        xy(115,156,392,373,25,paper);xy(114,142,206,192,14,paper)
        xy(246,156,271,301,5,spark)
        for y in (170,189,208,227):
            xy(247,y,267,y+10,3,mid)
        xy(247,267,269,302,5,ink);check(352,350)
    elif mode=="evidence":
        xy(148,103,385,373,25,mid)
        xy(112,132,350,400,25,paper)
        for y,w in ((176,126),(215,168),(253,105),(294,156),(333,92)):
            xy(149,y,149+w,y+12,6,mid)
        line(345,328,408,396,17,spark)
        point(310,293,74,bg);point(310,293,61,pale)
        for x in (277,313):
            xy(x,265,x+27,295,5,mid)
            line(x+21,286,x+7,315,6,mid)
    elif mode=="typeset":
        xy(124,102,388,410,26,paper)
        xy(155,141,357,220,12,mid)
        for x in (191,240,289):
            line(x,170,x+31,170,5,paper);line(x+15,170,x+15,196,5,paper)
        for y,w in ((255,167),(285,116),(315,119),(345,91)):
            xy(159,y,159+w,y+10,5,mid)
        xy(302,270,359,399,9,spark)
        for y in range(290,390,18):
            line(303,y,325 if y%36==2 else 315,y,3,ink)
    elif mode=="scan_table":
        # A grid inside a crop frame with a single highlighted cell to review.
        for x,dx in ((90,1),(422,-1)):
            for y,dy in ((110,1),(402,-1)):
                line(x,y,x+dx*52,y,9,spark)
                line(x,y,x,y+dy*52,9,spark)
        xy(121,144,391,368,16,paper)
        xy(121,144,391,198,14,mid)
        xy(121,181,391,198,0,mid)
        xy(278,257,385,305,3,spark)
        for y in (253,309):
            line(127,y,384,y,3,mid)
        for x in (188,273):
            line(x,199,x,362,3,mid)
        for x in (142,210,297):
            xy(x,166,x+31,176,5,paper)
        for y in (222,278,334):
            xy(141,y,166,y+7,3,ink)
            xy(206,y,254,y+7,3,ink)
            xy(297,y,366,y+7,3,ink)
    elif mode=="csv":
        xy(113,134,385,374,23,ink);xy(102,123,376,360,21,paper)
        xy(102,123,376,181,19,pale)
        for y in (180,235,293):
            line(122,y,356,y,3,mid)
        for x in (195,281):
            line(x,146,x,334,3,mid)
        xy(127,254,170,271,7,spark);check(341,328)
    def chunk(t,d):return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    data=b"".join(b"\0"+bytes(v for triple in r for v in triple) for r in pixels)
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",N,N,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(data,9))+chunk(b"IEND",b"")
    target=BASE/"assets"/(key+".png")
    with target.open("wb") as f:f.write(png)

if __name__=="__main__":
    (BASE/"assets").mkdir(exist_ok=True)
    for key, (bg,mid,mode) in COLORS.items():
        write(key,bg,mid,mode)
