import json, math, sys, re
sys.setrecursionlimit(100000)
def sexp(text):
    out=[];stack=[];cur=out;i=0;n=len(text)
    tok=re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')
    for m in tok.finditer(text):
        t=m.group(0)
        if t=='(':
            stack.append(cur);new=[];cur.append(new);cur=new
        elif t==')': cur=stack.pop()
        elif t[0]=='"': cur.append(t[1:-1])
        else: cur.append(t)
    return out[0]
def f(node,key): return [x for x in node if isinstance(x,list) and x and x[0]==key]
t=sexp(open(sys.argv[1]).read())
res={}
for fp in f(t,'footprint'):
    layer=f(fp,'layer')[0][1]
    at=f(fp,'at')[0]; x,y=float(at[1]),float(at[2]); rot=float(at[3]) if len(at)>3 else 0.0
    ref=None
    for p in f(fp,'property'):
        if p[1]=='Reference': ref=p[2]
    cy=[];holes=[];pads=[]
    for g in fp:
        if not isinstance(g,list): continue
        if g[0] in('fp_rect','fp_line','fp_poly','fp_circle','fp_arc'):
            ly=f(g,'layer')[0][1]
            if not ly.endswith('CrtYd'): continue
            if g[0]=='fp_rect':
                s=f(g,'start')[0];e=f(g,'end')[0]
                cy.append(('rect',float(s[1]),float(s[2]),float(e[1]),float(e[2])))
            elif g[0]=='fp_line':
                s=f(g,'start')[0];e=f(g,'end')[0]
                cy.append(('line',float(s[1]),float(s[2]),float(e[1]),float(e[2])))
            elif g[0]=='fp_poly':
                pts=[(float(p[1]),float(p[2])) for p in f(f(g,'pts')[0],'xy')]
                cy.append(('poly',pts))
            elif g[0]=='fp_circle':
                c=f(g,'center')[0];e=f(g,'end')[0]
                cy.append(('circle',float(c[1]),float(c[2]),math.hypot(float(e[1])-float(c[1]),float(e[2])-float(c[2]))))
            elif g[0]=='fp_arc':
                s=f(g,'start')[0];m=f(g,'mid')[0];e=f(g,'end')[0]
                cy.append(('line',float(s[1]),float(s[2]),float(m[1]),float(m[2])));cy.append(('line',float(m[1]),float(m[2]),float(e[1]),float(e[2])))
        if g[0]=='pad':
            ptype=g[2]; pat=f(g,'at')[0]; dr=f(g,'drill')
            if ptype in('thru_hole','np_thru_hole') and dr:
                d=[v for v in dr[0][1:] if not isinstance(v,list)]
                d=[float(v) for v in d if v!='oval']
                sz=f(g,'size')[0]
                holes.append((ptype,float(pat[1]),float(pat[2]),max(d),float(sz[1]),float(sz[2])))
    res[ref]=dict(layer=layer,x=x-100,y=y-100,rot=rot,cy=cy,holes=holes)
json.dump(res,open(sys.argv[2],'w'))
print(len(res))
