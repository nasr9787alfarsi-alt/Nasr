"""Frame-by-frame measurements on the raw rendered frames (no text). usage: qc.py FRAMES_ROOT OUT.json"""
import sys,json,numpy as np,cv2
T,O=sys.argv[1:3]
SH=dict(chase=[f"{T}/f3/h{i:04d}.png" for i in range(248)],arc=[f"{T}/p/p{i:04d}.png" for i in range(41)],coil=[f"{T}/n/c{i:04d}.png" for i in range(168)],s7a=[f"{T}/r2/s7a_{i:04d}.png" for i in range(36)],s7b=[f"{T}/r2/s7b_{i:04d}.png" for i in range(22)],s8=[f"{T}/r2/s8_{i:04d}.png" for i in range(82)],s9=[f"{T}/r2/s9_{i:04d}.png" for i in range(43)])
SH["arc"]+=SH.pop("coil"); R={}
def an(k):
    out=[]; pr=None; ims=[]
    for p in SH[k]:
        a=cv2.resize(cv2.imread(p),(432,768),interpolation=cv2.INTER_AREA); G=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); lab=cv2.cvtColor(a.astype("f4")/255,cv2.COLOR_BGR2LAB); hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); cu=(hsv[...,0]<16)&(hsv[...,1]>110)&(hsv[...,2]>60); gr=(hsv[...,0]>38)&(hsv[...,0]<85)&(hsv[...,1]>90)&(hsv[...,2]>50)
        d=dict(L=float(lab[...,0].mean()),a=float(lab[...,1].mean()),b=float(lab[...,2].mean()),clip=float((G>=252).mean()*100),black=float((G<=3).mean()*100),cu=float(cu.mean()*100),cuL=float(lab[...,0][cu].mean()) if cu.mean()>.004 else None,cua=float(lab[...,1][cu].mean()) if cu.mean()>.004 else None,cub=float(lab[...,2][cu].mean()) if cu.mean()>.004 else None,green=float(gr.mean()*100)); d["noise"]=float(np.median(np.abs(G.astype(float)-cv2.medianBlur(G,3)))+np.abs(G.astype(float)-cv2.medianBlur(G,3)).mean())
        if pr is not None: # motion-compensated difference: what motion cannot explain = pops, flicker, noise
            fl=cv2.calcOpticalFlowFarneback(G,pr,None,.5,5,31,3,7,1.5,0); yy,xx=np.mgrid[0:768,0:432].astype("f4"); w=cv2.remap(pr,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r=cv2.absdiff(G,w)[30:-30,30:-30]; d["res"]=float(r.mean()); d["res99"]=float(np.percentile(r,99.5)); m=np.hypot(fl[...,0],fl[...,1]); d["flow"]=float(m.mean()); d["flow95"]=float(np.percentile(m,95)); d["raw"]=float(cv2.absdiff(G,pr).mean())
        out.append(d); pr=G
    return k,out
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: R=dict(ex.map(an,SH))
    json.dump(R,open(O,"w"))
    for k,o in R.items():
        L=np.array([d["L"] for d in o]); res=np.array([d.get("res",0) for d in o]); med=np.array([np.median(res[max(0,i-6):i+7]) for i in range(len(res))]); sp=np.where((res>2.2*med)&(res>1.2))[0]; dl=np.diff(L); j=np.where(np.abs(dl-np.array([np.median(dl[max(0,i-4):i+5]) for i in range(len(dl))]))>.8)[0]+1
        cl=[d["cuL"] for d in o if d["cuL"]]; print(k,"frames",len(o),"| L*",L.min().round(1),"-",L.max().round(1),"| max step",np.abs(dl).max().round(2),"at",int(np.abs(dl).argmax())+1,"| brightness jumps",j.tolist(),"| unexplained-change spikes",[(int(i),round(float(res[i]/med[i]),1)) for i in sp],"| clip% max",round(max(d["clip"] for d in o),2),"| black% max",round(max(d["black"] for d in o),1),"| copper L",(round(min(cl),1),round(max(cl),1)) if cl else None,"| green% max",round(max(d["green"] for d in o),2),"| noise",round(float(np.mean([d["noise"] for d in o])),2))
