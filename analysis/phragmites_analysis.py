#!/usr/bin/env python3
# Claude Science — the python cells of one conversation, exported 2026-12-19 21:09 UTC
# assembled by Claude Science from its record of each cell (the cell's code as read back after it ran) — the code that RAN, nothing re-derived but for ACCOUNT-ID-REMOVED, which stands for an account's folder in a path, and for a cell marked kept, which stands indented inside try/except and ends with the statement that failed; run it top to bottom in one interpreter

# ── cell 1 · run_8vpecbzhd1dfdh5gre58q0tspe · succeeded ─────────────────────────────────────────────
import urllib.request, json
tests = {
 "s2cogs": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/?list-type=2&prefix=sentinel-s2-l2a-cogs/17/T/MH/2024/7/&delimiter=/",
 "aef": "https://us-west-2.opendata.source.coop.s3.amazonaws.com/?list-type=2&prefix=tge-labs/aef/&delimiter=/",
 "inat": "https://api.inaturalist.org/v1/taxa?q=Phragmites%20australis",
 "gbif": "https://api.gbif.org/v1/species/match?name=Phragmites%20australis",
 "ghcn": "https://noaa-ghcn-pds.s3.amazonaws.com/?list-type=2&max-keys=2",
 "lio": "https://ws.lioservices.lrc.gov.on.ca/arcgis2/rest/services/LIO_OPEN_DATA?f=json",
}
for k,u in tests.items():
    try:
        r = urllib.request.urlopen(u, timeout=30).read()
        print(k, "OK", r[:400])
    except Exception as e:
        print(k, "ERR", e)

# ── cell 2 · run_ky77b54z3n464a8rr5qcnswksh · succeeded ─────────────────────────────────────────────
import urllib.request
for u in ["https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/?list-type=2&prefix=tge-labs/aef/&delimiter=/",
          "https://data.source.coop/tge-labs/aef/"]:
    try:
        r=urllib.request.urlopen(u,timeout=30).read(); print("OK",u[:60], r[:1500])
    except Exception as e: print("ERR",u[:60],e)

# ── cell 3 · run_a544ekbye0vhcq2axbndrfg653 · succeeded ─────────────────────────────────────────────
import urllib.request, json, time
def get(u): return json.load(urllib.request.urlopen(u,timeout=60))
r=get("https://api.inaturalist.org/v1/taxa?q=Phragmites%20australis&rank=species,subspecies")
for t in r['results']: print(t['id'],t['name'],t['rank'],t['observations_count'])
for tid in [64237]:
    for y in range(2016,2027):
        n=get(f"https://api.inaturalist.org/v1/observations?taxon_id={tid}&place_id=6883&year={y}&per_page=0&quality_grade=research")['total_results']
        print(y,n,end='; ')
        time.sleep(0.5)
print()
# GBIF datasets for Phragmites in Ontario (non-iNat)
g=get("https://api.gbif.org/v1/occurrence/search?taxonKey=5290149&country=CA&stateProvince=Ontario&limit=0&facet=datasetKey&facetLimit=15")
for f in g['facets'][0]['counts']:
    d=get("https://api.gbif.org/v1/dataset/"+f['name']); print(f['count'], d['title'][:90])

# ── cell 4 · run_034fs59ksb1my8gvrmqbb6pa65 · succeeded ─────────────────────────────────────────────
import urllib.request, re
B="https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/"
def ls(prefix, delim=True, token=None):
    u=B+"?list-type=2&prefix="+prefix+("&delimiter=/" if delim else "")+("&continuation-token="+urllib.parse.quote(token) if token else "")
    return urllib.request.urlopen(u,timeout=60).read().decode()
import urllib.parse
print(urllib.request.urlopen(B+"tge-labs/aef/README.md").read().decode()[:7000])
x=ls("tge-labs/aef/v1/"); print(re.findall(r"<Prefix>(.*?)</Prefix>",x)[:20])

# ── cell 5 · run_99an05bby4r9mas0p5b29smzt7 · succeeded ─────────────────────────────────────────────
import importlib
for m in ["rasterio","geopandas","shapely","pyproj","sklearn","lightgbm","xarray","matplotlib","pandas","pyarrow","contextily","rioxarray"]:
    try: importlib.import_module(m); print(m,"ok")
    except Exception as e: print(m,"MISSING")

# ── cell 6 · run_f15kzxcrv71v5p8c7h1wnj3y0y · succeeded ─────────────────────────────────────────────
import os, json, time, requests, pandas as pd
W=os.environ.get("CS_WORKDIR","/root/claude-science-work"); C=os.path.join(W,".cache"); os.makedirs(C,exist_ok=True)
def inat_all(params, fn):
    path=os.path.join(C,fn)
    if os.path.exists(path): return pd.read_parquet(path)
    rows=[]; idab=0
    while True:
        p=dict(params, per_page=200, order_by="id", order="asc", id_above=idab)
        for k in range(5):
            try:
                r=requests.get("https://api.inaturalist.org/v1/observations",params=p,timeout=60).json(); break
            except Exception as e: time.sleep(5)
        res=r["results"]
        if not res: break
        for o in res:
            if not o.get("geojson"): continue
            rows.append(dict(id=o["id"],taxon=o["taxon"]["name"] if o.get("taxon") else None,
              taxon_id=o["taxon"]["id"] if o.get("taxon") else None,
              lon=o["geojson"]["coordinates"][0],lat=o["geojson"]["coordinates"][1],
              acc=o.get("positional_accuracy"),date=o.get("observed_on"),
              obscured=o.get("obscured"),user=o["user"]["id"],quality=o.get("quality_grade")))
        idab=res[-1]["id"]; time.sleep(1.0)
    df=pd.DataFrame(rows); df.to_parquet(path); return df
phr=inat_all(dict(taxon_id=64237,place_id=6883,quality_grade="research",geo="true"),"inat_phrag_on.parquet")
print(len(phr)); print(phr.taxon.value_counts().head()); print(phr.acc.describe())
print((phr.acc<=30).sum(), phr.obscured.sum())

# ── cell 7 · run_9j6pdb6v86x1s2k6a9aqvb4qvx · failed — left out: it did not succeed, so a re-run skips it ──

# ── cell 8 · run_wpzex45p0ds4m408frgm632ses · succeeded ─────────────────────────────────────────────
import pandas as pd, os
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
df=pd.read_csv(os.path.join(C,"lake_levels_monthly.csv"))
print(df.level.isna().sum(), df.tail(3))
ann=df[df.year>=2015].groupby(["lake","year"])["level"].mean().unstack(0).round(3); print(ann)
print(df[df.year==2026].groupby("lake").month.max())

# ── cell 9 · run_9jk1y6npzsjzw5ke3487s9afy1 · succeeded ─────────────────────────────────────────────
import requests, os, pandas as pd
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
u="https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/tge-labs/aef/v1/annual/aef_index.csv"
p=os.path.join(C,"aef_index.csv")
if not os.path.exists(p):
    open(p,"wb").write(requests.get(u,timeout=300).content)
ix=pd.read_csv(p); print(ix.shape, ix.columns.tolist())
sub=ix[(ix.wgs84_east>-84)&(ix.wgs84_west<-76)&(ix.wgs84_north>41.5)&(ix.wgs84_south<45.5)]
print(len(sub), sub.year.value_counts().sort_index().to_dict()); print(sub.head(3).T)

# ── cell 10 · run_gwts5c0khkdzn1sehzr44w5jn2 · succeeded ────────────────────────────────────────────
import pandas as pd, numpy as np, os
from pyproj import Transformer
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
phr=pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet"))
phr=phr[(phr.taxon!="Phragmites australis americanus")&(phr.acc<=30)&(~phr.obscured.astype(bool))].copy()
t=Transformer.from_crs(4326,32617,always_xy=True)
phr["x"],phr["y"]=t.transform(phr.lon.values,phr.lat.values)
phr["cx"]=(phr.x//10240).astype(int); phr["cy"]=(phr.y//10240).astype(int)
g=phr.groupby(["cx","cy"]).agg(n=("id","size"),lon=("lon","median"),lat=("lat","median"),yrs=("date",lambda s: pd.to_datetime(s).dt.year.nunique())).reset_index().sort_values("n",ascending=False)
print(len(phr)); print(g.head(45).to_string())

# ── cell 11 · run_7bpyr7d4gkbj5vx2rcmhh5147j · succeeded ────────────────────────────────────────────
import pandas as pd, os, requests
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
ix=pd.read_csv(os.path.join(C,"aef_index.csv"))
sub=ix[(ix.wgs84_east>-84)&(ix.wgs84_west<-76)&(ix.wgs84_north>41.5)&(ix.wgs84_south<45.5)].copy()
sub.drop(columns=["WKT"]).to_csv(os.path.join(C,"aef_index_son.csv"),index=False)
p=sub.iloc[0].path; print(p, sub.utm_zone.value_counts().to_dict())
https="https://s3.us-west-2.amazonaws.com/"+p.replace("s3://","")
vrt=https.replace(".tiff",".vrt")
print(requests.get(vrt,timeout=30).text[:1500])

# ── cell 12 · run_a20ygf58fysqbf6c3p13k7b450 · succeeded ────────────────────────────────────────────
import os, time, numpy as np, pandas as pd, rasterio
from rasterio.windows import Window
from pyproj import Transformer
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tiff", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", VSI_CACHE="TRUE")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca; os.environ["GDAL_CURL_CA_BUNDLE"]=ca
print({k:v for k,v in os.environ.items() if 'PROXY' in k.upper()}.keys())
ix=pd.read_csv(os.path.join(C,"aef_index_son.csv"))
def files_for(zone, x0,y0,x1,y1, year):
    s=ix[(ix.utm_zone==zone)&(ix.year==year)&(ix.utm_west<x1)&(ix.utm_east>x0)&(ix.utm_south<y1)&(ix.utm_north>y0)]
    return s
def read_win(zone, cx, cy, half, year):
    x0,y0,x1,y1=cx-half,cy-half,cx+half,cy+half
    n=int(2*half/10); out=np.full((64,n,n),-128,np.int8)
    for _,f in files_for(zone,x0,y0,x1,y1,year).iterrows():
        url="/vsicurl/https://s3.us-west-2.amazonaws.com/"+f.path.replace("s3://","")
        with rasterio.open(url) as ds:
            # bottom-up: row index counted from south edge
            ox0=max(x0,f.utm_west); ox1=min(x1,f.utm_east); oy0=max(y0,f.utm_south); oy1=min(y1,f.utm_north)
            c0=int((ox0-f.utm_west)/10); r0=int((oy0-f.utm_south)/10)
            w=int((ox1-ox0)/10); h=int((oy1-oy0)/10)
            a=ds.read(window=Window(c0,r0,w,h))  # rows south->north
            a=a[:,::-1,:]
            # place into out (north-up): out row 0 = y1
            orow0=int((y1-oy1)/10); ocol0=int((ox0-x0)/10)
            out[:,orow0:orow0+h,ocol0:ocol0+w]=a
    return out
t=Transformer.from_crs(4326,32617,always_xy=True)
cx,cy=t.transform(-80.36,42.62)
t0=time.time(); a=read_win("17N",cx,cy,5120,2020); print(time.time()-t0, a.shape, (a[0]==-128).mean())
with rasterio.open("/vsicurl/https://s3.us-west-2.amazonaws.com/"+files_for("17N",cx-1,cy-1,cx+1,cy+1,2020).iloc[0].path.replace("s3://","")) as ds:
    print(ds.transform, ds.block_shapes[0], ds.profile.get('compress'))

# ── cell 13 · run_yfcmj3bgwyc9wnpzt68kem27r0 · succeeded ────────────────────────────────────────────
from pyproj import Transformer
phr=pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet"))
phr=phr[(phr.taxon!="Phragmites australis americanus")&(phr.acc<=30)&(~phr.obscured.astype(bool))].copy()
cand={"LPB":(-80.36,42.62,"Erie"),"RON":(-81.88,42.30,"Erie"),"PEL":(-82.51,41.99,"Erie"),"HOL":(-82.95,42.04,"Erie"),
"STC":(-82.42,42.42,"St. Clair"),"MAT":(-79.65,44.75,"Huron"),"PEN":(-79.90,44.76,"Huron"),"WAS":(-80.02,44.52,"Huron"),
"PIN":(-81.86,43.24,"Huron"),"SAU":(-81.37,44.50,"Huron"),"HAM":(-79.89,43.29,"Ontario"),"TOR":(-79.35,43.63,"Ontario"),
"OSH":(-78.88,43.87,"Ontario"),"PRE":(-77.73,44.00,"Ontario"),"KIN":(-76.48,44.25,"Ontario"),"BUR":(-79.75,43.33,"Ontario")}
rows=[]
for k,(lo,la,lake) in cand.items():
    zone="17N" if lo<-78 else "18N"; epsg=32617 if zone=="17N" else 32618
    t=Transformer.from_crs(4326,epsg,always_xy=True); cx,cy=t.transform(lo,la)
    x,y=t.transform(phr.lon.values,phr.lat.values)
    m=(abs(x-cx)<5120)&(abs(y-cy)<5120)
    yrs=pd.to_datetime(phr.date[m]).dt.year
    rows.append(dict(win=k,lake=lake,zone=zone,cx=round(cx),cy=round(cy),n=int(m.sum()),n17_20=int(((yrs>=2017)&(yrs<=2020)).sum()),n21_25=int(((yrs>=2021)&(yrs<=2025)).sum())))
print(pd.DataFrame(rows).to_string())

# ── cell 14 · run_0c4tm10efabvf3z54cfanxsavb · succeeded ────────────────────────────────────────────
import os, time, numpy as np, pandas as pd, rasterio, json
from rasterio.windows import Window
from pyproj import Transformer
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); E=os.path.join(C,"emb"); os.makedirs(E,exist_ok=True)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tiff", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
ix=pd.read_csv(os.path.join(C,"aef_index_son.csv"))
W={"LPB":(-80.36,42.62,"Erie","Long Point Bay"),"RON":(-81.88,42.30,"Erie","Rondeau Bay"),"PEL":(-82.51,41.99,"Erie","Point Pelee-Hillman"),
"STC":(-82.42,42.42,"St. Clair","St. Clair marshes"),"PIN":(-81.86,43.24,"Huron","Pinery-Grand Bend"),"PEN":(-79.90,44.76,"Huron","Penetanguishene-Midland"),
"WAS":(-80.02,44.52,"Huron","Wasaga-Nottawasaga"),"HAM":(-79.89,43.29,"Ontario","Hamilton Harbour-Cootes"),"TOR":(-79.35,43.63,"Ontario","Toronto waterfront"),
"OSH":(-78.88,43.87,"Ontario","Oshawa-Whitby marshes"),"PRE":(-77.73,44.00,"Ontario","Presqu'ile"),"KIN":(-76.48,44.25,"Ontario","Kingston")}
meta={}
for k,(lo,la,lake,name) in W.items():
    zone="17N" if lo<-78 else "18N"; epsg=32617 if zone=="17N" else 32618
    cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lo,la)
    cx=round(cx/10)*10; cy=round(cy/10)*10
    meta[k]=dict(lon=lo,lat=la,lake=lake,name=name,zone=zone,epsg=epsg,x0=cx-5120,y1=cy+5120,size=1024)
json.dump(meta,open(os.path.join(C,"windows.json"),"w"),indent=1)
def read_win(zone,x0,y1,n,year):
    x1=x0+n*10; y0=y1-n*10; out=np.full((64,n,n),-128,np.int8)
    s=ix[(ix.utm_zone==zone)&(ix.year==year)&(ix.utm_west<x1)&(ix.utm_east>x0)&(ix.utm_south<y1)&(ix.utm_north>y0)]
    for _,f in s.iterrows():
        url="/vsicurl/https://s3.us-west-2.amazonaws.com/"+f.path.replace("s3://","")
        ox0=max(x0,f.utm_west); ox1=min(x1,f.utm_east); oy0=max(y0,f.utm_south); oy1=min(y1,f.utm_north)
        c0=int((ox0-f.utm_west)//10); r0=int((oy0-f.utm_south)//10); w=int((ox1-ox0)//10); h=int((oy1-oy0)//10)
        if w<=0 or h<=0: continue
        with rasterio.open(url) as ds: a=ds.read(window=Window(c0,r0,w,h))[:,::-1,:]
        orow0=int((y1-oy1)//10); ocol0=int((ox0-x0)//10)
        out[:,orow0:orow0+h,ocol0:ocol0+w]=a
    return out
def job(args):
    k,yr=args; p=os.path.join(E,f"{k}_{yr}.npy")
    if os.path.exists(p): return k,yr,"skip"
    m=meta[k]
    for t in range(3):
        try:
            a=read_win(m["zone"],m["x0"],m["y1"],m["size"],yr); np.save(p+".tmp.npy",a); os.replace(p+".tmp.npy",p); return k,yr,float((a[0]==-128).mean())
        except Exception as e: err=str(e); time.sleep(5)
    return k,yr,"ERR "+err
jobs=[(k,y) for k in W for y in range(2017,2026)]
t0=time.time()
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(job,jobs): print(r, round(time.time()-t0), flush=True)

# ── cell 15 · run_2bb387v3v0f5srerfwv80yvvz4 · succeeded ────────────────────────────────────────────
import os, json, time, requests, pandas as pd
from pyproj import Transformer
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
meta=json.load(open(os.path.join(C,"windows.json")))
def fetch(params):
    rows=[]; idab=0
    while True:
        p=dict(params, per_page=200, order_by="id", order="asc", id_above=idab)
        for k in range(6):
            try: r=requests.get("https://api.inaturalist.org/v1/observations",params=p,timeout=60).json(); break
            except Exception: time.sleep(5)
        res=r.get("results",[])
        if not res: break
        for o in res:
            if not o.get("geojson") or not o.get("taxon"): continue
            rows.append(dict(id=o["id"],taxon=o["taxon"]["name"],taxon_id=o["taxon"]["id"],rank=o["taxon"].get("rank"),
              anc=",".join(map(str,o["taxon"].get("ancestor_ids",[])[-4:])),
              lon=o["geojson"]["coordinates"][0],lat=o["geojson"]["coordinates"][1],acc=o.get("positional_accuracy"),
              date=o.get("observed_on"),obscured=o.get("obscured")))
        idab=res[-1]["id"]; time.sleep(1.0)
    return pd.DataFrame(rows)
allr=[]
for k,m in meta.items():
    p=os.path.join(C,f"neg_{k}.parquet")
    if os.path.exists(p): allr.append(pd.read_parquet(p)); continue
    inv=Transformer.from_crs(m["epsg"],4326,always_xy=True)
    xs=[m["x0"],m["x0"]+10240]; ys=[m["y1"]-10240,m["y1"]]
    lons,lats=inv.transform([xs[0],xs[1],xs[0],xs[1]],[ys[0],ys[0],ys[1],ys[1]])
    df=fetch(dict(taxon_id=47126,without_taxon_id=64276,quality_grade="research",swlat=min(lats),swlng=min(lons),nelat=max(lats),nelng=max(lons),d1="2017-01-01",d2="2025-12-31",acc_below=31))
    df["win"]=k; df.to_parquet(p); allr.append(df); print(k,len(df),flush=True)
neg=pd.concat(allr); print(len(neg)); print(neg.groupby("win").size())

# ── cell 16 · run_92tkav7vn5fbm5bm1d5ztwbn69 · succeeded ────────────────────────────────────────────
import os, json, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
meta=json.load(open(os.path.join(C,"windows.json")))
for k,m in meta.items():
    p=os.path.join(C,f"jrc_occ_{k}.npy")
    if os.path.exists(p): continue
    tile="90W_50N" if m["lon"]<-80 else "80W_50N"
    url=f"/vsicurl/https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_{tile}v1_4_2021.tif"
    dst=np.full((1024,1024),255,np.uint8)
    with rasterio.open(url) as ds:
        reproject(rasterio.band(ds,1),dst,dst_transform=from_origin(m["x0"],m["y1"],10,10),dst_crs=f"EPSG:{m['epsg']}",resampling=Resampling.nearest)
    np.save(p,dst); print(k, (dst>=90).mean().round(3), (dst==0).mean().round(3), (dst==255).mean().round(3), flush=True)

# ── cell 17 · run_w7d8zv3fmtd1skne05c7secjpw · succeeded ────────────────────────────────────────────
import requests, pandas as pd, os
C=os.path.join(os.environ["CS_WORKDIR"],".cache")
rows=[]; off=0
while True:
    r=requests.get("https://api.gbif.org/v1/occurrence/search",params=dict(taxonKey=5290149,country="CA",stateProvince="Ontario",hasCoordinate="true",limit=300,offset=off,datasetKey=None),timeout=60).json()
    for o in r["results"]:
        if o.get("datasetName","").startswith("iNaturalist") or o.get("institutionCode")=="iNaturalist": continue
        rows.append(dict(key=o["key"],ds=o.get("datasetName"),dskey=o.get("datasetKey"),sci=o.get("scientificName"),lat=o.get("decimalLatitude"),lon=o.get("decimalLongitude"),unc=o.get("coordinateUncertaintyInMeters"),year=o.get("year"),basis=o.get("basisOfRecord"),infra=o.get("infraspecificEpithet"),remarks=(o.get("occurrenceRemarks") or "")[:80]))
    off+=300
    if r["endOfRecords"] or off>12000: break
g=pd.DataFrame(rows); g.to_parquet(os.path.join(C,"gbif_phrag_nonInat.parquet"))
print(len(g)); print(g.ds.value_counts().head(8)); 
pc=g[g.ds.fillna("").str.contains("Phragmites of Canada")]
print(pc.year.value_counts().sort_index().to_dict()); print(pc.infra.value_counts(dropna=False).to_dict()); print(pc.unc.describe()); print(pc.head(5).to_string())

# ── cell 18 · run_y77wwh7be30mz6trkvnhdzrgdj · succeeded ────────────────────────────────────────────
import os, json, time, numpy as np, pandas as pd, rasterio, requests
from rasterio.windows import Window
from pyproj import Transformer
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); E=os.path.join(C,"emb_train"); os.makedirs(E,exist_ok=True)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tiff", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
ix=pd.read_csv(os.path.join(C,"aef_index_son.csv"))
meta=json.load(open(os.path.join(C,"windows.json")))
phr=pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet"))
phr=phr[(phr.taxon!="Phragmites australis americanus")&(phr.acc<=30)&(~phr.obscured.astype(bool))].copy()
phr["year"]=pd.to_datetime(phr.date).dt.year
phr=phr[(phr.year>=2017)&(phr.year<=2025)&(phr.lon<-78)]   # zone 17N only for simplicity
t=Transformer.from_crs(4326,32617,always_xy=True); phr["x"],phr["y"]=t.transform(phr.lon.values,phr.lat.values)
phr["cx"]=(phr.x//10240).astype(int); phr["cy"]=(phr.y//10240).astype(int)
# exclude cells overlapping study windows (17N ones)
def overlaps(cx,cy):
    x0,y0=cx*10240,cy*10240
    for k,m in meta.items():
        if m["zone"]!="17N": continue
        if x0<m["x0"]+10240 and x0+10240>m["x0"] and y0<m["y1"] and y0+10240>m["y1"]-10240: return True
    return False
cy_=phr.groupby(["cx","cy","year"]).size().reset_index(name="n")
cy_=cy_[[not overlaps(a,b) for a,b in zip(cy_.cx,cy_.cy)]].sort_values("n",ascending=False)
sel=cy_[cy_.n>=12].head(60); print(len(sel), sel.n.sum()); sel.to_csv(os.path.join(C,"train_blocks.csv"),index=False)
def read_win(x0,y1,n,year,zone="17N"):
    x1=x0+n*10; y0=y1-n*10; out=np.full((64,n,n),-128,np.int8)
    s=ix[(ix.utm_zone==zone)&(ix.year==year)&(ix.utm_west<x1)&(ix.utm_east>x0)&(ix.utm_south<y1)&(ix.utm_north>y0)]
    for _,f in s.iterrows():
        url="/vsicurl/https://s3.us-west-2.amazonaws.com/"+f.path.replace("s3://","")
        ox0=max(x0,f.utm_west); ox1=min(x1,f.utm_east); oy0=max(y0,f.utm_south); oy1=min(y1,f.utm_north)
        c0=int((ox0-f.utm_west)//10); r0=int((oy0-f.utm_south)//10); w=int((ox1-ox0)//10); h=int((oy1-oy0)//10)
        if w<=0 or h<=0: continue
        with rasterio.open(url) as ds: a=ds.read(window=Window(c0,r0,w,h))[:,::-1,:]
        out[:,int((y1-oy1)//10):int((y1-oy1)//10)+h,int((ox0-x0)//10):int((ox0-x0)//10)+w]=a
    return out
def job(r):
    p=os.path.join(E,f"b{r.cx}_{r.cy}_{r.year}.npy")
    if os.path.exists(p): return "skip"
    for k in range(3):
        try:
            a=read_win(r.cx*10240,(r.cy+1)*10240,1024,int(r.year)); np.save(p+".tmp.npy",a); os.replace(p+".tmp.npy",p); return p
        except Exception as e: err=e; time.sleep(5)
    return "ERR "+str(err)
t0=time.time()
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(job,[r for r in sel.itertuples()]): pass
print("emb done", round(time.time()-t0), flush=True)
# negatives for these blocks: other plants, same year, cap 10 pages
inv=Transformer.from_crs(32617,4326,always_xy=True); rows=[]
for r in sel.itertuples():
    lo0,la0=inv.transform(r.cx*10240,r.cy*10240); lo1,la1=inv.transform((r.cx+1)*10240,(r.cy+1)*10240)
    idab=0
    for page in range(10):
        q=dict(taxon_id=47126,without_taxon_id=64276,quality_grade="research",swlat=la0,swlng=lo0,nelat=la1,nelng=lo1,year=int(r.year),acc_below=31,per_page=200,order_by="id",order="asc",id_above=idab)
        for k in range(5):
            try: res=requests.get("https://api.inaturalist.org/v1/observations",params=q,timeout=60).json()["results"]; break
            except Exception: time.sleep(5)
        if not res: break
        for o in res:
            if o.get("geojson") and o.get("taxon"):
                rows.append(dict(id=o["id"],taxon=o["taxon"]["name"],lon=o["geojson"]["coordinates"][0],lat=o["geojson"]["coordinates"][1],acc=o.get("positional_accuracy"),date=o.get("observed_on"),obscured=o.get("obscured"),blk=f"b{r.cx}_{r.cy}_{r.year}"))
        idab=res[-1]["id"]; time.sleep(1)
pd.DataFrame(rows).to_parquet(os.path.join(C,"neg_trainblocks.parquet")); print("neg", len(rows), round(time.time()-t0))

# ── cell 19 · run_d3fz399zmdpqw4d7a8aete2634 · succeeded ────────────────────────────────────────────
import os, json, numpy as np, pandas as pd, time
from sklearn.linear_model import LogisticRegression
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); E=os.path.join(C,"emb"); O=os.path.join(C,"maps"); os.makedirs(O,exist_ok=True)
meta=json.load(open(os.path.join(C,"windows.json"))); WINS=list(meta); YEARS=list(range(2017,2026))
def deq(a): a=a.astype(np.float32); return (np.abs(a)/127.5)**2*np.sign(a)
def load(k,y): return np.load(os.path.join(E,f"{k}_{y}.npy"),mmap_mode="r")
rng=np.random.default_rng(2027)
X=[];Y=[]
for k in WINS:
    occ=np.load(os.path.join(C,f"jrc_occ_{k}.npy"))
    wi=np.flatnonzero((occ>=95)&(occ<=100)); li=np.flatnonzero(occ==0)
    for y in YEARS:
        a=load(k,y).reshape(64,-1)
        for idx,lab in [(wi,1),(li,0)]:
            if len(idx)==0: continue
            s=rng.choice(idx,min(800,len(idx)),replace=False); X.append(deq(a[:,s]).T); Y.append(np.full(len(s),lab))
X=np.vstack(X);Y=np.concatenate(Y); print(X.shape, Y.mean())
wm=LogisticRegression(max_iter=2000,C=1.0).fit(X,Y)
# quick check: leave-window-out accuracy on a couple windows
t0=time.time()
for k in WINS:
    occ=np.load(os.path.join(C,f"jrc_occ_{k}.npy"))
    stack=np.zeros((len(YEARS),1024,1024),np.uint8)
    for i,y in enumerate(YEARS):
        a=deq(np.asarray(load(k,y)).reshape(64,-1)).T
        stack[i]=(wm.predict_proba(a)[:,1]>0.5).reshape(1024,1024)
    np.save(os.path.join(O,f"water_{k}.npy"),stack)
    acc=((stack[3]==1)[(occ>=95)&(occ<=100)].mean(), (stack[3]==0)[occ==0].mean())
    print(k, "water frac by year", np.round(stack.reshape(9,-1).mean(1),3), "agree water/land 2020", np.round(acc,3), flush=True)
print(round(time.time()-t0))

# ── cell 20 · run_q17cbesa288j5kycwj0jvfd8mc · succeeded ────────────────────────────────────────────
from pyproj import Transformer
WET=("Typha","Schoenoplectus","Scirpus","Bolboschoenus","Sparganium","Lythrum","Phalaris","Calamagrostis","Carex","Juncus","Sagittaria","Pontederia","Nymphaea","Nuphar","Eleocharis","Zizania","Glyceria","Leersia","Iris","Decodon","Cephalanthus","Butomus","Hydrocharis","Alisma","Peltandra","Spartina","Impatiens","Persicaria","Bidens","Eupatorium","Eutrochium","Asclepias incarnata","Verbena hastata","Lycopus","Equisetum","Acorus","Thelypteris","Onoclea","Cornus sericea","Salix","Myriophyllum","Potamogeton","Ceratophyllum","Vallisneria","Lemna")
phr=pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet"))
phr=phr[(phr.taxon!="Phragmites australis americanus")&(phr.acc<=30)&(~phr.obscured.astype(bool))].copy()
phr["year"]=pd.to_datetime(phr.date).dt.year
nat=pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet")); nat=nat[(nat.taxon=="Phragmites australis americanus")&(nat.acc<=30)&(~nat.obscured.astype(bool))].copy(); nat["year"]=pd.to_datetime(nat.date).dt.year
def to_px(df,m):
    t=Transformer.from_crs(4326,m["epsg"],always_xy=True); x,y=t.transform(df.lon.values,df.lat.values)
    c=((x-m["x0"])//10).astype(int); r=((m["y1"]-y)//10).astype(int); ok=(c>=0)&(c<1024)&(r>=0)&(r<1024)
    return r,c,ok
def build_labels(wins):
    L=[]
    for k in wins:
        m=meta[k]
        for df,lab,src in [(phr,1,"phrag"),(nat,2,"native")]:
            r,c,ok=to_px(df,m); d=df[ok].assign(r=r[ok],c=c[ok],win=k,label=lab,src=src)
            L.append(d[["id","win","year","r","c","label","src","taxon"]])
        p=os.path.join(C,f"neg_{k}.parquet")
        if os.path.exists(p):
            n=pd.read_parquet(p); n=n[(n.acc<=30)&(~n.obscured.astype(bool))].copy(); n["year"]=pd.to_datetime(n.date).dt.year
            r,c,ok=to_px(n,m); n=n[ok].assign(r=r[ok],c=c[ok],win=k,label=0)
            n["src"]=np.where(n.taxon.str.startswith(WET),"wetplant","otherplant")
            L.append(n[["id","win","year","r","c","label","src","taxon"]])
    L=pd.concat(L); L=L[(L.year>=2017)&(L.year<=2025)]
    return L
lab=build_labels([k for k in WINS if os.path.exists(os.path.join(C,f"neg_{k}.parquet"))])
print(lab.groupby(["win","src"]).size().unstack(fill_value=0))

# ── cell 21 · run_720hf5zkxrympbqy7nm2et7kd1 · succeeded ────────────────────────────────────────────
import os, json, re, requests, numpy as np, rasterio
from rasterio.windows import from_bounds
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); S=os.path.join(C,"s2"); os.makedirs(S,exist_ok=True)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
meta=json.load(open(os.path.join(C,"windows.json"))); m=meta["LPB"]
def scenes(tile,year,months):
    out=[]
    for mo in months:
        x=requests.get(B,params={"list-type":2,"prefix":f"sentinel-s2-l2a-cogs/{tile}/{year}/{mo}/","delimiter":"/"},timeout=60).text
        for p in re.findall(r"<Prefix>(sentinel-s2-l2a-cogs/[^<]+_L2A/)</Prefix>",x):
            name=p.rstrip("/").split("/")[-1]
            j=requests.get(B+p+name+".json",timeout=60).json()
            out.append((j["properties"].get("eo:cloud_cover",100),j["properties"]["datetime"],p,name))
    return sorted(out)
res={}
for yr in [2020,2025]:
    sc=scenes("17/T/NH",yr,[6,7,8,9]); print(yr,[(round(a,1),b[:10]) for a,b,_,_ in sc[:6]])
    res[yr]=sc[:3]
json.dump({str(k):v for k,v in res.items()},open(os.path.join(S,"lpb_scenes.json"),"w"))

# ── cell 22 · run_6q0v1grs0fm3b4v9y67chjpe0t · succeeded ────────────────────────────────────────────
import os, json, numpy as np, rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); S=os.path.join(C,"s2")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
meta=json.load(open(os.path.join(C,"windows.json"))); m=meta["LPB"]
sc=json.load(open(os.path.join(S,"lpb_scenes.json")))
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
for yr in ["2020","2025"]:
    cc,dt,prefix,name=sc[yr][0]
    out={}
    for band in ["B02","B03","B04","B08","B11"]:
        with rasterio.open("/vsicurl/"+B+prefix+band+".tif") as ds:
            w=from_bounds(m["x0"],m["y1"]-10240,m["x0"]+10240,m["y1"],ds.transform)
            out[band]=ds.read(1,window=w,out_shape=(1024,1024),resampling=Resampling.bilinear)
    np.savez_compressed(os.path.join(S,f"LPB_{yr}.npz"),date=dt,**out); print(yr,dt,cc,{k:int(v.mean()) for k,v in out.items()})

# ── cell 23 · run_6k64xy18qraav83b5gv8py84qz · succeeded ────────────────────────────────────────────
import os, json, numpy as np, rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); S=os.path.join(C,"s2")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
meta=json.load(open(os.path.join(C,"windows.json"))); m=meta["LPB"]
sc=json.load(open(os.path.join(S,"lpb_scenes.json")))
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
for cc,dt,prefix,name in sc["2025"][1:]:
    out={}
    for band in ["B02","B03","B04","B08","B11"]:
        with rasterio.open("/vsicurl/"+B+prefix+band+".tif") as ds:
            w=from_bounds(m["x0"],m["y1"]-10240,m["x0"]+10240,m["y1"],ds.transform)
            out[band]=ds.read(1,window=w,out_shape=(1024,1024),resampling=Resampling.bilinear)
    z=(out["B04"]==0).mean(); print(dt,cc,z)
    if z<0.01:
        np.savez_compressed(os.path.join(S,"LPB_2025.npz"),date=dt,**out); break

# ── cell 24 · run_c0a29g5aqxqzgjrt6cyx3e2khs · succeeded ────────────────────────────────────────────
import os, json, re, requests, numpy as np, rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); S=os.path.join(C,"s2")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
meta=json.load(open(os.path.join(C,"windows.json"))); m=meta["LPB"]
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
def scenes(tile,year,months):
    out=[]
    for mo in months:
        x=requests.get(B,params={"list-type":2,"prefix":f"sentinel-s2-l2a-cogs/{tile}/{year}/{mo}/","delimiter":"/"},timeout=60).text
        for p in re.findall(r"<Prefix>(sentinel-s2-l2a-cogs/[^<]+_L2A/)</Prefix>",x):
            name=p.rstrip("/").split("/")[-1]; j=requests.get(B+p+name+".json",timeout=60).json()
            out.append((j["properties"].get("eo:cloud_cover",100),j["properties"]["datetime"],p,name))
    return sorted(out)
for cc,dt,prefix,name in scenes("17/T/NH",2025,[7,8,9]):
    if cc>5: continue
    with rasterio.open("/vsicurl/"+B+prefix+"B04.tif") as ds:
        w=from_bounds(m["x0"],m["y1"]-10240,m["x0"]+10240,m["y1"],ds.transform)
        a=ds.read(1,window=w,out_shape=(256,256))
    print(dt[:10],cc,(a==0).mean())
    if (a==0).mean()<0.01:
        out={}
        for band in ["B02","B03","B04","B08","B11"]:
            with rasterio.open("/vsicurl/"+B+prefix+band+".tif") as ds:
                w=from_bounds(m["x0"],m["y1"]-10240,m["x0"]+10240,m["y1"],ds.transform)
                out[band]=ds.read(1,window=w,out_shape=(1024,1024),resampling=Resampling.bilinear)
        np.savez_compressed(os.path.join(S,"LPB_2025.npz"),date=dt,**out); print("saved",dt); break

# ── cell 25 · run_9fkf86ex3r29r1h2vyg9tjf72x · succeeded ────────────────────────────────────────────
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score
ET=os.path.join(C,"emb_train")
lab=build_labels(WINS)
# inland training blocks
tb=pd.read_csv(os.path.join(C,"train_blocks.csv")); ntb=pd.read_parquet(os.path.join(C,"neg_trainblocks.parquet"))
ntb=ntb[(ntb.acc<=30)&(~ntb.obscured.astype(bool))].copy(); ntb["year"]=pd.to_datetime(ntb.date).dt.year
t17=Transformer.from_crs(4326,32617,always_xy=True)
TL=[]
for r in tb.itertuples():
    blk=f"b{r.cx}_{r.cy}_{r.year}"; x0=r.cx*10240; y1=(r.cy+1)*10240
    for df,labv,src in [(phr[phr.year==r.year],1,"phrag"),(nat[nat.year==r.year],2,"native"),(ntb[(ntb.blk==blk)&(ntb.year==r.year)],0,None)]:
        x,y=t17.transform(df.lon.values,df.lat.values); c=((x-x0)//10).astype(int); rr=((y1-y)//10).astype(int); ok=(c>=0)&(c<1024)&(rr>=0)&(rr<1024)
        d=df[ok].assign(r=rr[ok],c=c[ok],win=blk,label=labv)
        d["src"]=src if src else np.where(d.taxon.str.startswith(WET),"wetplant","otherplant")
        TL.append(d[["id","win","year","r","c","label","src","taxon"]])
lab=pd.concat([lab]+TL)
lab=lab.drop_duplicates(["win","year","r","c","label"])
lab["group"]=lab.win.str.replace(r"_\d{4}$","",regex=True)
print(lab.groupby("src").size().to_dict(), lab.group.nunique())
# features
feats=np.zeros((len(lab),64),np.float32)
for (w,y),idx in lab.groupby(["win","year"]).groups.items():
    pos=lab.index.get_indexer_for(idx) if False else None
lab=lab.reset_index(drop=True)
for (w,y),g in lab.groupby(["win","year"]):
    p=os.path.join(E,f"{w}_{y}.npy") if not w.startswith("b") else os.path.join(ET,f"{w}.npy")
    a=np.load(p,mmap_mode="r"); feats[g.index]=deq(np.asarray(a[:,g.r.values,g.c.values])).T
# add water negatives
WN=[];WF=[]
for k in WINS:
    occ=np.load(os.path.join(C,f"jrc_occ_{k}.npy")); wi=np.flatnonzero((occ>=95)&(occ<=100))
    for y in YEARS:
        s=rng.choice(wi,100,replace=False); a=load(k,y).reshape(64,-1)
        WF.append(deq(np.asarray(a[:,s])).T); WN.append(pd.DataFrame(dict(id=-1,win=k,year=y,r=s//1024,c=s%1024,label=0,src="water",taxon="water",group=k)))
lab=pd.concat([lab]+WN,ignore_index=True); feats=np.vstack([feats]+WF)
ok=~np.isnan(feats).any(1)&(np.abs(feats).sum(1)>0); lab=lab[ok].reset_index(drop=True); feats=feats[ok]
lab.to_parquet(os.path.join(C,"labels_all.parquet")); np.save(os.path.join(C,"feats_all.npy"),feats)
print(lab.groupby("src").size().to_dict())

# ── cell 26 · run_qe2yakmyxv62n60tfdwr4f5vy6 · succeeded ────────────────────────────────────────────
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import warnings; warnings.filterwarnings("ignore")
def fit_model(Xtr,ytr,kind="gbm"):
    if kind=="gbm":
        return HistGradientBoostingClassifier(max_iter=300,learning_rate=0.05,class_weight="balanced",random_state=0).fit(Xtr,ytr)
    return make_pipeline(StandardScaler(),LogisticRegression(max_iter=3000,class_weight="balanced")).fit(Xtr,ytr)
def cv(lab,feats,kind):
    use=lab.label.isin([0,1]).values
    L=lab[use].reset_index(drop=True); F=feats[use]; y=(L.label==1).values.astype(int)
    groups=L.group.values; ug=np.unique(groups)
    # 5 folds of whole groups, balanced-ish by random assignment
    r=np.random.default_rng(1); fold_of={g:i%5 for i,g in enumerate(r.permutation(ug))}
    fold=np.array([fold_of[g] for g in groups]); p=np.zeros(len(L))
    for f in range(5):
        m=fit_model(F[fold!=f],y[fold!=f],kind); p[fold==f]=m.predict_proba(F[fold==f])[:,1]
    return L.assign(p=p,y=y)
res={}
for kind in ["gbm","logit"]:
    R=cv(lab,feats,kind); res[kind]=R
    hard=R[R.src.isin(["phrag","wetplant"])]
    print(kind,"AUC all",round(roc_auc_score(R.y,R.p),3),"AP",round(average_precision_score(R.y,R.p),3),
          "AUC vs wetland plants",round(roc_auc_score(hard.y,hard.p),3),"AUC vs other plants",round(roc_auc_score(R[R.src.isin(['phrag','otherplant'])].y,R[R.src.isin(['phrag','otherplant'])].p),3))
R=res["gbm"]; R.to_parquet(os.path.join(C,"cv_gbm.parquet"))
for q in [0.5,0.7,0.8,0.9]:
    print(q,"recall",round((R[R.y==1].p>q).mean(),3),"FP wet",round((R[R.src=="wetplant"].p>q).mean(),3),"FP other",round((R[R.src=="otherplant"].p>q).mean(),3),"FP water",round((R[R.src=="water"].p>q).mean(),4))

# ── cell 27 · run_p10xmmpb7711x1n7n6rb1n29e7 · succeeded ────────────────────────────────────────────
from scipy.ndimage import uniform_filter
def feats_nbhd(lab,size):
    F=np.zeros((len(lab),64),np.float32)
    for (w,y),g in lab.groupby(["win","year"]):
        p=os.path.join(E,f"{w}_{y}.npy") if not str(w).startswith("b") else os.path.join(ET,f"{w}.npy")
        a=np.load(p,mmap_mode="r"); h=size//2
        rr=np.clip(g.r.values,h,1023-h); cc=np.clip(g.c.values,h,1023-h)
        acc=np.zeros((len(g),64),np.float32)
        for dr in range(-h,h+1):
            for dc in range(-h,h+1):
                acc+=deq(np.asarray(a[:,rr+dr,cc+dc])).T
        F[g.index]=acc/(size*size)
    return F
# attach accuracy to labels
accmap=pd.concat([pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet"))[["id","acc"]]]+[pd.read_parquet(os.path.join(C,f))[["id","acc"]] for f in os.listdir(C) if f.startswith("neg_")]).drop_duplicates("id").set_index("id").acc
lab["acc"]=lab.id.map(accmap)
for size in [3,5]:
    F=feats_nbhd(lab,size)
    for kind in ["logit"]:
        R=cv(lab,F,kind); hard=R[R.src.isin(["phrag","wetplant"])]
        print(size,kind,"AUC all",round(roc_auc_score(R.y,R.p),3),"vs wet",round(roc_auc_score(hard.y,hard.p),3))
    np.save(os.path.join(C,f"feats_n{size}.npy"),F)
# accuracy filter on positives
sub=lab[~((lab.label==1)&(lab.acc>10))]
R=cv(sub.reset_index(drop=True),np.load(os.path.join(C,"feats_n3.npy"))[sub.index],"logit"); hard=R[R.src.isin(["phrag","wetplant"])]
print("acc<=10 pos n",(sub.label==1).sum(),"AUC",round(roc_auc_score(R.y,R.p),3),"vs wet",round(roc_auc_score(hard.y,hard.p),3))

# ── cell 28 · run_5thj93tpwjer57qwx7cz67mhxt · succeeded ────────────────────────────────────────────
R=cv(lab,np.load(os.path.join(C,"feats_n3.npy")),"logit")
R["coastal"]=~R.group.str.startswith("b")
for cst in [True,False]:
    S_=R[R.coastal==cst]; h=S_[S_.src.isin(["phrag","wetplant"])]
    print("coastal" if cst else "inland", "npos",S_.y.sum(),"AUC",round(roc_auc_score(S_.y,S_.p),3),"vs wet",round(roc_auc_score(h.y,h.p),3) if h.y.nunique()>1 else None)
# stand-confirmed positives: another phrag obs (any year) within 2 pixels
pos=lab[lab.label==1]
cnt=[]
for i,rw in pos.iterrows():
    same=pos[(pos.group==rw.group)&(abs(pos.r-rw.r)<=2)&(abs(pos.c-rw.c)<=2)]
    cnt.append(len(same))
lab.loc[pos.index,"nn"]=cnt
print(pd.Series(cnt).value_counts().sort_index().head(8).to_dict())
# which wetland taxa get high p
h=R[R.src=="wetplant"].copy(); h["genus"]=h.taxon.str.split().str[0]
print(h.groupby("genus").p.agg(["size","mean"]).sort_values("size",ascending=False).head(12).round(3))

# ── cell 29 · run_y64b815rw8zh1y4p8tashzdrr3 · succeeded ────────────────────────────────────────────
F3=np.load(os.path.join(C,"feats_n3.npy"))
sub=lab[~((lab.label==1)&(lab.nn<3))]
R2=cv(sub.reset_index(drop=True),F3[sub.index],"logit"); h=R2[R2.src.isin(["phrag","wetplant"])]
print("confirmed pos",int(R2.y.sum()),"AUC",round(roc_auc_score(R2.y,R2.p),3),"vs wet",round(roc_auc_score(h.y,h.p),3))
R3=cv(sub.reset_index(drop=True),F3[sub.index],"gbm"); h=R3[R3.src.isin(["phrag","wetplant"])]
print("gbm confirmed AUC",round(roc_auc_score(R3.y,R3.p),3),"vs wet",round(roc_auc_score(h.y,h.p),3))
# multi-year mean features (y-1..y+1) for 3x3
def feats_multi(lab):
    F=np.zeros((len(lab),64),np.float32); n=np.zeros(len(lab))
    for (w,y),g in lab.groupby(["win","year"]):
        if str(w).startswith("b"):
            F[g.index]+=F3[g.index]; n[g.index]+=1; continue
        for yy in [y-1,y,y+1]:
            if yy<2017 or yy>2025: continue
            a=np.load(os.path.join(E,f"{w}_{yy}.npy"),mmap_mode="r"); rr=np.clip(g.r.values,1,1022); cc=np.clip(g.c.values,1,1022)
            acc=np.zeros((len(g),64),np.float32)
            for dr in (-1,0,1):
                for dc in (-1,0,1): acc+=deq(np.asarray(a[:,rr+dr,cc+dc])).T
            F[g.index]+=acc/9; n[g.index]+=1
    return F/n[:,None]
FM=feats_multi(lab)
R4=cv(lab,FM,"logit"); h=R4[R4.src.isin(["phrag","wetplant"])]; hc=R4[(~R4.group.str.startswith("b"))]
print("multi-year AUC",round(roc_auc_score(R4.y,R4.p),3),"vs wet",round(roc_auc_score(h.y,h.p),3),"coastal",round(roc_auc_score(hc.y,hc.p),3))

# ── cell 30 · run_mn7016b16hc71z0ztwtznndtqb · succeeded ────────────────────────────────────────────
h=R4.copy(); h["genus"]=h.taxon.str.split().str[0]
for gname in ["Typha","Nymphaea","Lythrum","Schoenoplectus","Carex","Impatiens"]:
    s=h[(h.y==1)|(h.genus==gname)]
    print(gname,(h.genus==gname).sum(),round(roc_auc_score(s.y,s.p),3))
# exposed-ground test with sightings
water={k:np.load(os.path.join(O,f"water_{k}.npy")) for k in WINS}
L=lab[~lab.group.str.startswith("b")&lab.label.isin([0,1])&(lab.src!="water")].copy()
def state(row):
    w=water[row.win]; hi=w[2,row.r,row.c] | w[3,row.r,row.c]  # 2019 or 2020
    now=w[row.year-2017,row.r,row.c]; pre=w[0:2,row.r,row.c].max() # 2017-18
    return pd.Series(dict(hi=hi,now=now,pre=pre))
L[["hi","now","pre"]]=L.apply(state,axis=1)
L["exposed"]=(L.hi==1)&(L.now==0)
post=L[L.year>=2021]
print(post.groupby(["win","exposed"]).agg(n=("label","size"),phr=("label","sum")).unstack())
t=post.groupby("exposed").agg(n=("label","size"),phr=("label","sum")); t["share"]=t.phr/t.n; print(t)

# ── cell 31 · run_01wx9051cwkz4rqw9ktw9d6n0f · failed — left out: it did not succeed, so a re-run skips it ──

# ── cell 32 · run_g2q938b72gk21yntq2msf8013y · succeeded ────────────────────────────────────────────
import requests, os, json, rasterio, numpy as np, pandas as pd
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); U=os.path.join(C,"usgs"); os.makedirs(U,exist_ok=True)
d=requests.get("https://www.sciencebase.gov/catalog/item/5d0ce92ce4b0941bde51dd61?format=json",timeout=60).json()
for f in d["files"]:
    p=os.path.join(U,f["name"])
    if not os.path.exists(p): open(p,"wb").write(requests.get(f["url"],timeout=600).content)
print(os.listdir(U))
print(open(os.path.join(U,"HuronErie_ConfusionMatrix.csv")).read())
with rasterio.open(os.path.join(U,"HuronErie_mosaic_update.tif")) as ds:
    print(ds.crs, ds.res, ds.bounds, ds.shape, ds.dtypes, ds.nodata)
    a=ds.read(1)
vals,cnt=np.unique(a,return_counts=True); print(dict(zip(vals.tolist(),cnt.tolist())))
print(open(os.path.join(U,"HuronErie_mosaic_update.tif.aux.xml")).read())

# ── cell 33 · run_7x4wrart1ejcqkfhjpb16zh82q · succeeded ────────────────────────────────────────────
import os, json, time, numpy as np, pandas as pd, rasterio
from rasterio.windows import Window, from_bounds
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); U=os.path.join(C,"usgs"); EU=os.path.join(C,"emb_us"); os.makedirs(EU,exist_ok=True)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tiff", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
ix=pd.read_csv(os.path.join(C,"aef_index_son.csv"))
ixall=pd.read_csv(os.path.join(C,"aef_index.csv"),usecols=["path","year","utm_zone","utm_west","utm_south","utm_east","utm_north"])
ixus=ixall[(ixall.utm_zone=="17N")&(ixall.utm_east>200000)&(ixall.utm_west<460000)&(ixall.utm_north>4530000)&(ixall.utm_south<4910000)]
ixus.to_csv(os.path.join(C,"aef_index_us.csv"),index=False)
ds=rasterio.open(os.path.join(U,"HuronErie_mosaic_update.tif")); M=ds.read(1)
# block counts of phragmites at 10240 m blocks
T=ds.transform; rows,cols=np.nonzero(M==18)
x=T.c+(cols+0.5)*T.a; y=T.f+(rows+0.5)*T.e
bx=(x//10240).astype(int); by=(y//10240).astype(int)
bc=pd.Series(1,index=pd.MultiIndex.from_arrays([bx,by])).groupby(level=[0,1]).size().sort_values(ascending=False)
print(len(bc), bc.head(30).to_dict())
sel=bc[bc>=1500].index.tolist()[:30]; print(len(sel), "phrag px in sel", int(bc[bc>=1500].head(30).sum()))
json.dump([list(map(int,s)) for s in sel],open(os.path.join(C,"us_blocks.json"),"w"))
def read_win(x0,y1,n,year):
    x1=x0+n*10; y0=y1-n*10; out=np.full((64,n,n),-128,np.int8)
    s=ixus[(ixus.year==year)&(ixus.utm_west<x1)&(ixus.utm_east>x0)&(ixus.utm_south<y1)&(ixus.utm_north>y0)]
    for _,f in s.iterrows():
        url="/vsicurl/https://s3.us-west-2.amazonaws.com/"+f.path.replace("s3://","")
        ox0=max(x0,f.utm_west); ox1=min(x1,f.utm_east); oy0=max(y0,f.utm_south); oy1=min(y1,f.utm_north)
        c0=int((ox0-f.utm_west)//10); r0=int((oy0-f.utm_south)//10); w=int((ox1-ox0)//10); h=int((oy1-oy0)//10)
        if w<=0 or h<=0: continue
        with rasterio.open(url) as dd: a=dd.read(window=Window(c0,r0,w,h))[:,::-1,:]
        out[:,int((y1-oy1)//10):int((y1-oy1)//10)+h,int((ox0-x0)//10):int((ox0-x0)//10)+w]=a
    return out
def job(b):
    bx,by=b; p=os.path.join(EU,f"u{bx}_{by}_2017.npy")
    if os.path.exists(p): return "skip"
    for k in range(3):
        try:
            a=read_win(bx*10240,(by+1)*10240,1024,2017); np.save(p+".tmp.npy",a); os.replace(p+".tmp.npy",p)
            lab=np.full((1024,1024),-128,np.int8)
            reproject(M,lab,src_transform=T,src_crs=ds.crs,dst_transform=from_origin(bx*10240,(by+1)*10240,10,10),dst_crs=ds.crs,resampling=Resampling.nearest,src_nodata=-128,dst_nodata=-128)
            np.save(os.path.join(EU,f"u{bx}_{by}_lab.npy"),lab); return p
        except Exception as e: err=e; time.sleep(5)
    return "ERR "+str(err)
t0=time.time()
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(job,sel): print(r, round(time.time()-t0), flush=True)

# ── cell 34 · run_qqwzg78wwwem1r6r78zp2v8by1 · succeeded ────────────────────────────────────────────
import os, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score
from scipy.ndimage import uniform_filter, minimum_filter, maximum_filter
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); EU=os.path.join(C,"emb_us"); E=os.path.join(C,"emb"); O=os.path.join(C,"maps")
def deq(a): a=a.astype(np.float32); return (np.abs(a)/127.5)**2*np.sign(a)
blocks=[tuple(b) for b in json.load(open(os.path.join(C,"us_blocks.json")))]
CLS={1:"Urban",2:"Suburban",3:"Grass",4:"Paved",5:"Agriculture",6:"Pasture",7:"Orchard",8:"Forest",9:"Conifer",10:"Shrub",11:"Barren",12:"Dark barren",13:"Water",14:"Aquatic bed",15:"Wet meadow/emergent",16:"Schoenoplectus",17:"Typha",18:"Phragmites",19:"Dead Phragmites",23:"Shrub wetland",24:"Forested wetland"}
rng=np.random.default_rng(2027)
Xs=[];Ys=[];Gs=[]
for b in blocks:
    lab=np.load(os.path.join(EU,f"u{b[0]}_{b[1]}_lab.npy")); a=np.load(os.path.join(EU,f"u{b[0]}_{b[1]}_2017.npy"),mmap_mode="r")
    valid=(np.asarray(a[0])!=-128)
    # pure pixels: 3x3 neighbourhood all same class
    pure=(minimum_filter(lab,3)==maximum_filter(lab,3))&(lab!=-128)&valid
    for cl in CLS:
        idx=np.flatnonzero(pure&(lab==cl))
        if len(idx)==0: continue
        k=3000 if cl==18 else (800 if cl in (13,14,15,16,17,19,23,24) else 300)
        s=rng.choice(idx,min(k,len(idx)),replace=False)
        Xs.append(deq(np.asarray(a.reshape(64,-1)[:,s])).T); Ys.append(np.full(len(s),cl)); Gs.append(np.full(len(s),f"{b[0]}_{b[1]}"))
X=np.vstack(Xs); Y=np.concatenate(Ys); G=np.concatenate(Gs)
print(X.shape, pd.Series(Y).map(CLS).value_counts().to_dict())
# sanity: water label vs JRC-free check: embedding-based water model not in memory; check water/land separability quickly
ug=np.unique(G); r=np.random.default_rng(1); fold={g:i%5 for i,g in enumerate(r.permutation(ug))}; F=np.array([fold[g] for g in G])
y=(Y==18).astype(int); p=np.zeros(len(y)); pm=np.zeros((len(y),len(CLS)))
for f in range(5):
    m=HistGradientBoostingClassifier(max_iter=400,learning_rate=0.05,class_weight="balanced",random_state=0).fit(X[F!=f],y[F!=f])
    p[F==f]=m.predict_proba(X[F==f])[:,1]
print("held-out-block AUC phrag vs all",round(roc_auc_score(y,p),3),"AP",round(average_precision_score(y,p),3))
for cl in [17,16,15,14,19,23,13,10,6]:
    s=(Y==18)|(Y==cl); print(" vs",CLS[cl],round(roc_auc_score(y[s],p[s]),3))
for t in [0.5,0.6,0.7,0.8]:
    print(t,"recall",round((p[y==1]>t).mean(),3),"Typha FP",round((p[Y==17]>t).mean(),3),"emergent FP",round((p[Y==15]>t).mean(),3),"F1",round(f1_score(y,p>t),3))
np.save(os.path.join(C,"us_X.npy"),X); np.save(os.path.join(C,"us_Y.npy"),Y); np.save(os.path.join(C,"us_G.npy"),G); np.save(os.path.join(C,"us_pcv.npy"),p)

# ── cell 35 · run_2zbv7p84g9vb6tnf3nx68mgrm8 · succeeded ────────────────────────────────────────────
import time
t0=time.time()
models={}
for f in range(5):
    models[f]=HistGradientBoostingClassifier(max_iter=400,learning_rate=0.05,class_weight="balanced",random_state=0).fit(X[F!=f],y[F!=f])
full=HistGradientBoostingClassifier(max_iter=400,learning_rate=0.05,class_weight="balanced",random_state=0).fit(X,y)
import pickle; pickle.dump(full,open(os.path.join(C,"phrag_model_full.pkl"),"wb"))
rows=[]; PROB={}
for b in blocks:
    g=f"{b[0]}_{b[1]}"; lab=np.load(os.path.join(EU,f"u{g}_lab.npy")); a=np.load(os.path.join(EU,f"u{g}_2017.npy"))
    valid=(a[0]!=-128)&(lab!=-128)
    pr=np.full(lab.shape,np.nan,np.float32)
    Xa=deq(a.reshape(64,-1)[:,valid.ravel()]).T
    pr[valid]=models[fold[g]].predict_proba(Xa)[:,1]
    PROB[g]=pr
    for t in [0.5,0.6,0.7,0.8]:
        pm=(pr>t)&valid; mm=(lab==18)&valid
        tp=(pm&mm).sum()
        rows.append(dict(block=g,t=t,mapped=int(mm.sum()),pred=int(pm.sum()),tp=int(tp)))
R=pd.DataFrame(rows); S=R.groupby("t")[["mapped","pred","tp"]].sum()
S["UA"]=S.tp/S.pred; S["PA"]=S.tp/S.mapped; S["area_ratio"]=S.pred/S.mapped; print(S.round(3)); print(round(time.time()-t0))
R.to_csv(os.path.join(C,"us_fullblock_validation.csv"),index=False)

# ── cell 36 · run_ead3a29w97kn97pjyfc422beek · succeeded ────────────────────────────────────────────
from scipy.ndimage import distance_transform_edt
meta=json.load(open(os.path.join(C,"windows.json"))); WINS=list(meta); YEARS=list(range(2017,2026))
t0=time.time()
for k in WINS:
    p=os.path.join(O,f"phrag_{k}.npy")
    if os.path.exists(p): continue
    occ=np.load(os.path.join(C,f"jrc_occ_{k}.npy")).astype(float); occ[occ>100]=0
    lake=occ>=50; dist=distance_transform_edt(~lake)*10
    zone=(dist<=1000)&(occ<95)   # coastal zone: within 1 km of open water, not permanent water
    np.save(os.path.join(O,f"zone_{k}.npy"),zone)
    stack=np.full((9,1024,1024),255,np.uint8)
    zi=np.flatnonzero(zone.ravel())
    for i,yr in enumerate(YEARS):
        a=np.load(os.path.join(E,f"{k}_{yr}.npy"),mmap_mode="r").reshape(64,-1)
        Xa=deq(np.asarray(a[:,zi])).T
        pr=full.predict_proba(Xa)[:,1]
        s=stack[i].ravel(); s[zi]=(pr*200).astype(np.uint8); stack[i]=s.reshape(1024,1024)
    np.save(p,stack); print(k, zone.sum(), [round(float(((stack[i]>=140)&(stack[i]!=255)).sum())*0.01,1) for i in range(9)], round(time.time()-t0), flush=True)

# ── cell 37 · run_vh2c21ezyhajmq3r6d5637vybj · succeeded ────────────────────────────────────────────
import os, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from pyproj import Transformer
from sklearn.metrics import roc_auc_score
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); E=os.path.join(C,"emb")
def deq(a): a=a.astype(np.float32); return (np.abs(a)/127.5)**2*np.sign(a)
meta=json.load(open(os.path.join(C,"windows.json"))); full=pickle.load(open(os.path.join(C,"phrag_model_full.pkl"),"rb"))
WET=("Typha","Schoenoplectus","Scirpus","Bolboschoenus","Sparganium","Lythrum","Phalaris","Calamagrostis","Carex","Juncus","Sagittaria","Pontederia","Nymphaea","Nuphar","Eleocharis","Zizania","Glyceria","Leersia","Iris","Decodon","Cephalanthus","Butomus","Hydrocharis","Alisma","Peltandra","Spartina","Impatiens","Persicaria","Bidens","Eupatorium","Eutrochium","Asclepias incarnata","Verbena hastata","Lycopus","Equisetum","Acorus","Thelypteris","Onoclea","Cornus sericea","Salix","Myriophyllum","Potamogeton","Ceratophyllum","Vallisneria","Lemna")
ph=pd.read_parquet(os.path.join(C,"inat_phrag_on.parquet")); ph=ph[(ph.acc<=30)&(~ph.obscured.astype(bool))].copy()
ph["src"]=np.where(ph.taxon=="Phragmites australis americanus","native","phrag")
L=[]
for k,m in meta.items():
    n=pd.read_parquet(os.path.join(C,f"neg_{k}.parquet")); n=n[(n.acc<=30)&(~n.obscured.astype(bool))].copy()
    n["src"]=np.where(n.taxon.str.startswith(WET),"wetplant","otherplant")
    d=pd.concat([ph[["id","taxon","lon","lat","date","src"]],n[["id","taxon","lon","lat","date","src"]]])
    d["year"]=pd.to_datetime(d.date).dt.year; d=d[(d.year>=2017)&(d.year<=2025)]
    t=Transformer.from_crs(4326,m["epsg"],always_xy=True); x,yv=t.transform(d.lon.values,d.lat.values)
    c=((x-m["x0"])//10).astype(int); r=((m["y1"]-yv)//10).astype(int); ok=(c>=0)&(c<1024)&(r>=0)&(r<1024)
    d=d[ok].assign(r=r[ok],c=c[ok],win=k); L.append(d)
L=pd.concat(L).drop_duplicates(["win","year","r","c","src"]).reset_index(drop=True)
P=np.zeros(len(L))
for (w,yr),g in L.groupby(["win","year"]):
    a=np.load(os.path.join(E,f"{w}_{yr}.npy"),mmap_mode="r")
    # take max prob over 3x3 to allow for GPS error
    best=np.zeros(len(g))
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            rr=np.clip(g.r.values+dr,0,1023); cc=np.clip(g.c.values+dc,0,1023)
            best=np.maximum(best,full.predict_proba(deq(np.asarray(a[:,rr,cc])).T)[:,1])
    P[g.index]=best
L["p"]=P; L["genus"]=L.taxon.str.split().str[0]; L.to_parquet(os.path.join(C,"ontario_inat_test.parquet"))
print(L.src.value_counts().to_dict())
pos=L[L.src=="phrag"]
def auc(neg): s=pd.concat([pos,neg]); return round(roc_auc_score((s.src=="phrag").astype(int),s.p),3), len(neg)
print("vs all other plants",auc(L[L.src.isin(["otherplant","wetplant"])]))
print("vs wetland plants",auc(L[L.src=="wetplant"]))
for gname in ["Typha","Lythrum","Nymphaea","Schoenoplectus","Carex","Impatiens","Salix"]: print(" vs",gname,auc(L[L.genus==gname]))
print("native americanus vs invasive", L[L.src=="native"].p.describe().round(3).to_dict(), "flagged>0.7:", round((L[L.src=="native"].p>0.7).mean(),3), "invasive flagged", round((pos.p>0.7).mean(),3))
print("wet plants flagged", round((L[L.src=="wetplant"].p>0.7).mean(),3), "other", round((L[L.src=="otherplant"].p>0.7).mean(),3))
print(pos.groupby("win").p.apply(lambda s:(s>0.7).mean()).round(2).to_dict())

# ── cell 38 · run_4bn3xg5zq19dbzdjft4q9kzhkk · succeeded ────────────────────────────────────────────
import os, json, time, numpy as np, pandas as pd, rasterio
from rasterio.windows import Window
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); EU=os.path.join(C,"emb_us")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tiff", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
ixus=pd.read_csv(os.path.join(C,"aef_index_us.csv"))
blocks=[tuple(b) for b in json.load(open(os.path.join(C,"us_blocks.json")))]
def read_win(x0,y1,n,year):
    x1=x0+n*10; y0=y1-n*10; out=np.full((64,n,n),-128,np.int8)
    s=ixus[(ixus.year==year)&(ixus.utm_west<x1)&(ixus.utm_east>x0)&(ixus.utm_south<y1)&(ixus.utm_north>y0)]
    for _,f in s.iterrows():
        url="/vsicurl/https://s3.us-west-2.amazonaws.com/"+f.path.replace("s3://","")
        ox0=max(x0,f.utm_west); ox1=min(x1,f.utm_east); oy0=max(y0,f.utm_south); oy1=min(y1,f.utm_north)
        c0=int((ox0-f.utm_west)//10); r0=int((oy0-f.utm_south)//10); w=int((ox1-ox0)//10); h=int((oy1-oy0)//10)
        if w<=0 or h<=0: continue
        with rasterio.open(url) as dd: a=dd.read(window=Window(c0,r0,w,h))[:,::-1,:]
        out[:,int((y1-oy1)//10):int((y1-oy1)//10)+h,int((ox0-x0)//10):int((ox0-x0)//10)+w]=a
    return out
def job(arg):
    (bx,by),yr=arg; p=os.path.join(EU,f"u{bx}_{by}_{yr}.npy")
    if os.path.exists(p): return "skip"
    for k in range(3):
        try: a=read_win(bx*10240,(by+1)*10240,1024,yr); np.save(p+".tmp.npy",a); os.replace(p+".tmp.npy",p); return p
        except Exception as e: err=e; time.sleep(5)
    return "ERR "+str(err)
with ThreadPoolExecutor(6) as ex: res=list(ex.map(job,[(b,y) for b in blocks for y in (2016+0*1+2,2019) ]))
print(sum(r.endswith(".npy") for r in res), [r for r in res if r.startswith("ERR")][:3])

# ── cell 39 · run_egds4b50p46n3jss3xn7p0zmte · succeeded ────────────────────────────────────────────
t0=time.time()
rng=np.random.default_rng(7)
SAMP={}
for b in blocks:
    g=f"{b[0]}_{b[1]}"; lab=np.load(os.path.join(EU,f"u{g}_lab.npy"))
    valid=(lab!=-128)
    for yr in (2017,2018,2019):
        a=np.load(os.path.join(EU,f"u{g}_{yr}.npy"),mmap_mode="r"); valid&=(np.asarray(a[0])!=-128)
    idx=rng.choice(np.flatnonzero(valid),60000,replace=False); SAMP[g]=(idx,lab.ravel()[idx])
def area_test(models_by_fold, years=(2017,2018,2019)):
    out=[]
    for b in blocks:
        g=f"{b[0]}_{b[1]}"; idx,lv=SAMP[g]
        for yr in years:
            a=np.load(os.path.join(EU,f"u{g}_{yr}.npy"),mmap_mode="r").reshape(64,-1)
            pr=models_by_fold[fold[g]].predict_proba(deq(np.asarray(a[:,idx])).T)[:,1]
            out.append(dict(block=g,year=yr,mapped=(lv==18).sum(),pred=(pr>0.7).sum(),tp=((pr>0.7)&(lv==18)).sum(),auc=roc_auc_score(lv==18,pr) if (lv==18).any() else np.nan))
    D=pd.DataFrame(out); S=D.groupby("year")[["mapped","pred","tp"]].sum(); S["UA"]=S.tp/S.pred; S["PA"]=S.tp/S.mapped; S["ratio"]=S.pred/S.mapped; S["medAUC"]=D.groupby("year").auc.median()
    return D,S
D1,S1=area_test(models); print("2017-only model\n",S1.round(3))
# multi-year training: 2017+2018 embeddings with 2017 labels (pure pixels)
Xs=[];Ys=[];Gs=[]
for b in blocks:
    g=f"{b[0]}_{b[1]}"; lab=np.load(os.path.join(EU,f"u{g}_lab.npy"))
    pure=(minimum_filter(lab,3)==maximum_filter(lab,3))&(lab!=-128)
    for yr in (2017,2018):
        a=np.load(os.path.join(EU,f"u{g}_{yr}.npy"),mmap_mode="r"); ok=pure&(np.asarray(a[0])!=-128)
        for cl in CLS:
            ii=np.flatnonzero(ok&(lab==cl))
            if len(ii)==0: continue
            k=1500 if cl==18 else (400 if cl in (13,14,15,16,17,19,23,24) else 150)
            s=rng.choice(ii,min(k,len(ii)),replace=False)
            Xs.append(deq(np.asarray(a.reshape(64,-1)[:,s])).T); Ys.append(np.full(len(s),cl)); Gs.append(np.full(len(s),g))
X2=np.vstack(Xs); Y2=np.concatenate(Ys); G2=np.concatenate(Gs); y2=(Y2==18).astype(int); F2=np.array([fold[g] for g in G2])
models2={f:HistGradientBoostingClassifier(max_iter=400,learning_rate=0.05,class_weight="balanced",random_state=0).fit(X2[F2!=f],y2[F2!=f]) for f in range(5)}
D2,S2=area_test(models2); print("2017+2018 model\n",S2.round(3)); print(round(time.time()-t0))
np.save(os.path.join(C,"us_X2.npy"),X2); np.save(os.path.join(C,"us_Y2.npy"),Y2); np.save(os.path.join(C,"us_G2.npy"),G2)

# ── cell 40 · run_vgtjrm5b7t0pjv7jn5m96hpyba · succeeded ────────────────────────────────────────────
full2=HistGradientBoostingClassifier(max_iter=400,learning_rate=0.05,class_weight="balanced",random_state=0).fit(X2,y2)
pickle.dump(full2,open(os.path.join(C,"phrag_model_full2.pkl"),"wb"))
t0=time.time()
for k in WINS:
    p=os.path.join(O,f"phrag2_{k}.npy")
    if os.path.exists(p): continue
    zone=np.load(os.path.join(O,f"zone_{k}.npy")); zi=np.flatnonzero(zone.ravel())
    stack=np.full((9,1024,1024),255,np.uint8)
    for i,yr in enumerate(YEARS):
        a=np.load(os.path.join(E,f"{k}_{yr}.npy"),mmap_mode="r").reshape(64,-1)
        pr=full2.predict_proba(deq(np.asarray(a[:,zi])).T)[:,1]
        s=stack[i].ravel(); s[zi]=np.round(pr*200).astype(np.uint8); stack[i]=s.reshape(1024,1024)
    np.save(p,stack); print(k,[round(float(((stack[i]>=140)&(stack[i]!=255)).sum())*0.01,1) for i in range(9)], round(time.time()-t0), flush=True)

# ── cell 41 · run_s817cc0fyb8jmcxc3286f2s54m · succeeded ────────────────────────────────────────────
rows=[]; dist_rows=[]
from scipy.ndimage import distance_transform_edt
for k in WINS:
    P=np.load(os.path.join(O,f"phrag2_{k}.npy")); Wt=np.load(os.path.join(O,f"water_{k}.npy")); zone=np.load(os.path.join(O,f"zone_{k}.npy"))
    ph=(P>=140)&(P!=255)   # p>=0.7
    A=ph[0:3].sum(0)>=2    # 2017-2019 majority
    B=ph[6:9].sum(0)>=2    # 2023-2025 majority
    high=(Wt[2]|Wt[3]).astype(bool); lowland=(Wt[6:9].sum(0)==0)
    exposed=zone&high&lowland
    stable=zone&(Wt.sum(0)==0)
    newB=B&~A
    # distance from 2017-2019 stands
    dA=distance_transform_edt(~A)*10
    for nm,msk in [("exposed",exposed),("stable",stable)]:
        n=msk.sum()
        rows.append(dict(win=k,lake=meta[k]["lake"],ground=nm,ha=n*0.01,phA=(A&msk).sum()*0.01,phB=(B&msk).sum()*0.01,new=(newB&msk).sum()*0.01,
                         shareA=(A&msk).sum()/max(n,1),shareB=(B&msk).sum()/max(n,1),newrate=(newB&msk&~A).sum()/max((msk&~A).sum(),1),
                         yearly=[round(float((ph[i]&msk).sum()/max(n,1)),4) for i in range(9)]))
    for nm,msk in [("exposed",exposed),("stable",stable)]:
        cand=msk&~A
        for lo,hi in [(0,50),(50,100),(100,200),(200,500),(500,1e9)]:
            mm=cand&(dA>lo)&(dA<=hi)
            dist_rows.append(dict(win=k,ground=nm,band=f"{lo}-{hi}",n=mm.sum(),new=(newB&mm).sum()))
T=pd.DataFrame(rows); T.to_csv(os.path.join(C,"exposure_table.csv"),index=False)
pd.set_option("display.width",250)
print(T.drop(columns="yearly").round(4).to_string())
Dd=pd.DataFrame(dist_rows); Dg=Dd.groupby(["ground","band"])[["n","new"]].sum(); Dg["rate"]=Dg.new/Dg.n; print(Dg)
Dd.to_csv(os.path.join(C,"distance_table.csv"),index=False)

# ── cell 42 · run_s20t973ne8m4jyknkec3f4h4ye · succeeded ────────────────────────────────────────────
import os, json, time, numpy as np, pandas as pd, rasterio
from rasterio.windows import Window
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.environ["CS_WORKDIR"],".cache"); EU=os.path.join(C,"emb_us")
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tiff", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
ca=os.path.expanduser("~/.ccr/ca-bundle.crt")
if os.path.exists(ca): os.environ["CURL_CA_BUNDLE"]=ca
ixus=pd.read_csv(os.path.join(C,"aef_index_us.csv"))
blocks=[tuple(b) for b in json.load(open(os.path.join(C,"us_blocks.json")))][:12]
def read_win(x0,y1,n,year):
    x1=x0+n*10; y0=y1-n*10; out=np.full((64,n,n),-128,np.int8)
    s=ixus[(ixus.year==year)&(ixus.utm_west<x1)&(ixus.utm_east>x0)&(ixus.utm_south<y1)&(ixus.utm_north>y0)]
    for _,f in s.iterrows():
        url="/vsicurl/https://s3.us-west-2.amazonaws.com/"+f.path.replace("s3://","")
        ox0=max(x0,f.utm_west); ox1=min(x1,f.utm_east); oy0=max(y0,f.utm_south); oy1=min(y1,f.utm_north)
        c0=int((ox0-f.utm_west)//10); r0=int((oy0-f.utm_south)//10); w=int((ox1-ox0)//10); h=int((oy1-oy0)//10)
        if w<=0 or h<=0: continue
        with rasterio.open(url) as dd: a=dd.read(window=Window(c0,r0,w,h))[:,::-1,:]
        out[:,int((y1-oy1)//10):int((y1-oy1)//10)+h,int((ox0-x0)//10):int((ox0-x0)//10)+w]=a
    return out
def job(arg):
    (bx,by),yr=arg; p=os.path.join(EU,f"u{bx}_{by}_{yr}.npy")
    if os.path.exists(p): return "skip"
    for k in range(3):
        try: a=read_win(bx*10240,(by+1)*10240,1024,yr); np.save(p+".tmp.npy",a); os.replace(p+".tmp.npy",p); return p
        except Exception as e: err=e; time.sleep(5)
    return "ERR "+str(err)
with ThreadPoolExecutor(6) as ex: res=list(ex.map(job,[(b,y) for b in blocks for y in range(2020,2026)]))
print(sum(r.endswith(".npy") for r in res), [r for r in res if r.startswith("ERR")][:3])

# ── cell 43 · run_9gfrrxacn5nr4rydg4jz6b0x9x · succeeded ────────────────────────────────────────────
from scipy.stats import spearmanr, mannwhitneyu
L=pd.read_parquet(os.path.join(C,"ontario_inat_test.parquet"))
L=L[L.src.isin(["phrag","wetplant","otherplant"])]
cells=[]
for k in WINS:
    P=np.load(os.path.join(O,f"phrag2_{k}.npy")); zone=np.load(os.path.join(O,f"zone_{k}.npy"))
    ph=((P>=140)&(P!=255)).mean(0)  # fraction of years mapped
    Lk=L[L.win==k]
    for ci in range(10):
        for cj in range(10):
            z=zone[ci*100:(ci+1)*100,cj*100:(cj+1)*100]
            if z.sum()<500: continue
            frac=(ph[ci*100:(ci+1)*100,cj*100:(cj+1)*100]*z).sum()/z.sum()
            o=Lk[(Lk.r//100==ci)&(Lk.c//100==cj)]
            cells.append(dict(win=k,ci=ci,cj=cj,zone_ha=z.sum()*0.01,mapped=frac,nobs=len(o),nphr=(o.src=="phrag").sum()))
CE=pd.DataFrame(cells); CE.to_csv(os.path.join(C,"cell_check.csv"),index=False)
s=CE[CE.nobs>=20]
print(len(CE),len(s)); print("spearman mapped vs phrag share", spearmanr(s.mapped, s.nphr/s.nobs))
a=s[s.nphr>0].mapped; b=s[s.nphr==0].mapped
print("cells with phrag sightings: median mapped %",round(a.median()*100,2),"n",len(a),"| without:",round(b.median()*100,2),"n",len(b), mannwhitneyu(a,b))
from sklearn.metrics import roc_auc_score
print("cell AUC", round(roc_auc_score(s.nphr>0, s.mapped),3))

# ── cell 44 · run_gc03rqzxth1a0z45fks9dcabg8 · succeeded ────────────────────────────────────────────
import os, glob, json, numpy as np, pandas as pd
C=os.environ["CS_WORKDIR"]+"/.cache"
print(os.getcwd())
print(sorted(os.listdir(C))[:80])
print(len(glob.glob(C+"/emb_us/*_202*.npy")))
print(pd.read_csv(C+"/exposure_table.csv").head(15).to_string())
print(pd.read_csv(C+"/distance_table.csv").to_string())
print(pd.read_csv(C+"/us_fullblock_validation.csv").to_string()[:2000])

# ── cell 45 · run_d6frqzpj4mtvnkm3fsgb89v9mr · succeeded ────────────────────────────────────────────
d=pd.read_csv(C+"/distance_table.csv"); print(d.columns.tolist())
cc=pd.read_csv(C+"/cell_check.csv"); print(cc.columns.tolist(), len(cc))
z=np.load(C+"/s2/LPB_2020.npz"); print(z.files, {k:z[k].shape for k in z.files})
print(os.listdir(C+"/maps")[:40])
ex=pd.read_csv(C+"/exposure_table.csv"); print(ex[['win','ground','ha','phA','phB','new','newrate']].to_string())

# ── cell 46 · run_qp86f7qgtk6n3dyn4vyv9qxka9 · succeeded ────────────────────────────────────────────
d['bandlab']=d.band.map({'0-50':'0–50','50-100':'50–100','100-200':'100–200','200-500':'200–500'}).fillna('>500')
pool=d.groupby(['ground','bandlab'],sort=False)[['n','new']].sum(); pool['rate']=pool.new/pool.n
print(pool)
try:
    from statsmodels.stats.contingency_tables import StratifiedTable
    tabs=[]
    for (w,b),g in d.groupby(['win','band']):
        e=g[g.ground=='exposed'].iloc[0]; s=g[g.ground=='stable'].iloc[0]
        t=np.array([[e.new,e.n-e.new],[s.new,s.n-s.new]],float)
        if t[:,0].sum()>0 and e.n>0: tabs.append(t+0.5)
    st=StratifiedTable(tabs); print("MH OR",st.oddsratio_pooled, st.oddsratio_pooled_confint(), "p",st.test_null_odds().pvalue, len(tabs))
except Exception as ex_: print("no statsmodels", ex_)

# ── cell 47 · run_vr15q67c8sw46rf3y1q1rw56sn · succeeded ────────────────────────────────────────────
rows=[]
for w,g in d.groupby('win',sort=False):
    e=g[g.ground=='exposed'].set_index('band'); s=g[g.ground=='stable'].set_index('band')
    rs=(s.new/s.n.replace(0,np.nan)).fillna(0)
    exp_=(e.n*rs).sum(); obs=e.new.sum()
    rows.append(dict(win=w,exp_px=int(e.n.sum()),obs=int(obs),expected=round(exp_,1),ratio=obs/exp_ if exp_>0 else np.nan))
oe=pd.DataFrame(rows); print(oe.to_string())
tot=oe[oe.expected>0]; print("pooled O/E",tot.obs.sum()/tot.expected.sum(), "windows ratio<1:",(tot.ratio<1).sum(),"of",len(tot))
oe.to_csv(C+"/obs_expected.csv",index=False)

# ── cell 48 · run_ty90c9aj4htzrxnxb4n4zes14j · succeeded ────────────────────────────────────────────
from scipy.ndimage import distance_transform_edt
W=json.load(open(C+"/windows.json"))
risk=[]
for w in W:
    P=np.load(C+f"/maps/phrag2_{w}.npy"); Wt=np.load(C+f"/maps/water_{w}.npy"); Z=np.load(C+f"/maps/zone_{w}.npy").astype(bool)
    ph=(P>=140)&(P!=255)
    B=ph[6:9].sum(0)>=2
    land=Z&(Wt[6:9].sum(0)==0)
    dist=distance_transform_edt(~B)*10
    r50=land&~B&(dist<=50); r100=land&~B&(dist>50)&(dist<=100)
    risk.append(dict(win=w,lake=W[w]['lake'],stands_ha=B.sum()/100,watch0_50_ha=r50.sum()/100,watch50_100_ha=r100.sum()/100))
risk=pd.DataFrame(risk); print(risk.round(1).to_string()); risk.to_csv(C+"/watch_zone.csv",index=False)
print(risk[['stands_ha','watch0_50_ha','watch50_100_ha']].sum())

# ── cell 49 · run_amy0b7e2rx82s6e1fd68hn2d1c · succeeded ────────────────────────────────────────────
import os
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt, matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap
apply_figure_style(sizes=(9,8,7))
os.makedirs("figs",exist_ok=True)
def rgb(z,bands=('B11','B08','B04')):
    a=np.dstack([z[b].astype(float) for b in bands])
    lo,hi=np.nanpercentile(a,2,axis=(0,1)),np.nanpercentile(a,98,axis=(0,1))
    return np.clip((a-lo)/(hi-lo),0,1)
z20=np.load(C+"/s2/LPB_2020.npz"); z25=np.load(C+"/s2/LPB_2025.npz")
print(str(z20['date']),str(z25['date']))
w='LPB'
P=np.load(C+f"/maps/phrag2_{w}.npy"); Wt=np.load(C+f"/maps/water_{w}.npy"); Z=np.load(C+f"/maps/zone_{w}.npy").astype(bool)
ph=(P>=140)&(P!=255); A=ph[0:3].sum(0)>=2; B=ph[6:9].sum(0)>=2
high=Wt[2]|Wt[3]; exposed=Z&high.astype(bool)&(Wt[6:9].sum(0)==0)
cls=np.zeros(P.shape[1:],np.uint8)
cls[Wt[8]==1]=1; cls[exposed]=2; cls[A&B]=3; cls[B&~A]=4; cls[A&~B]=5
cmap=ListedColormap(['#f2f0eb','#c9dceb','#e8b04a','#4d4d4d','#c0392b','#9ab0c4'])
fig,ax=plt.subplots(1,3,figsize=(7.2,2.75))
ext=[0,10.24,0,10.24]
ax[0].imshow(rgb(z20),extent=ext); ax[0].set_title("Sentinel-2, 23 Sep 2020")
ax[1].imshow(rgb(z25),extent=ext); ax[1].set_title("Sentinel-2, 3 Aug 2025")
ax[2].imshow(cls,cmap=cmap,vmin=0,vmax=5,interpolation='nearest',extent=ext); ax[2].set_title("Our map")
for i,a in enumerate(ax):
    a.set_xticks([]); a.set_yticks([]); set_frame(a,"boxed"); panel_letter(a,"abc"[i],dx=-0.04)
ax[0].plot([0.5,2.5],[0.5,0.5],color='w',lw=2); ax[0].text(1.5,0.8,"2 km",color='w',ha='center',fontsize=7)
labs=["water (2025)","exposed lakebed","Phragmites both periods","new Phragmites 2023–25","Phragmites lost"]
hs=[mpatches.Patch(color=cmap(i),label=l) for i,l in zip([1,2,3,4,5],labs)]
fig.legend(handles=hs,loc='lower center',ncol=5,fontsize=7,bbox_to_anchor=(0.5,-0.02),handlelength=1)
fig.subplots_adjust(bottom=0.12,wspace=0.06)
# Shows: Long Point Bay, Lake Erie: two Sentinel-2 false-colour images (2020, 2025) and a class map of exposed lakebed and Phragmites change.
# Methods:
# 1. Sentinel-2 L2A scenes (SWIR, near-infrared, red as RGB) clipped to the 10.24 km Long Point Bay window, 2-98% stretch.
# 2. Water each year from a logistic model on AlphaEarth embeddings trained on JRC surface-water occurrence.
# 3. Exposed lakebed = coastal-zone pixels that were water in 2019 or 2020 and land in all of 2023-2025.
# 4. Phragmites = gradient-boosting probability >= 0.7 in at least 2 of 3 years (2017-19 vs 2023-25).
fig.savefig("figs/fig1_longpoint.png",dpi=300)
check_figure(fig,"figs/fig1_longpoint.png",final_width_in=7.2,min_pt=7); plt.close(fig)
print({l:(cls==i+1).sum()/100 for i,l in enumerate(["water"]+labs[1:])})

# ── cell 50 · run_4mgxgv6h5nk595jp43z5xjxjvf · succeeded ────────────────────────────────────────────
r=exposed.sum(1); c=exposed.sum(0)
print(np.where(r>0)[0][[0,-1]], np.where(c>0)[0][[0,-1]])
for r0 in range(0,1024,128):
    print(r0,[int(exposed[r0:r0+128,c0:c0+128].sum()) for c0 in range(0,1024,128)])

# ── cell 51 · run_n2qqjjrjmevaec489z2qj0v4vr · succeeded ────────────────────────────────────────────
print([k for k in ['models2','full2','fold','G2','blocks','deq','SAMP','area_test'] if k in globals()])
ub=json.load(open(C+"/us_blocks.json")); print(type(ub), len(ub), ub[:2] if isinstance(ub,list) else list(ub)[:2])
print(sorted(glob.glob(C+"/emb_us/*_2025.npy"))[:12])

# ── cell 52 · run_ysknk8nc2c8kf741zm5zmcr238 · succeeded ────────────────────────────────────────────
print(type(fold), np.shape(fold), fold if np.size(fold)<40 else fold[:40]); print(type(models2), len(models2)); print(np.unique(G2)[:40])
a=np.load(C+"/emb_us/u36_459_2017.npy"); print(a.shape,a.dtype); l=np.load(C+"/emb_us/u36_459_lab.npy"); print(l.shape,np.unique(l))

# ── cell 53 · run_9vf1c6vv4ct6j11fcdgkprgn12 · succeeded ────────────────────────────────────────────
print(X2.shape, list(models2.keys()), type(models2[0]))
import inspect
try: print(inspect.getsource(area_test)[:1500])
except Exception as e: print(e)

# ── cell 54 · run_dnqkxnj77s5n2zas9k5kdnt04g · succeeded ────────────────────────────────────────────
from sklearn.metrics import roc_auc_score
g12=[os.path.basename(f)[1:-9] for f in sorted(glob.glob(C+"/emb_us/*_2025.npy"))]
YRS=list(range(2017,2026)); out=[]
for g in g12:
    idx,lv=SAMP[g]
    for yr in YRS:
        a=np.load(C+f"/emb_us/u{g}_{yr}.npy",mmap_mode="r").reshape(64,-1)
        X_=np.asarray(a[:,idx]); ok=(X_!=-128).all(0)
        pr=models2[fold[g]].predict_proba(deq(X_[:,ok]).T)[:,1]; l_=lv[ok]
        up=(l_>=1)&(l_<=12)
        out.append(dict(block=g,year=yr,n_up=up.sum(),fp_up=(pr[up]>0.7).sum(),n_ph=(l_==18).sum(),ph_kept=(pr[l_==18]>0.7).sum(),pred=(pr>0.7).sum(),n=ok.sum()))
D=pd.DataFrame(out); S=D.groupby('year')[['n_up','fp_up','n_ph','ph_kept','pred','n']].sum()
S['upland_FPR_%']=100*S.fp_up/S.n_up; S['2017stands_still_%']=100*S.ph_kept/S.n_ph; S['pred_share_%']=100*S.pred/S.n
print(S.round(2).to_string()); S.to_csv(C+"/us_drift.csv"); D.to_csv(C+"/us_drift_blocks.csv",index=False)

# ── cell 55 · run_vzs4mqgxxmfrwcp49sa7vmzn0m · succeeded ────────────────────────────────────────────
res=[]
for g in g12:
    idx,lv=SAMP[g]; prs=[]
    for yr in YRS:
        a=np.load(C+f"/emb_us/u{g}_{yr}.npy",mmap_mode="r").reshape(64,-1)
        X_=np.asarray(a[:,idx]).astype(np.int16); bad=(X_==-128).any(0); X_[:,bad]=0
        p=models2[fold[g]].predict_proba(deq(X_.astype(np.int8)).T)[:,1]; p[bad]=np.nan; prs.append(p)
    Pm=np.array(prs)>0.7
    A_=Pm[0:3].sum(0)>=2; B_=Pm[6:9].sum(0)>=2
    up=(lv>=1)&(lv<=12); st=lv==18
    res.append(dict(block=g,n_up=up.sum(),fpA=(A_&up).sum(),fpB=(B_&up).sum(),n_st=st.sum(),stA=(A_&st).sum(),stB=(B_&st).sum()))
R=pd.DataFrame(res); s=R.sum(numeric_only=True)
print("upland FP majority 2017-19 %.2f%%, 2023-25 %.2f%%"%(100*s.fpA/s.n_up,100*s.fpB/s.n_up))
print("2017 stands mapped majority 2017-19 %.1f%%, 2023-25 %.1f%%"%(100*s.stA/s.n_st,100*s.stB/s.n_st))
R.to_csv(C+"/us_drift_majority.csv",index=False)
Dv,Sv=area_test(models2,years=(2017,2018,2019)); print(Sv.round(3)); Sv.to_csv(C+"/us_validation_model2.csv")

# ── cell 56 · run_rg4z9v2yf87w1893egw6wbkxfj · succeeded ────────────────────────────────────────────
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
look={}
for q in ["Tulbure Johnston Auger 2007 Rapid invasion of a Great Lakes coastal wetland by non-native Phragmites australis",
          "Wilcox 2003 Long-term changes in Long Point Lake Erie wetland Phragmites",
          "Bourgeau-Chavez 2013 Development of a bi-national Great Lakes coastal wetland and land use map",
          "Bourgeau-Chavez 2015 Remote Sensing Mapping invasive Phragmites australis in the coastal Great Lakes with ALOS PALSAR",
          "Rupasinghe Chow-Fraser 2019 Identification of most spectrally distinguishable phenological stage invasive Phragmites",
          "Gronewold Rood 2019 Recent water level changes across Earth's largest lake system",
          "Mal Narine 2004 The biology of Canadian weeds Phragmites australis",
          "Brown 2025 AlphaEarth Foundations embedding field model"]:
    try: look[q]=crossref_lookup(q)
    except Exception as e: look[q]=str(e)
    print(q[:40],"->",look[q] if isinstance(look[q],str) else (look[q] or {}).get('doi'), (look[q] or {}).get('title') if isinstance(look[q],dict) else "", (look[q] or {}).get('year') if isinstance(look[q],dict) else "")

# ── cell 57 · run_tf9n541yv0ns9s518gfdd3nb1q · succeeded ────────────────────────────────────────────
exec(_helper.read_text()) if '_helper' in globals() else None
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
dois=["10.1073/pnas.032477999","10.1007/s13157-010-0054-6","10.3394/0380-1330(2007)33[269:rioagl]2.0.co;2","10.1016/s0380-1330(03)70469-9",
"10.2112/SI55-19.1","10.1016/j.jglr.2012.11.001","10.3390/rs70708655","10.5066/P9OX21T6","10.5066/P1IGYAMW","10.1017/inp.2021.2",
"10.1093/aobpla/plu001","10.1007/s11273-019-09675-2","10.1038/nature20584","10.1016/j.jglr.2018.10.012","10.1890/07-2153.1",
"10.1093/biosci/biab093","10.1016/j.rse.2014.02.015","10.4141/p01-172"]
v=verify_dois(dois,full=True)
for d_ in dois:
    r=v[d_]; print(d_, r.get('ok'), r.get('year'), (r.get('authors') or [''])[0] if r.get('authors') else '', '|', (r.get('title') or '')[:90], '|', r.get('journal'), r.get('volume'), r.get('page'), 'RETR' if r.get('retracted') else '', r.get('other_notices') or '', r.get('error') or '')
print(arxiv_papers(ids=["2507.22291"])['papers'][0]['title'] if arxiv_papers(ids=["2507.22291"])['papers'] else 'none')

# ── cell 58 · run_5931m30e3p45a65cxwhar0bmc2 · succeeded ────────────────────────────────────────────
L=pd.read_csv(C+"/lake_levels_monthly.csv"); print(L.head(), L.columns.tolist(), L.shape)
print(cc.head()); print(Dv.head())

# ── cell 59 · run_dv6gqwmxf58q8fbmh38v5erecg · succeeded ────────────────────────────────────────────
apply_figure_style(sizes=(9,8,7))
# ---------- Fig 1 (cropped to north shore of Long Point Bay) ----------
r0,r1,c0,c1=0,360,192,832
ext=[0,(c1-c0)/100,0,(r1-r0)/100]
fig,ax=plt.subplots(1,3,figsize=(7.2,1.95))
ax[0].imshow(rgb(z20)[r0:r1,c0:c1],extent=ext); ax[0].set_title("2020 (Sentinel-2)",pad=3)
ax[1].imshow(rgb(z25)[r0:r1,c0:c1],extent=ext); ax[1].set_title("2025 (Sentinel-2)",pad=3)
ax[2].imshow(cls[r0:r1,c0:c1],cmap=cmap,vmin=0,vmax=5,interpolation='nearest',extent=ext); ax[2].set_title("Our map, 2017–19 vs 2023–25",pad=3)
for i,a in enumerate(ax):
    a.set_xticks([]); a.set_yticks([]); set_frame(a,"boxed"); panel_letter(a,"abc"[i],dx=-0.06,dy=1.04)
ax[0].plot([0.3,1.3],[0.3,0.3],color='w',lw=2); ax[0].text(0.8,0.45,"1 km",color='w',ha='center',fontsize=7)
fig.legend(handles=hs,loc='lower center',ncol=5,fontsize=7,bbox_to_anchor=(0.5,-0.06),handlelength=1,columnspacing=1)
fig.subplots_adjust(bottom=0.1,wspace=0.05)
# Shows: Long Point Bay north shore, Lake Erie: Sentinel-2 false colour in 2020 and 2025 and a class map; exposed lakebed lines the shore, new Phragmites sits beside old stands.
# Methods:
# 1. Sentinel-2 L2A scenes (SWIR, near-infrared, red as RGB), 2-98% stretch, cropped to 6.4 x 3.6 km of the Long Point Bay window.
# 2. Water each year from a logistic model on AlphaEarth embeddings trained on JRC surface-water occurrence.
# 3. Exposed lakebed = coastal-zone pixels that were water in 2019 or 2020 and land in all of 2023-2025.
# 4. Phragmites = gradient-boosting probability >= 0.7 in at least 2 of 3 years (2017-19 vs 2023-25).
fig.savefig("figs/fig1_longpoint.png",dpi=300)
check_figure(fig,"figs/fig1_longpoint.png",final_width_in=7.2,min_pt=7,pictures=False); plt.close(fig)

# ---------- Fig 2 lake levels ----------
L['t']=L.year+(L.month-0.5)/12
fig,ax=plt.subplots(figsize=(3.5,2.5))
cols={'Erie':'#1f77b4','Huron':'#2ca02c','St. Clair':'#9467bd','Ontario':'#d62728'}
dash={'Erie':'-','Huron':'--','St. Clair':':','Ontario':'-.'}
xs,ys,labs_=[],[],[]
for lk in ['Huron','St. Clair','Erie','Ontario']:
    g=L[(L.lake==lk)&(L.year>=2015)].sort_values('t'); base=L[(L.lake==lk)&(L.year.between(2000,2026))].level.mean()
    ax.plot(g.t,g.level-base,color=cols[lk],ls=dash[lk],lw=1.2); xs.append(g.t.values); ys.append((g.level-base).values); labs_.append(lk)
ax.axhline(0,color='#9a9a9a',lw=0.6)
ax.axvspan(2019,2021,color='#dddddd',alpha=0.5,lw=0); ax.text(2020,0.95,"record\nhighs",ha='center',va='top',fontsize=7,color='#555')
ax.axvspan(2023,2026,color='#f4e1b5',alpha=0.5,lw=0); ax.text(2024.5,0.95,"we look for\nnew stands",ha='center',va='top',fontsize=7,color='#555')
end_of_line_labels(ax,xs,ys,labs_,colors=[cols[k] for k in labs_])
ax.set_xlim(2015,2027.5); ax.set_ylim(-0.75,1.0); ax.set_xticks([2015,2017,2019,2021,2023,2025])
ax.set_ylabel("Level vs 2000–2026 mean (m)"); ax.set_title("Lakes peaked in 2019–20, then fell")
# Shows: Monthly lake levels 2015-2026 for Huron, St. Clair, Erie, Ontario as departures from each lake's 2000-2026 mean; all peak 2019-20 and drop by 2025.
# Methods:
# 1. NOAA CO-OPS monthly mean water levels (IGLD 1985) at one gauge per lake, 2000 to Nov 2026.
# 2. Each lake's level minus its own 2000-2026 mean so the four lakes share one axis.
# 3. Grey band marks the 2019-2020 high-water years; tan band the 2023-2025 years used to find new stands.
fig.savefig("figs/fig2_levels.png",dpi=300)
check_figure(fig,"figs/fig2_levels.png",final_width_in=3.5,min_pt=7,pictures=False); plt.close(fig)

# ── cell 60 · run_0wvqpkjbsagqgjrtep46t5p357 · failed — kept as far as the statement that failed in the chat, since later cells may use what it set before that; a re-run prints its error and goes on ──
try:
    labs=["water (2025)","newly dry shore","Phragmites both periods","new Phragmites 2023–25","Phragmites lost"]
    hs=[mpatches.Patch(color=cmap(i),label=l) for i,l in zip([1,2,3,4,5],labs)]
    fig,ax=plt.subplots(1,3,figsize=(7.2,1.95))
    ax[0].imshow(rgb(z20)[r0:r1,c0:c1],extent=ext); ax[0].set_title("2020 (Sentinel-2)",pad=3)
    ax[1].imshow(rgb(z25)[r0:r1,c0:c1],extent=ext); ax[1].set_title("2025 (Sentinel-2)",pad=3)
    ax[2].imshow(cls[r0:r1,c0:c1],cmap=cmap,vmin=0,vmax=5,interpolation='nearest',extent=ext); ax[2].set_title("Our map, 2017–19 vs 2023–25",pad=3)
    for i,a in enumerate(ax):
        a.set_xticks([]); a.set_yticks([]); set_frame(a,"boxed"); panel_letter(a,"abc"[i],dx=-0.06,dy=1.04)
    ax[0].plot([0.3,1.3],[0.3,0.3],color='w',lw=2); ax[0].text(0.8,0.45,"1 km",color='w',ha='center',fontsize=7)
    fig.legend(handles=hs,loc='lower center',ncol=5,fontsize=7,bbox_to_anchor=(0.5,-0.06),handlelength=1,columnspacing=1)
    fig.subplots_adjust(bottom=0.1,wspace=0.05)
    # Shows: Long Point Bay north shore, Lake Erie: Sentinel-2 false colour in 2020 and 2025 and a class map; newly dry shore lines the bay, new Phragmites sits beside old stands.
    # Methods:
    # 1. Sentinel-2 L2A scenes (SWIR, near-infrared, red as RGB), 2-98% stretch, cropped to 6.4 x 3.6 km of the Long Point Bay window.
    # 2. Water each year from a logistic model on AlphaEarth embeddings trained on JRC surface-water occurrence.
    # 3. Newly dry shore = coastal-zone pixels that were water in 2019 or 2020 and land in all of 2023-2025.
    # 4. Phragmites = gradient-boosting probability >= 0.7 in at least 2 of 3 years (2017-19 vs 2023-25).
    # Changed: legend calls exposed lakebed "newly dry shore".
    fig.savefig("figs/fig1_longpoint.png",dpi=300)
    check_figure(fig,"figs/fig1_longpoint.png",final_width_in=7.2,min_pt=7,pictures=False); plt.close(fig)

    An=L[L.year.between(2010,2026)].groupby(['lake','year']).level.mean().reset_index()
except Exception:
    __import__("builtins").print("cell 60 failed; going on:", __import__("builtins").ascii(__import__("sys").exc_info()[1]))

# ── cell 61 · run_1sz38hbnr1zer2vbj82rpq1n82 · succeeded ────────────────────────────────────────────
An=L[L.year.between(2010,2026)].groupby(['lake','year'])['level'].mean().reset_index()
fig,ax=plt.subplots(figsize=(3.5,2.5))
mk={'Erie':'o','Huron':'s','St. Clair':'^','Ontario':'D'}
for lk in ['Huron','St. Clair','Erie','Ontario']:
    g=An[An.lake==lk]; base=g[g.year==2020]['level'].values[0]
    ax.plot(g.year,g['level']-base,color=cols[lk],marker=mk[lk],ms=3,lw=1.1,label=lk)
ax.axvspan(2018.5,2020.5,color='#dddddd',alpha=0.6,lw=0)
ax.axvspan(2022.5,2025.5,color='#f4e1b5',alpha=0.6,lw=0)
ax.text(2019.5,-1.3,"high",ha='center',fontsize=7,color='#555',va='bottom'); ax.text(2024,-1.3,"new stands\ncounted",ha='center',fontsize=7,color='#555',va='bottom')
ax.set_ylim(-1.35,0.25); ax.set_xticks([2010,2014,2018,2022,2026]); ax.margins(x=0.03)
ax.set_ylabel("Annual mean level vs 2020 (m)"); ax.set_title("All four lakes fell after 2020")
ax.legend(loc='lower left',fontsize=7,ncol=2,bbox_to_anchor=(0,0.12))
# Shows: Annual mean level 2010-2026 for Huron, St. Clair, Erie, Ontario relative to 2020; all four are lower in 2025 than in 2020.
# Methods:
# 1. NOAA CO-OPS monthly mean water levels (IGLD 1985) at one gauge per lake; 2026 is January to November.
# 2. Annual mean of the monthly values, minus each lake's 2020 annual mean.
# 3. Grey band = 2019-2020 high-water years; tan band = 2023-2025 years used to count new stands.
fig.savefig("figs/fig2_levels.png",dpi=300)
check_figure(fig,"figs/fig2_levels.png",final_width_in=3.5,min_pt=7,pictures=False); plt.close(fig)
print(An[An.year.isin([2019,2020,2025,2026])].pivot(index='lake',columns='year',values='level').round(3))

# ── cell 62 · run_vyhsw6nhcvbk6bq3ttgd09ec8n · succeeded ────────────────────────────────────────────
fig,ax=plt.subplots(figsize=(3.5,2.5))
for lk in ['Huron','St. Clair','Erie','Ontario']:
    g=An[(An.lake==lk)&(An.year>=2015)]; base=An[(An.lake==lk)&(An.year==2020)]['level'].values[0]
    ax.plot(g.year,g['level']-base,color=cols[lk],marker=mk[lk],ms=3,lw=1.1,label=lk)
ax.axvspan(2018.5,2020.5,color='#dddddd',alpha=0.6,lw=0)
ax.axvspan(2022.5,2025.5,color='#f4e1b5',alpha=0.6,lw=0)
ax.text(2019.5,-1.12,"high",ha='center',fontsize=7,color='#555',va='bottom'); ax.text(2024,-1.12,"new stands\ncounted",ha='center',fontsize=7,color='#555',va='bottom')
ax.set_ylim(-1.15,0.3); ax.set_xticks([2015,2017,2019,2021,2023,2025]); ax.margins(x=0.04)
ax.set_ylabel("Annual mean level vs 2020 (m)"); ax.set_title("Lake levels fell after the 2019–20 highs")
ax.legend(loc='upper left',fontsize=7,ncol=2)
# Shows: Annual mean level 2015-2026 for Huron, St. Clair, Erie, Ontario relative to 2020; by 2025 Huron is 1.03 m, St. Clair 0.79 m, Erie 0.65 m and Ontario 0.32 m below 2020.
# Methods:
# 1. NOAA CO-OPS monthly mean water levels (IGLD 1985) at one gauge per lake; 2026 is January to November.
# 2. Annual mean of the monthly values, minus each lake's 2020 annual mean.
# 3. Grey band = 2019-2020 high-water years; tan band = 2023-2025 years used to count new stands.
# Changed: starts in 2015, legend moved, title reworded.
fig.savefig("figs/fig2_levels.png",dpi=300)
check_figure(fig,"figs/fig2_levels.png",final_width_in=3.5,min_pt=7,pictures=False); plt.close(fig)

# ── cell 63 · run_wzkmb0n08q4qgsj94fhbwpmgvw · succeeded ────────────────────────────────────────────
fig,ax=plt.subplots(figsize=(3.5,2.5))
for lk in ['Huron','St. Clair','Erie','Ontario']:
    g=An[(An.lake==lk)&(An.year>=2015)]; base=An[(An.lake==lk)&(An.year==2020)]['level'].values[0]
    ax.plot(g.year,g['level']-base,color=cols[lk],marker=mk[lk],ms=3,lw=1.1,label=lk)
ax.axvspan(2018.5,2020.5,color='#dddddd',alpha=0.6,lw=0)
ax.axvspan(2022.5,2025.5,color='#f4e1b5',alpha=0.6,lw=0)
ax.text(2019.5,-1.12,"high",ha='center',fontsize=7,color='#555',va='bottom'); ax.text(2024,0.27,"new stands\ncounted",ha='center',fontsize=7,color='#555',va='top')
ax.set_ylim(-1.15,0.3); ax.set_xticks([2015,2017,2019,2021,2023,2025]); ax.margins(x=0.04)
ax.set_ylabel("Annual mean level vs 2020 (m)"); ax.set_title("Lake levels fell after the 2019–20 highs")
ax.legend(loc='lower left',fontsize=7,ncol=2,bbox_to_anchor=(0,0.0))
# Shows: Annual mean level 2015-2026 for Huron, St. Clair, Erie, Ontario relative to 2020; by 2025 Huron is 1.03 m, St. Clair 0.79 m, Erie 0.65 m and Ontario 0.32 m below 2020.
# Methods:
# 1. NOAA CO-OPS monthly mean water levels (IGLD 1985) at one gauge per lake; 2026 is January to November.
# 2. Annual mean of the monthly values, minus each lake's 2020 annual mean.
# 3. Grey band = 2019-2020 high-water years; tan band = 2023-2025 years used to count new stands.
# Changed: legend and band label moved off the data.
fig.savefig("figs/fig2_levels.png",dpi=300)
check_figure(fig,"figs/fig2_levels.png",final_width_in=3.5,min_pt=7,pictures=False); plt.close(fig)

# ── cell 64 · run_b4za252qpc8qepwjhd8pbvzh8s · succeeded ────────────────────────────────────────────
fig,ax=plt.subplots(figsize=(3.5,2.5))
for lk in ['Huron','St. Clair','Erie','Ontario']:
    g=An[(An.lake==lk)&(An.year>=2015)]; base=An[(An.lake==lk)&(An.year==2020)]['level'].values[0]
    ax.plot(g.year,g['level']-base,color=cols[lk],marker=mk[lk],ms=3,lw=1.1,label=lk)
ax.axvspan(2018.5,2020.5,color='#dddddd',alpha=0.6,lw=0)
ax.axvspan(2022.5,2025.5,color='#f4e1b5',alpha=0.6,lw=0)
ax.text(2024,0.27,"new stands\ncounted",ha='center',fontsize=7,color='#555',va='top')
ax.set_ylim(-1.15,0.3); ax.set_xticks([2015,2017,2019,2021,2023,2025]); ax.margins(x=0.04)
ax.set_ylabel("Annual mean level vs 2020 (m)"); ax.set_title("Lake levels fell after the 2019–20 highs")
ax.legend(loc='lower left',fontsize=7,ncol=2)
# Shows: Annual mean level 2015-2026 for Huron, St. Clair, Erie, Ontario relative to 2020; by 2025 Huron is 1.03 m, St. Clair 0.79 m, Erie 0.65 m and Ontario 0.32 m below 2020.
# Methods:
# 1. NOAA CO-OPS monthly mean water levels (IGLD 1985) at one gauge per lake; 2026 is January to November.
# 2. Annual mean of the monthly values, minus each lake's 2020 annual mean.
# 3. Grey band = 2019-2020 high-water years; tan band = 2023-2025 years used to count new stands.
# Changed: removed the "high" label that touched a line.
fig.savefig("figs/fig2_levels.png",dpi=300)
check_figure(fig,"figs/fig2_levels.png",final_width_in=3.5,min_pt=7,pictures=False); plt.close(fig)

# ---------- Fig 3 validation ----------
from scipy.stats import mannwhitneyu, spearmanr
c20=cc[cc.nobs>=20].copy(); c20['has']=c20.nphr>0
print(len(c20), spearmanr(c20.mapped, c20.nphr/c20.nobs), c20.groupby('has').mapped.median()*100)
d17=Dv[Dv.year==2017]
fig,ax=plt.subplots(1,4,figsize=(7.2,2.3))
a=ax[0]; a.scatter(d17.mapped/100,d17.pred/100,s=10,color='#2b6c9e',zorder=3)
m=max(d17.mapped.max(),d17.pred.max())/100*1.05; a.plot([0,m],[0,m],color='#9a9a9a',lw=0.8,ls='--'); a.text(m*0.55,m*0.4,"1:1",color='#6b6b6b',fontsize=7)
a.set_xlabel("USGS-mapped (ha)"); a.set_ylabel("Our model (ha)"); a.set_title("Held-out US blocks, 2017",fontsize=9)
yrs=S.index.values
a=ax[1]; a.plot(yrs,S['upland_FPR_%'],marker='o',ms=3,color='#c0392b'); a.set_ylim(0,1.8); a.set_xticks([2017,2020,2023]); a.set_ylabel("False alarms on farms,\nforest, towns (%)"); a.set_title("False alarms",fontsize=9)
a.annotate("2023",xy=(2023,S.loc[2023,'upland_FPR_%']),xytext=(2019.2,1.5),fontsize=7,arrowprops=dict(arrowstyle='-',lw=0.6,color='#6b6b6b'))
a=ax[2]; a.plot(yrs,S['2017stands_still_%'],marker='s',ms=3,color='#4d4d4d'); a.set_ylim(0,100); a.set_xticks([2017,2020,2023]); a.set_ylabel("2017 stands still\ndetected (%)"); a.set_title("Old stands found",fontsize=9)
a=ax[3]
for k,(h,lab) in enumerate([(False,"none"),(True,"≥1")]):
    v_=c20[c20.has==h].mapped*100; x_=k+np.random.default_rng(1).uniform(-0.15,0.15,len(v_))
    a.scatter(x_,np.clip(v_,0.005,None),s=5,alpha=0.5,color=['#9ab0c4','#c0392b'][k]); a.plot([k-0.25,k+0.25],[max(v_.median(),0.005)]*2,color='k',lw=2)
a.set_yscale('log'); a.set_xticks([0,1]); a.set_xticklabels(["none","≥1"]); a.set_xlim(-0.6,1.6)
a.set_yticks([0.01,0.1,1,10]); a.set_yticklabels(["≤0.01","0.1","1","10"])
a.set_xlabel("Phragmites sightings"); a.set_ylabel("Cell mapped as Phragmites (%)"); a.set_title("Ontario 1 km cells",fontsize=9)
for i,a_ in enumerate(ax): panel_letter(a_,"abcd"[i],dx=-0.42 if i else -0.36)
fig.subplots_adjust(wspace=0.75)
# Shows: Validation: (a) predicted vs USGS-mapped Phragmites in 30 held-out US blocks, (b) yearly false alarms on upland, (c) yearly share of 2017 stands detected, (d) Ontario cells with vs without iNaturalist Phragmites sightings.
# Methods:
# 1. (a) 2017+2018 gradient-boosting model, each block predicted by the fold that never saw it; pixels with p >= 0.7 counted (sampled pixels, 0.01 ha each).
# 2. (b, c) Same model on 12 held-out US blocks for each year 2017-2025, scored on pixels the 2017 USGS map calls upland (b) or Phragmites (c).
# 3. (d) 1 km cells in the 12 Ontario windows with >= 20 research-grade plant sightings; points are cells, bar = median; values below 0.01% drawn at 0.01%.
fig.savefig("figs/fig3_validation.png",dpi=300)
check_figure(fig,"figs/fig3_validation.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 65 · run_wdwrr7smfrk9g5dc5bkh0cej3j · succeeded ────────────────────────────────────────────
fig,ax=plt.subplots(1,4,figsize=(7.2,2.4))
a=ax[0]; a.scatter(d17.mapped/100,d17.pred/100,s=10,color='#2b6c9e',zorder=3)
a.plot([0,m],[0,m],color='#9a9a9a',lw=0.8,ls='--'); a.text(m*0.6,m*0.42,"1:1",color='#6b6b6b',fontsize=7)
a.set_xlabel("USGS-mapped (ha)"); a.set_ylabel("Our model (ha)"); a.set_title("US blocks, 2017")
a=ax[1]; a.plot(yrs,S['upland_FPR_%'],marker='o',ms=3,color='#c0392b'); a.set_ylim(0,1.8); a.set_xticks([2017,2020,2023]); a.set_ylabel("Upland called\nPhragmites (%)"); a.set_title("False alarms")
a.annotate("2023",xy=(2023,S.loc[2023,'upland_FPR_%']),xytext=(2019.2,1.5),fontsize=7,arrowprops=dict(arrowstyle='-',lw=0.6,color='#6b6b6b'))
a=ax[2]; a.plot(yrs,S['2017stands_still_%'],marker='s',ms=3,color='#4d4d4d'); a.set_ylim(0,100); a.set_xticks([2017,2020,2023]); a.set_ylabel("2017 stands\ndetected (%)"); a.set_title("Old stands")
a=ax[3]
for k,h in enumerate([False,True]):
    v_=c20[c20.has==h].mapped*100; x_=k+np.random.default_rng(1).uniform(-0.15,0.15,len(v_))
    a.scatter(x_,np.clip(v_,0.005,None),s=5,alpha=0.5,color=['#9ab0c4','#c0392b'][k]); a.plot([k-0.25,k+0.25],[max(v_.median(),0.005)]*2,color='k',lw=2)
a.set_yscale('log'); a.set_xticks([0,1]); a.set_xticklabels(["none","≥1"]); a.set_xlim(-0.6,1.6)
a.set_yticks([0.01,0.1,1,10]); a.set_yticklabels(["≤0.01","0.1","1","10"])
a.set_xlabel("Phragmites sightings"); a.set_ylabel("Mapped Phragmites (%)"); a.set_title("Ontario cells")
for i,a_ in enumerate(ax): panel_letter(a_,"abcd"[i],dx=-0.45,dy=1.04)
fig.subplots_adjust(wspace=0.85)
# Shows: Validation: (a) predicted vs USGS-mapped Phragmites in 30 held-out US blocks, (b) yearly upland false alarms peak in 2023 at 1.53%, (c) share of 2017 stands detected falls from 82% to 45% by 2025, (d) Ontario cells with sightings have median 0.51% mapped vs 0.04%.
# Methods:
# 1. (a) 2017+2018 gradient-boosting model, each block predicted by the fold that never saw it; pixels with p >= 0.7 counted (sampled pixels, 0.01 ha each).
# 2. (b, c) Same model on 12 held-out US blocks for each year 2017-2025, scored on pixels the 2017 USGS map calls upland (b) or Phragmites (c).
# 3. (d) 1 km cells in the 12 Ontario windows with >= 20 research-grade plant sightings; points are cells, bar = median; values below 0.01% drawn at 0.01%.
# Changed: shorter titles and labels, wider spacing.
fig.savefig("figs/fig3_validation.png",dpi=300)
check_figure(fig,"figs/fig3_validation.png",final_width_in=7.2,min_pt=7,pictures=False); plt.close(fig)

# ── cell 66 · run_xdxdw6w05tzm4bh2f7ykx4xk8k · succeeded ────────────────────────────────────────────
names={'LPB':'Long Point Bay','RON':'Rondeau Bay','PEL':'Point Pelee','STC':'St. Clair marshes','PIN':'Pinery–Grand Bend','PEN':'Penetanguishene','WAS':'Wasaga Beach','HAM':'Hamilton Harbour','TOR':'Toronto','OSH':'Oshawa–Whitby','PRE':"Presqu'ile",'KIN':'Kingston'}
oe2=oe.copy(); oe2['name']=oe2.win.map(names); oe2=oe2.iloc[::-1].reset_index(drop=True)
fig,ax=plt.subplots(1,2,figsize=(7.2,3.0),gridspec_kw=dict(width_ratios=[1.1,1]))
a=ax[0]
for i,r in oe2.iterrows():
    solid=r.expected>=10
    a.plot([0,r.ratio],[i,i],color='#bbbbbb',lw=1,zorder=1)
    a.scatter(r.ratio,i,s=22,color='#c0392b' if solid else 'white',edgecolor='#c0392b',zorder=3,lw=1)
    a.text(1.08,i,f"{r.obs:.0f} / {r.expected:.0f}",va='center',fontsize=7,color='#444')
a.axvline(1,color='#6b6b6b',ls='--',lw=0.8); a.text(1.0,len(oe2)-0.2,"as expected",fontsize=7,ha='center',color='#555',va='bottom')
a.set_yticks(range(len(oe2))); a.set_yticklabels(oe2.name); a.set_xlim(-0.03,1.3); a.set_ylim(-0.6,len(oe2)+0.4)
a.set_xticks([0,0.25,0.5,0.75,1]); a.set_xlabel("New Phragmites on newly dry shore,\nobserved ÷ expected")
a.set_title("Fewer new stands than expected everywhere",loc='left')
a.text(1.08,-1.35,"obs / exp (px)",fontsize=7,color='#444',clip_on=False)
a=ax[1]
bl=['0–50','50–100','100–200','200–500','>500']; xb=np.arange(5)
for gnd,colr,mrk,lab in [('stable','#4d4d4d','s','shore dry all 9 years'),('exposed','#e0a030','o','newly dry shore')]:
    rr=[pool.loc[(gnd,b),'rate']*100 for b in bl]
    a.plot(xb,rr,marker=mrk,color=colr,lw=1.3,ms=4,label=lab)
a.set_yscale('log'); a.set_xticks(xb); a.set_xticklabels(bl); a.set_xlabel("Distance from 2017–19 stands (m)")
a.set_yticks([0.1,1,10]); a.set_yticklabels(["0.1","1","10"]); a.set_ylim(0.03,40)
a.set_ylabel("Became Phragmites by 2023–25 (%)"); a.set_title("New stands appear next to old ones",loc='left')
a.legend(loc='upper right',fontsize=7)
panel_letter(ax[0],"a",dx=-0.55,dy=1.03); panel_letter(ax[1],"b",dx=-0.2,dy=1.03)
fig.subplots_adjust(wspace=0.45,bottom=0.2)
# Shows: (a) observed / expected new Phragmites on newly dry shore for 12 Ontario windows, all below 1 (pooled 0.31); (b) share of pixels that became Phragmites vs distance to old stands, newly dry vs always-dry shore, falling from 22.9% at 0-50 m to 0.06% past 500 m on dry shore.
# Methods:
# 1. Phragmites = model probability >= 0.7 in at least 2 of 3 years; new = present 2023-25 but not 2017-19.
# 2. Newly dry shore = water in 2019 or 2020, land in all of 2023-2025; comparison = coastal-zone land never water in 2017-2025.
# 3. Distance from each pixel to the nearest 2017-19 stand, binned into five bands.
# 4. (a) Expected = newly dry pixels in each band x that window's dry-shore rate in that band, summed; open circles = fewer than 10 expected pixels.
# 5. (b) Pixels pooled across the 12 windows; log scale.
fig.savefig("figs/fig4_result.png",dpi=300)
check_figure(fig,"figs/fig4_result.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 67 · run_bb6e5x7ars8ak2bndr6rxcp8h1 · succeeded ────────────────────────────────────────────
fig,ax=plt.subplots(1,2,figsize=(7.2,3.0),gridspec_kw=dict(width_ratios=[1.1,1]))
a=ax[0]
for i,r in oe2.iterrows():
    solid=r.expected>=10
    a.plot([0,r.ratio],[i,i],color='#bbbbbb',lw=1,zorder=1)
    a.scatter(r.ratio,i,s=22,color='#c0392b' if solid else 'white',edgecolor='#c0392b',zorder=3,lw=1)
    a.text(1.08,i,f"{r.obs:.0f} / {r.expected:.0f}",va='center',fontsize=7,color='#444')
a.text(1.08,len(oe2)-0.3,"obs / exp",fontsize=7,color='#444',va='bottom')
a.axvline(1,color='#6b6b6b',ls='--',lw=0.8)
a.set_yticks(range(len(oe2))); a.set_yticklabels(oe2.name); a.set_xlim(-0.03,1.3); a.set_ylim(-0.6,len(oe2)+0.5)
a.set_xticks([0,0.25,0.5,0.75,1]); a.set_xticklabels(["0","0.25","0.5","0.75","1 (as\nexpected)"])
a.set_xlabel("New Phragmites on newly dry shore, observed ÷ expected")
a.set_title("Below expected in all 12 windows",loc='left')
a=ax[1]
for gnd,colr,mrk,lab in [('stable','#4d4d4d','s','shore dry all 9 years'),('exposed','#e0a030','o','newly dry shore')]:
    rr=[pool.loc[(gnd,b),'rate']*100 for b in bl]
    a.plot(xb,rr,marker=mrk,color=colr,lw=1.3,ms=4,label=lab)
a.set_yscale('log'); a.set_xticks(xb); a.set_xticklabels(bl); a.set_xlabel("Distance from 2017–19 stands (m)")
a.set_yticks([0.1,1,10]); a.set_yticklabels(["0.1","1","10"]); a.set_ylim(0.03,40)
a.set_ylabel("Became Phragmites (%)"); a.set_title("New stands appear next to old ones",loc='left')
a.legend(loc='upper right',fontsize=7)
panel_letter(ax[0],"a",dx=-0.55,dy=1.03); panel_letter(ax[1],"b",dx=-0.24,dy=1.03)
fig.subplots_adjust(wspace=0.42,bottom=0.22)
# Shows: (a) observed / expected new Phragmites on newly dry shore for 12 Ontario windows, all below 1 (pooled 0.31); (b) share of pixels that became Phragmites vs distance to old stands, newly dry vs always-dry shore, falling from 22.9% at 0-50 m to 0.06% past 500 m on dry shore.
# Methods:
# 1. Phragmites = model probability >= 0.7 in at least 2 of 3 years; new = present 2023-25 but not 2017-19.
# 2. Newly dry shore = water in 2019 or 2020, land in all of 2023-2025; comparison = coastal-zone land never water in 2017-2025.
# 3. Distance from each pixel to the nearest 2017-19 stand, binned into five bands.
# 4. (a) Expected = newly dry pixels in each band x that window's dry-shore rate in that band, summed; open circles = fewer than 10 expected pixels.
# 5. (b) Pixels pooled across the 12 windows; log scale.
# Changed: label positions, shorter titles.
fig.savefig("figs/fig4_result.png",dpi=300)
check_figure(fig,"figs/fig4_result.png",final_width_in=7.2,min_pt=7,pictures=False); plt.close(fig)

# ── cell 68 · run_tpmezb8q3cp79681bfeshfty0j · succeeded ────────────────────────────────────────────
fig,ax=plt.subplots(1,2,figsize=(7.2,3.0),gridspec_kw=dict(width_ratios=[1.1,1]))
a=ax[0]
for i,r in oe2.iterrows():
    solid=r.expected>=10
    a.plot([0,r.ratio],[i,i],color='#bbbbbb',lw=1,zorder=1)
    a.scatter(r.ratio,i,s=22,color='#c0392b' if solid else 'white',edgecolor='#c0392b',zorder=3,lw=1)
    a.text(1.08,i,f"{r.obs:.0f} / {r.expected:.0f}",va='center',fontsize=7,color='#444')
a.text(1.08,len(oe2)-0.3,"obs / exp",fontsize=7,color='#444',va='bottom')
a.axvline(1,color='#6b6b6b',ls='--',lw=0.8)
a.set_yticks(range(len(oe2))); a.set_yticklabels(oe2.name); a.set_xlim(-0.03,1.3); a.set_ylim(-0.6,len(oe2)+0.5)
a.set_xticks([0,0.25,0.5,0.75,1]); a.set_xticklabels(["0","0.25","0.5","0.75","1 (as\nexpected)"])
a.set_xlabel("New Phragmites on newly dry shore, observed ÷ expected")
a.set_title("Below expected in every window",loc='left')
a=ax[1]
for gnd,colr,mrk,lab in [('stable','#4d4d4d','s','shore dry all 9 years'),('exposed','#e0a030','o','newly dry shore')]:
    rr=[pool.loc[(gnd,b),'rate']*100 for b in bl]
    a.plot(xb,rr,marker=mrk,color=colr,lw=1.3,ms=4,label=lab)
a.set_yscale('log'); a.set_xticks(xb); a.set_xticklabels(bl); a.set_xlabel("Distance from 2017–19 stands (m)")
a.set_yticks([0.1,1,10]); a.set_yticklabels(["0.1","1","10"]); a.set_ylim(0.03,40)
a.set_ylabel("Became Phragmites (%)"); a.set_title("New stands appear next to old ones",loc='left')
a.legend(loc='upper right',fontsize=7)
panel_letter(ax[0],"a",dx=-0.55,dy=1.03); panel_letter(ax[1],"b",dx=-0.24,dy=1.03)
fig.subplots_adjust(wspace=0.42,bottom=0.22)
# Shows: (a) observed / expected new Phragmites on newly dry shore for 12 Ontario windows, all below 1 (pooled 0.31); (b) share of pixels that became Phragmites vs distance to old stands, newly dry vs always-dry shore, falling from 22.9% at 0-50 m to 0.06% past 500 m on dry shore.
# Methods:
# 1. Phragmites = model probability >= 0.7 in at least 2 of 3 years; new = present 2023-25 but not 2017-19.
# 2. Newly dry shore = water in 2019 or 2020, land in all of 2023-2025; comparison = coastal-zone land never water in 2017-2025.
# 3. Distance from each pixel to the nearest 2017-19 stand, binned into five bands.
# 4. (a) Expected = newly dry pixels in each band x that window's dry-shore rate in that band, summed; open circles = fewer than 10 expected pixels.
# 5. (b) Pixels pooled across the 12 windows; log scale.
# Changed: panel a title.
fig.savefig("figs/fig4_result.png",dpi=300)
check_figure(fig,"figs/fig4_result.png",final_width_in=7.2,min_pt=7,pictures=False); plt.close(fig)

# ── cell 69 · run_yfmsa9gj3ce53kg3cenf29sv0b · succeeded ────────────────────────────────────────────
from scipy.stats import binomtest
rows=[]
for w in W:
    P=np.load(C+f"/maps/phrag2_{w}.npy"); ph=(P>=140)&(P!=255)
    A=ph[0:3].sum(0)>=2; B=ph[6:9].sum(0)>=2
    rows.append(dict(win=w,A_ha=A.sum()/100,B_ha=B.sum()/100,zone_ha=(P[0]!=255).sum()/100))
T=pd.DataFrame(rows).merge(ex[ex.ground=='exposed'][['win','ha']].rename(columns={'ha':'newdry_ha'}),on='win').merge(risk[['win','watch0_50_ha','watch50_100_ha']],on='win').merge(oe[['win','obs','expected','ratio']],on='win')
print(T.round(2).to_string()); print(T[['A_ha','B_ha','zone_ha','newdry_ha','watch0_50_ha']].sum())
T.to_csv("window_summary.csv",index=False)
print(binomtest(0,7,0.5).pvalue, binomtest(0,12,0.5).pvalue)

# ── cell 70 · run_vrsps5hbx7wrmc97917vjkqfw3 · succeeded ────────────────────────────────────────────
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
dois=["10.1073/pnas.032477999","10.1007/s13157-010-0054-6","10.3394/0380-1330(2007)33[269:rioagl]2.0.co;2","10.1016/s0380-1330(03)70469-9",
"10.2112/SI55-19.1","10.1016/j.jglr.2012.11.001","10.3390/rs70708655","10.1017/inp.2021.2",
"10.1093/aobpla/plu001","10.1007/s11273-019-09675-2","10.1038/nature20584","10.1016/j.jglr.2018.10.012","10.1890/07-2153.1",
"10.1093/biosci/biab093","10.1016/j.rse.2014.02.015","10.4141/p01-172"]
v=verify_dois(dois,full=True)
for d_ in dois: print(d_, (v[d_].get('author_names') or [])[:6], v[d_].get('issue'))
p=arxiv_papers(ids=["2507.22291"])['papers'][0]; print(p['authors'][:8], p['published'])

# ── cell 71 · run_87v8qyh53ymzmz33j24efah15b · succeeded ────────────────────────────────────────────
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
v=verify_dois(["10.1017/inp.2021.2","10.1093/aobpla/plu001","10.2112/SI55-19.1"])
for k,r in v.items(): print(k, " ".join((r.get('title') or '').split()), '|', r.get('subtitle'))

