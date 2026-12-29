"""Download free CC0 assets from Poly Haven into ./as. usage: get_assets.py jacaranda_tree:1km tree_small_02:1km kloofendal_48d_partly_cloudy_puresky:2k"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor as TP
U="film-lookdev/1.0"
def curl(u,o=None):
    if o and os.path.exists(o): return
    if o: os.makedirs(os.path.dirname(o),exist_ok=True)
    return subprocess.run(["curl","-sf","-m","100","-A",U,u]+(["-o",o] if o else []),capture_output=True).stdout
def job(a):
    a,res=a.split(":"); f=json.loads(curl("https://api.polyhaven.com/files/"+a)); L=[]
    if "gltf" in f and res[-1]=="m": e=f["gltf"][res[:-1]]["gltf"]; L=[(e["url"],f"as/{a}/{a}.gltf")]+[(v["url"],f"as/{a}/{k}") for k,v in e["include"].items()]
    elif "hdri" in f: L=[(f["hdri"][res]["exr"]["url"],f"as/{a}.exr")]
    else:
        for k in("Diffuse","diff","nor_gl","Rough","AO","Displacement"):
            if k in f: x=f[k][res]; x=x.get("jpg") or x.get("png"); L.append((x["url"],f"as/{a}/{k}.{x['url'].split('.')[-1]}"))
    with TP(6) as t: list(t.map(lambda x:curl(*x),L))
    return a,round(sum(os.path.getsize(x[1]) for x in L if os.path.exists(x[1]))/1e6,1),len(L)
with TP(6) as t:
    for r in t.map(job,sys.argv[1:]): print(*r,flush=True)
