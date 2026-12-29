from decimal import Decimal
from receipt_gen.billing import calculate_bill,reconcile,money
def test_half_up(): assert money("1.005")==Decimal("1.01")
def test_bill():
    d={"store":{"name":"ABC"},"items":[{"name":"Rice","qty":"2","rate":"60","cgst_rate":"2.5","sgst_rate":"2.5"},{"name":"Sugar","qty":"1","rate":"45","cgst_rate":"2.5","sgst_rate":"2.5"}]}
    c=calculate_bill(d)
    assert c["subtotal"]==Decimal("165.00")
    assert c["grand_total"]==Decimal("173.26")
    assert reconcile(d,c)==[]
