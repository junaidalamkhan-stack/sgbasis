import json
G={2:["x2z","y2","xy+y","2xy2+y3"],3:["x2","y2","xy+y","2xy2+y9"],4:["x2","x4+x5+x6","x7","y2","y3+x8"],
 5:["x2z2","y2z2","xyz2+yz","2xy2z3+y7z7"],6:["x2y4","y4z2","xy4z+y2z","2xy6z2+y10z5"]}
Th={9:("x,y,z","dp",("x2+y+1","xy+z","z3+x")),10:("x,y,z","dp",("(x+z3)^3","(x2+y)^2","y2+z")),
    11:("x,y,z,w","dp",("xw+y+1","y2z+w","x2z2+w"))}
out=[]
for t,(tv,to,th) in Th.items():
    for g,GG in G.items():
        a=GG; F=[f"({a[0]})*({a[2]})+({a[1]})",f"({a[2]})^2+({a[3]})"]
        out.append(dict(name=f"K{t}G{g}",tvars=tv,tord=to,theta=dict(zip("xyz",th)),svars=["x","y","z"],sord=None,G=GG,F=F))
json.dump(out,open("examples_w.json","w"),indent=1)
