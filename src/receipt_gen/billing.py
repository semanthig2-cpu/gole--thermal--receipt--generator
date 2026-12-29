from decimal import Decimal, ROUND_HALF_UP
CENT = Decimal("0.01")
def money(x): return Decimal(str(x)).quantize(CENT, rounding=ROUND_HALF_UP)
def calculate_bill(data):
    items=[]; subtotal=Decimal("0.00"); cgst_total=Decimal("0.00"); sgst_total=Decimal("0.00")
    for item in data["items"]:
        qty=Decimal(str(item["qty"])); rate=money(item["rate"])
        taxable=money(qty*rate-money(item.get("discount","0")))
        cgst=money(taxable*Decimal(str(item.get("cgst_rate",data.get("cgst_rate","0"))))/100)
        sgst=money(taxable*Decimal(str(item.get("sgst_rate",data.get("sgst_rate","0"))))/100)
        total=money(taxable+cgst+sgst)
        items.append({**item,"qty_decimal":qty,"rate_decimal":rate,"taxable":taxable,"cgst":cgst,"sgst":sgst,"line_total":total})
        subtotal+=taxable; cgst_total+=cgst; sgst_total+=sgst
    subtotal=money(subtotal); cgst_total=money(cgst_total); sgst_total=money(sgst_total)
    return {"items":items,"subtotal":subtotal,"cgst":cgst_total,"sgst":sgst_total,
            "grand_total":money(subtotal+cgst_total+sgst_total)}
def reconcile(data, result):
    errors=[]
    if len(data["items"]) != len(result["items"]): errors.append("Item count mismatch")
    for i,(a,b) in enumerate(zip(data["items"],result["items"]),1):
        if Decimal(str(a["qty"])) != b["qty_decimal"]: errors.append(f"Item {i} quantity mismatch")
        if money(a["rate"]) != b["rate_decimal"]: errors.append(f"Item {i} rate mismatch")
        if money(b["taxable"]+b["cgst"]+b["sgst"]) != b["line_total"]: errors.append(f"Item {i} total mismatch")
    if money(result["subtotal"]+result["cgst"]+result["sgst"]) != result["grand_total"]: errors.append("Grand total mismatch")
    return errors
