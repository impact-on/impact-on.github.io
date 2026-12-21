import re,glob,os,csv,sys
ROWS=[];EB=[]
CTRY={'BENIN':'BEN','BURKINA':'BFA','COTE':'CIV','CÔTE':'CIV','GUINEE':'GNB','GUINÉE':'GNB','MALI':'MLI','NIGER':'NER','SENEGAL':'SEN','SÉNÉGAL':'SEN','TOGO':'TGO'}
hdr=re.compile(r"^\s*2\.(\d)\.\s+(?:ÉTAT|ETAT|État|Etat)\s+(?:DU|DE LA|DE|de|du|D')\s*(.+?)\s*$",re.I)
row=re.compile(r"^\s*(\d{2}/\d{2}/\d{4})\s+(\d+)\s*(mois|ans?|jours|semaines)\s+(\d{1,3}(?: \d{3})*(?:,\d+)?)\s+(\d{1,3}(?: \d{3})*(?:,\d+)?)\s+(\d{1,3}(?: \d{3})*(?:,\d+)?)\s+(\d+(?:,\d+)?)\s*%\s+(\d+(?:,\d+)?)\s*%")
eb=re.compile(r"^\s*(Bénin|Benin|Côte d'Ivoire|Cote d'Ivoire|Sénégal|Senegal)\s+(.+?)\s+(XS\d{10}|US[0-9A-Z]{10})\s+(\d+,\d+)\s+([\d ]+)\s+(US Dollar|Euro)\s+(\d+,\d+)\s+(\d{2}/\d{2}/\d{4})")
fl=lambda s:float(s.replace(' ','').replace(',','.'))
for f in sorted(glob.glob('/home/claude/bulletins/txt/*.txt')):
    src=os.path.basename(f)[9:-4];cur=None;n=0
    for l in open(f,encoding='utf-8',errors='replace'):
        m=hdr.match(l)
        if m and '....' not in l and not re.search(r'P\.\s*\d+\s*$',l):
            name=m.group(2).upper().replace("'",' ')
            cur=next((v for k,v in CTRY.items() if k in name),None)
        r=row.match(l)
        if r and cur:
            d,q,u=r.group(1),int(r.group(2)),r.group(3)
            mois=q if u=='mois' else q*12 if u.startswith('an') else round(q/30.4) if u=='jours' else round(q/4.35)
            ROWS.append(dict(pays=cur,date=f"{d[6:]}-{d[3:5]}-{d[:2]}",maturite_mois=mois,maturite_txt=f"{q} {u}",annonce=fl(r.group(4)),soumis=fl(r.group(5)),mobilise=fl(r.group(6)),taux_marginal=fl(r.group(7)),taux_moyen=fl(r.group(8)),bulletin=src));n+=1
        e=eb.match(l)
        if e:
            d=e.group(8);EB.append(dict(pays={'Bénin':'BEN','Benin':'BEN',"Côte d'Ivoire":'CIV',"Cote d'Ivoire":'CIV','Sénégal':'SEN','Senegal':'SEN'}[e.group(1)],titre=e.group(2).strip(),isin=e.group(3),coupon=fl(e.group(4)),devise=e.group(6),rendement=fl(e.group(7)),date=f"{d[6:]}-{d[3:5]}-{d[:2]}",bulletin=src))
    print(src,n,'lignes d\'émission')
# dédoublonnage
seen=set();U=[]
for r in ROWS:
    k=(r['pays'],r['date'],r['maturite_txt'],r['mobilise'],r['taux_moyen'])
    if k not in seen:seen.add(k);U.append(r)
U.sort(key=lambda r:(r['pays'],r['date'],r['maturite_mois']))
with open('/home/claude/bulletins/out/emissions_umoa.csv','w',newline='') as fo:
    w=csv.DictWriter(fo,fieldnames=list(U[0].keys()));w.writeheader();w.writerows(U)
seen=set();E=[]
for r in EB:
    k=(r['isin'],r['date'])
    if k not in seen:seen.add(k);E.append(r)
E.sort(key=lambda r:(r['pays'],r['isin'],r['date']))
with open('/home/claude/bulletins/out/eurobonds_fin_trimestre.csv','w',newline='') as fo:
    w=csv.DictWriter(fo,fieldnames=list(E[0].keys()));w.writeheader();w.writerows(E)
import collections
print(len(U),'émissions uniques');print(collections.Counter(r['pays'] for r in U))
print(len(E),'cotations eurobonds');print(collections.Counter((r['pays'],r['date']) for r in E))
