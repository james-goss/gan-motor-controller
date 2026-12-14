import re, sys, json
def tok(s):
    for m in re.finditer(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s):
        t=m.group(0)
        yield t
def parse(s):
    st=[[]]
    for t in tok(s):
        if t=='(':
            st.append([])
        elif t==')':
            x=st.pop(); st[-1].append(x)
        else:
            if t.startswith('"'): t=t[1:-1].replace('\\"','"').replace('\\\\','\\')
            st[-1].append(t)
    return st[0][0]
def find(n,key):
    return [c for c in n[1:] if isinstance(c,list) and c and c[0]==key]
def one(n,key):
    r=find(n,key); return r[0] if r else None
def load(path):
    t=parse(open(path).read())
    comps={}
    for c in find(one(t,'components'),'comp'):
        ref=one(c,'ref')[1]
        d={'value':one(c,'value')[1],'footprint':(one(c,'footprint') or [0,''])[1]}
        ls=one(c,'libsource'); d['lib']=ls and (one(ls,'lib')[1]+':'+one(ls,'part')[1])
        f=one(c,'fields')
        if f:
            for fl in find(f,'field'):
                nm=one(fl,'name')[1]; d['f:'+nm]=fl[2] if len(fl)>2 else ''
        sp=one(c,'sheetpath'); d['sheet']=one(sp,'names')[1]
        for p in find(c,'property'):
            d['p:'+one(p,'name')[1]]=(one(p,'value') or [0,''])[1]
        comps[ref]=d
    nets={}
    for n in find(one(t,'nets'),'net'):
        name=one(n,'name')[1]
        nets[name]=sorted((one(x,'ref')[1],one(x,'pin')[1]) for x in find(n,'node'))
    return comps,nets
if __name__=='__main__':
    c,n=load(sys.argv[1])
    print(len(c),'comps',len(n),'nets')
