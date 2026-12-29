import json
import csv
from pathlib import Path
from .billing import calculate_bill,reconcile
from .renderer import render
def benchmark(bills_dir,output_dir,csv_path,compact=False):
    rows=[]
    for bp in sorted(Path(bills_dir).glob("*.json")):
        data=json.loads(bp.read_text(encoding="utf-8")); calc=calculate_bill(data)
        errors=reconcile(data,calc)
        if errors: raise ValueError(f"{bp.name}: {errors}")
        for width in ("58mm","80mm"):
            m={}
            for mode in ("decimal","gole"):
                p=Path(output_dir)/mode/width/(bp.stem+".png")
                m[mode]=render(data,calc,width,mode,p,compact)
            dec=m["decimal"]["length_mm"]; gole=m["gole"]["length_mm"]
            rows.append({"bill":bp.stem,"width":width,"run":"compact" if compact else "standard",
                         "decimal_mm":round(dec,3),"gole_mm":round(gole,3),
                         "difference_mm":round(dec-gole,3),
                         "saved_percent":round((dec-gole)/dec*100,3) if dec else 0})
    p=Path(csv_path); p.parent.mkdir(parents=True,exist_ok=True)
    if rows:
        with p.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows
