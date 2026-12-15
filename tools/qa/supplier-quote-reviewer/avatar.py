"""Draw an original procedural illustration for the expert card, without external assets."""
import math, struct, zlib,sys
from pathlib import Path
N=512
P=[[(42+int(22*x/N),50+int(26*y/N),46+int(24*x/N)) for x in range(N)] for y in range(N)]
def ell(cx,cy,r,h,color):
    for y in range(max(0,cy-h),min(N,cy+h+1)):
        for x in range(max(0,cx-r),min(N,cx+r+1)):
            if ((x-cx)/r)**2+((y-cy)/h)**2<=1:P[y][x]=color
def rr(x0,y0,x1,y1,r,c):
    for y in range(y0,y1):
        for x in range(x0,x1):
            qx=max(x0+r-x,0,x-(x1-r-1));qy=max(y0+r-y,0,y-(y1-r-1))
            if qx*qx+qy*qy <= r*r:P[y][x]=c
def line(x0,y0,x1,y1,r,c):
    for i in range(max(abs(x1-x0),abs(y1-y0))+1):
        t=i/max(abs(x1-x0),abs(y1-y0),1);ell(int(x0+(x1-x0)*t),int(y0+(y1-y0)*t),r,r,c)
ell(257,250,188,188,(74,121,94))
ell(220,366,122,95,(14,43,57))
ell(218,352,112,80,(103,161,111))
rr(180,312,259,406,25,(235,239,217))
rr(201,257,239,321,14,(205,134,102))
ell(213,202,73,83,(34,44,49))
ell(216,226,59,73,(239,166,124))
ell(166,225,11,13,(232,150,112))
ell(268,225,11,13,(232,150,112))
ell(195,181,53,36,(34,44,49))
ell(230,178,44,25,(34,44,49))
rr(173,211,208,231,8,(49,68,66))
rr(223,211,257,231,8,(49,68,66))
line(208,219,225,219,2,(49,68,66))
ell(190,220,4,4,(190,221,201));ell(240,220,4,4,(190,221,201))
ell(219,258,13,5,(163,80,63))
rr(281,174,411,393,18,(17,53,64))
rr(272,164,401,383,18,(241,234,209))
rr(299,154,374,180,13,(244,194,113))
for y in (218,263,308):
    rr(289,y-11,312,y+12,4,(189,220,192))
    line(294,y,300,y+5,2,(51,134,111));line(300,y+5,308,y-6,2,(51,134,111))
    rr(322,y-5,380,y+5,4,(88,119,98))
    rr(324,y+9,365,y+15,3,(210,148,74))
for cx,cy,r in [(111,132,8),(385,119,6),(118,374,5)]:
    ell(cx,cy,r,r,(215,190,111))
def chunk(k,b):return struct.pack(">I",len(b))+k+b+struct.pack(">I",zlib.crc32(k+b)&0xffffffff)
raw=b"".join(b"\0"+bytes(v for t in row for v in t) for row in P)
data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",N,N,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
Path(sys.argv[1]).write_bytes(data)
