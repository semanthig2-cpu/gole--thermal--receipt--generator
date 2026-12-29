import argparse,json
from pathlib import Path
from .billing import calculate_bill,reconcile
from .renderer import render
from .benchmark import benchmark
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    g=sub.add_parser("generate"); g.add_argument("bill"); g.add_argument("--output",default="output/single")
    b=sub.add_parser("benchmark"); b.add_argument("--bills",default="data/bills"); b.add_argument("--output",default="output")
    b.add_argument("--results",default="results/measurements.csv"); b.add_argument("--compact",action="store_true")
    a=p.parse_args()
    if a.cmd=="generate":
        data=json.loads(Path(a.bill).read_text(encoding="utf-8")); calc=calculate_bill(data)
        err=reconcile(data,calc)
        if err: raise SystemExit(str(err))
        for width in ("58mm","80mm"):
            for mode in ("decimal","gole"):
                out=Path(a.output)/f'{Path(a.bill).stem}_{width}_{mode}.png'
                print(width,mode,render(data,calc,width,mode,out))
    else:
        rows=benchmark(a.bills,a.output,a.results,a.compact); print(f"Created {len(rows)} measurement rows.")
if __name__=="__main__": main()
