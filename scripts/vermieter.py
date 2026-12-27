#!/usr/bin/env python3
"""Anlage-V-Rechner. Aufruf: vermieter.py eingabe.json | --beispiel"""
import datetime, json, math, sys
import ferienwohnung as fewo
from ferienwohnung import anteilig

PFLICHT = ("gesetze-im-internet.de","esth.bundesfinanzministerium.de",
           "www.bundesfinanzministerium.de","bundesfinanzhof.de")

def rechtsstand_fehlt(d):
    r = d.get("rechtsstand") or {}
    try: alter = (datetime.date.today()-datetime.date.fromisoformat(r["geprueft_am"])).days
    except (KeyError, TypeError, ValueError): return ["rechtsstand.geprueft_am (siehe references/rechtsstand.md)"]
    if not 0 <= alter <= 14: return ["rechtsstand älter als 14 Tage: neu prüfen"]
    hosts = [u.split("//")[-1].split("/")[0] for u in r.get("quellen",[])]
    return [f"rechtsstand.quellen: {p}" for p in PFLICHT
            if not any(h in (p, "www."+p) for h in hosts)]

TARIF = {  # Jahr: GFB, Ende2, a2, Ende3, a3, b3, c3, ab4, ab5, Soli-Freigrenze
 2025: (12096,17443,932.30,68480,176.64,2397,1015.13,10911.92,19246.67,19950),
 2026: (12348,17799,914.51,69878,173.10,2397,1034.87,11135.63,19470.38,20350)}

def grundtarif(x, j):
    g,e2,a2,e3,a3,b3,c3,d4,d5,_ = TARIF[j]
    x = math.floor(max(x,0))
    if x <= g: s = 0
    elif x <= e2: y=(x-g)/1e4; s=(a2*y+1400)*y
    elif x <= e3: z=(x-e2)/1e4; s=(a3*z+b3)*z+c3
    elif x <= 277825: s=0.42*x-d4
    else: s=0.45*x-d5
    return math.floor(s)

def steuer(zve, j, split, kist):
    n = 2 if split else 1
    est = n*grundtarif(math.floor(max(zve,0))/n, j)
    fg = TARIF[j][9]*n
    soli = min(est*0.055, (est-fg)*0.119) if est > fg else 0
    return est + soli + est*kist

def afa(g):
    if not g: return 0.0
    satz = g.get("afa_satz") or (0.03 if g["baujahr"] > 2022 else 0.025 if g["baujahr"] < 1925 else 0.02)
    return round(g["ak_gebaeude"]*satz*g.get("monate",12)/12, 2)

EIN = {"kaltmiete":15,"andere_raeume":18,"angehoerige":19,"umlagen":20,"umlagen_nachzahlung":21,
       "angehoerige_umlagen":22,"angehoerige_nachzahlung":23,
       "fruehere_jahre_kaution":25,"garagen":26,"sonstige":29}
WK = {"sonder_afa_7b":38,"erhoehte_afa_7h_7i":41,"bewegliche_afa":45,"schuldzinsen":48,"geldbeschaffung":51,"renten":54,
      "umgelegt":75,"nicht_umgelegt":78,"sonstige":82}
ALT = {"2021":63,"2022":66,"2023":69,"2024":72}

def offene(d):
    """Fehlende Werte sammeln, damit nachgefragt statt 0 angenommen wird."""
    f=[k for k in ("jahr","zve_ohne_vermietung","splitting","kirchensteuer","objekte") if d.get(k) is None]
    for o in d.get("objekte") or []:
        n=o.get("name","?")
        for k in ("einnahmen","werbungskosten","gebaeude","erhaltung","erhaltung_vorjahre","miete_prozent_ortsueblich","fahrt_km"):
            if o.get(k) is None: f.append(f"{n}: {k}")
        nur = (o.get("ferienwohnung") or {}).get("nur_vermietung")
        for teil,erlaubt in (("einnahmen",EIN),("werbungskosten",WK),("erhaltung_vorjahre",ALT),("nur_vermietung",WK)):
            for k,v in ((nur if teil=="nur_vermietung" else o.get(teil)) or {}).items():
                if k not in erlaubt: sys.exit(f"{n}: unbekannter Posten {teil}.{k}")
                if v is None: f.append(f"{n}: {teil}.{k}")
        in_frist=False
        for i,e in enumerate(o.get("erhaltung") or [],1):
            noetig=["betrag","in_3_jahren_nach_kauf"]
            if e.get("in_3_jahren_nach_kauf"): in_frist=True; noetig.append("betrag_netto")
            f += [f"{n}: erhaltung[{i}].{k}" for k in noetig if e.get(k) is None]
        g=o.get("gebaeude")
        if g is not None:
            noetig=["ak_gebaeude","baujahr","monate"]+(["fruehere_instandsetzung_netto"] if in_frist else [])
            f += [f"{n}: gebaeude.{k}" for k in noetig if g.get(k) is None]
        f += [f"{n}: ferienwohnung{k}" for k in fewo.offene(o.get("ferienwohnung"), d.get("jahr"))]
        if 50 <= (o.get("miete_prozent_ortsueblich") or 0) < 66 and o.get("prognose_positiv") is None:
            f.append(f"{n}: prognose_positiv")
    return f

def anlage_v(o, raten):
    """Zeilen des Vordrucks 2025; Werbungskosten voll, Zeile 85 = 32 minus 83; Kürzung nur in Zeile 87, die rechnet das Finanzamt."""
    z={}
    def add(nr,v):
        if v: z[nr]=round(z.get(nr,0)+v,2)
    for k,v in o["einnahmen"].items(): add(EIN[k],v)
    add(35,afa(o["gebaeude"]))
    for k,v in o["werbungskosten"].items(): add(WK[k],v)
    add(82,0.30*o.get("fahrt_km",0))
    for e,n in zip(o["erhaltung"],raten):
        if n==1: add(56 if e.get("anteilig") else 55,e["betrag"])
        else: add(57,e.get("gesamt",e["betrag"])); add(60,e["betrag"]/n)
    for j,v in o.get("erhaltung_vorjahre",{}).items(): add(ALT[j],v)
    ein=sum(v for k,v in z.items() if k<33)
    wk=sum(v for k,v in z.items() if k>=33 and k!=57)
    quote=objekt(o,raten)["abzugsquote"]
    if quote<1: z[87]=round((1-quote)*100,2)
    z[32]=round(ein,2); z[83]=round(wk,2); z[85]=round(ein-wk,2)
    return {str(k):z[k] for k in sorted(z)}

def objekt(o, raten):
    ein = sum(o.get("einnahmen",{}).values())
    a = afa(o.get("gebaeude"))
    wk = sum(o.get("werbungskosten",{}).values()) + 0.30*o.get("fahrt_km",0)
    erh = sum(e["betrag"]/n for e,n in zip(o.get("erhaltung",[]), raten))
    o = dict(o, _alt=sum((o.get("erhaltung_vorjahre") or {}).values()))
    summe = a + wk + erh + o.get("_alt",0)
    p = o.get("miete_prozent_ortsueblich",100)
    quote = 1.0 if p >= 66 or (p >= 50 and o.get("prognose_positiv")) else p/100
    return dict(name=o["name"], einnahmen=ein, afa=a, sonstige_wk=wk, erhaltung=erh,
                abzugsquote=quote, ueberschuss=round(ein - summe*quote, 2))

def lauf(d, plan):
    """Steuer je Jahr 1..5; Annahme: alle Werte außer Erhaltung bleiben gleich, AfA ab Jahr 2 für 12 Monate."""
    jahre = []
    for k in range(5):
        v = 0
        for o, raten in zip(d["objekte"], plan):
            oo = dict(o); es = o.get("erhaltung",[])
            oo["erhaltung"] = [dict(e, betrag=e["betrag"] if k < n else 0) for e,n in zip(es,raten)]
            if k: oo["gebaeude"] = dict(o["gebaeude"], monate=12)
            v += objekt(oo, raten)["ueberschuss"]
        jahre.append(steuer(d["zve_ohne_vermietung"]+v, d["jahr"], d.get("splitting",False), d.get("kirchensteuer",0)))
    return jahre

def check15(o):
    g = o.get("gebaeude") or {}
    s = sum(e["betrag_netto"] for e in o.get("erhaltung",[]) if e.get("in_3_jahren_nach_kauf"))
    s += g.get("fruehere_instandsetzung_netto",0)
    if not s: return None
    grenze = 0.15*g["ak_gebaeude"]
    return dict(objekt=o["name"], summe_netto=s, grenze=round(grenze,2), ueberschritten=s > grenze)

def rechne(d):
    f=rechtsstand_fehlt(d)+offene(d)
    if f: return dict(status="OFFEN, bitte nachfragen", fehlt=f)
    if d["jahr"] not in TARIF: sys.exit("Tarif für dieses Jahr fehlt, erst ergänzen (§ 32a EStG).")
    for o in d["objekte"]: fewo.pruefe(o)
    ohne_absicht = [o["name"] for o in d["objekte"] if o["ferienwohnung"] and o["ferienwohnung"].get("prognose_positiv") is False
                    and fewo.prognose_noetig(o["ferienwohnung"], d["jahr"])]
    if ohne_absicht: return dict(status="Liebhaberei: ohne positive Prognose weder Einnahmen noch Kosten ansetzen; Objekt nach Prüfung herausnehmen", objekte=ohne_absicht)
    pruef = [c for c in map(check15, d["objekte"]) if c]
    gesperrt = {c["objekt"] for c in pruef if c["ueberschritten"]}
    if gesperrt: sys.exit(f"15-%-Grenze überschritten bei {sorted(gesperrt)}: Beträge in ak_gebaeude aufnehmen, nicht als Erhaltung.")
    v_fewo = fewo.zeilen(d["objekte"]) if d["jahr"]==2025 else "Zeilen nur für 2025 hinterlegt"
    d = dict(d, objekte=[anteilig(o) for o in d["objekte"]])
    plan = [[1]*len(o.get("erhaltung",[])) for o in d["objekte"]]
    std = lauf(d, plan)
    best = [r[:] for r in plan]
    for _ in range(3):
        for i,r in enumerate(best):
            for k in range(len(r)):
                def mit(n):
                    t=[x[:] for x in best]; t[i][k]=n; return sum(lauf(d,t))
                best[i][k] = min(range(1,6), key=mit)
    opt = lauf(d, best)
    jahr1 = [objekt(o,r) for o,r in zip(d["objekte"],plan)]
    ohne = steuer(d["zve_ohne_vermietung"], d["jahr"], d.get("splitting",False), d.get("kirchensteuer",0))
    formular = {o["name"]: anlage_v(o,r) for o,r in zip(d["objekte"],best)} if d["jahr"]==2025 else "Zeilen nur für 2025 hinterlegt"
    netto = {o["name"]: objekt(o,r)["ueberschuss"] for o,r in zip(d["objekte"],best)}
    return dict(anlage_v=formular, anlage_v_fewo=v_fewo, ergebnis_nach_kuerzung=netto, anlage_v_variante="optimiert; Wahl nach § 82b vom Nutzer bestätigen lassen", standard_je_objekt=jahr1, pruefung_15_prozent=pruef,
        steuer_ohne_vermietung=round(ohne,2),
        standard_steuer_5_jahre=[round(x,2) for x in std],
        optimiert_verteilungsjahre=best,
        optimiert_steuer_5_jahre=[round(x,2) for x in opt],
        ersparnis_5_jahre=round(sum(std)-sum(opt),2),
        hinweis="Jahre 2-5 mit Tarif und Werten des Startjahres geschätzt; ohne Zinseffekt, Kinderfreibeträge, Verlustrücktrag und Ende befristeter AfA (§ 7b, §§ 7h/7i).")

BEISPIEL = {"jahr":2025,"splitting":True,"kirchensteuer":0.0,"zve_ohne_vermietung":90000,"objekte":[{
 "name":"Wohnung 1","einnahmen":{"kaltmiete":9600,"umlagen":2400},
 "werbungskosten":{"schuldzinsen":3000,"umgelegt":2400,"nicht_umgelegt":100},"fahrt_km":200,
 "gebaeude":{"ak_gebaeude":200000,"baujahr":1975,"monate":12},
 "erhaltung":[{"betrag":25000,"in_3_jahren_nach_kauf":False}],"erhaltung_vorjahre":{},"miete_prozent_ortsueblich":90,"ferienwohnung":False}]}

if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] == "--beispiel": print(json.dumps(BEISPIEL, indent=2))
    else: print(json.dumps(rechne(json.load(open(sys.argv[1], encoding="utf-8-sig"))), indent=2, ensure_ascii=False))
