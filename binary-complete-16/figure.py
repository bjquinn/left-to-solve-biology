"""Render the analytic switch curves to SVG. No plotting dependencies."""
from math import log2, sqrt

Z1, Z2, Z3 = 1.28452553539232, 1.34211659542208, 6.75007943798447
alpha = 5.09655183636025
palette = dict(A="#d5e3ef", P="#8bc3dd", Q="#f6d585", N="#ed8f70",
               V="#76c8b4", G="#264e70")
ink = "#132f42"
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1230 655" width="1230" height="655">',
       '<title>Optimal forward rules for circular binary inputs at width 16</title>',
       '<desc>Full diagram at left and enlarged view of two triple ties at right. '
       'N enters between Q and V at z near 6.75.</desc>',
       '<rect width="1230" height="655" fill="#fff"/>']


def boundaries(z):
    s = z*z+z
    m = z**4+z**3
    b = s*z**3+4
    if z<Z1:
        lo,hi = 1,6
        for _ in range(54):
            x = (lo+hi)/2
            if x*x>2*x+6+s+m+b/x:
                hi=x
            else:
                lo=x
        return [1,lo,lo,lo,lo]
    if z<Z2:
        h=1+s+m
        eta=(h+sqrt(h*h+8*(b-3)))/4
        return [1,alpha,eta,eta,eta]
    if z<Z3:
        rho=(s+1+sqrt((s+1)**2+4*(b-3)))/2
        return [1,alpha,rho,rho,m]
    beta=(3*s-1+sqrt((3*s-1)**2+4*s))/2
    gamma=(s*(z**3-1)+1)/(2*(s-1))
    return [1,alpha,beta,gamma,m]


def label(x,y,s,size=18,weight=400,anchor="middle",color=ink):
    out.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
               f'font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}" '
               f'fill="{color}">{s}</text>')


def line(x,y,x2,y2,color=ink,opacity=1):
    out.append(f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" stroke="{color}" '
               f'stroke-opacity="{opacity}" fill="none"/>')


def panel(left,width,zlo,zhi,xlo,xhi,xticks,zticks,labels,ties,zoom=False):
    top,bot = 109,560
    coord = (lambda t:t) if zoom else log2
    def X(z):
        return left+width*(coord(z)-coord(zlo))/(coord(zhi)-coord(zlo))
    def Y(x):
        return bot-(bot-top)*(coord(x)-coord(xlo))/(coord(xhi)-coord(xlo))
    ticks=[zlo,zhi]+[z for z in (Z1,Z2,Z3) if zlo<z<zhi]
    ticks.extend(zlo+(zhi-zlo)*i/140 if zoom else 2**(4*i/180)
                 for i in range(1,140 if zoom else 180))
    zs=sorted(set(ticks))
    curves=[[(X(z),Y(min(xhi,max(xlo,x)))) for x in [xlo]+boundaries(z)+[xhi]]
            for z in zs]
    def coords(points):
        return " ".join(f"{x:.2f},{y:.2f}" for x,y in points)
    for k,r in enumerate("APQNVG"):
        polygon=[c[k] for c in curves]+[c[k+1] for c in reversed(curves)]
        out.append(f'<polygon fill="{palette[r]}" points="{coords(polygon)}"/>')
    for z in zticks:
        line(X(z),top,X(z),bot,"#fff",0.30)
        label(X(z),bot+28,str(z),17)
    for x in xticks:
        line(left,Y(x),left+width,Y(x),"#fff",0.30)
        label(left-12,Y(x)+6,f"{x:,}",17,anchor="end")
    for k in range(1,6):
        xy=coords([c[k] for c in curves])
        out.append(f'<polyline fill="none" stroke="{ink}" stroke-width="1.4" points="{xy}"/>')
    out.append(f'<rect x="{left}" y="{top}" width="{width}" height="{bot-top}" '
               f'fill="none" stroke="{ink}" stroke-width="1.5"/>')
    for r,z,x in labels:
        label(X(z),Y(x)+7,r,22,700,color="#fff" if r=="G" else ink)
    for z,x,dx,dy in ties:
        u,v=X(z),Y(x)
        line(u,v,u+dx,v+dy,"#fff" if zoom else ink)
        out.append(f'<circle cx="{u:.2f}" cy="{v:.2f}" r="5" fill="#fff" stroke="{ink}" stroke-width="2"/>')
        label(u+dx-5 if dx<0 else u+dx+5,v+dy+6,f"{z:.5f}",16,700,
              "end" if dx<0 else "start","#fff" if zoom and dy<0 else ink)
    label(left+width/2,625,"Repeat weight ratio  z",19,600)


label(91,44,"Which rule moves least often?",29,700,"start")
label(91,83,"A.  Overview on logarithmic axes",18,600,"start")
label(797,83,"B.  Two triple ties in detail",18,600,"start")
out.append('<text transform="translate(24 333) rotate(-90)" fill="#132f42" font-family="Arial, sans-serif" '
           'font-size="19" text-anchor="middle" font-weight="600">Change weight  x</text>')
panel(91,600,1,16,0.25,131072,[0.25,1,4,16,64,256,1024,4096,16384,65536],
      [1,2,4,8,16],[("A",3,0.5),("P",5,2.25),("Q",6,17),("N",14.25,925),
      ("V",8,950),("G",2.5,1600)],[(Z3,156.275708,-57,9)])
panel(797,395,1.2,1.44,4.5,7,[4.5,5,5.5,6,6.5,7],
      [1.2,1.26,1.32,1.38,1.44],[("G",1.27,6.5),("V",1.413,6.46),
      ("P",1.33,4.78),("Q",1.39,5.47)],[(Z1,alpha,-36,-42),(Z2,Z2**4+Z2**3,-31,-39)],True)
out.append("</svg>")
if __name__=="__main__":
    print("\n".join(out))
