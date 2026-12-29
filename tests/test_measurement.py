import pytest
from receipt_gen.measurement import pixels_to_mm
def test_mm(): assert pixels_to_mm(203)==pytest.approx(25.4)
def test_bad_dpi():
    with pytest.raises(ValueError): pixels_to_mm(100,0)
