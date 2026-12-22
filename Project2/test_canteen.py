# Stage 7: tests for Project 2
from canteen import *

def check(name, condition):
    print("PASS" if condition else "FAIL", "-", name)

check("item spaces and capitals", clean_item("  Chicken   ROLL ") == "chicken roll")
check("quantity word", clean_qty(" Two ") == 2)
check("negative quantity", clean_qty("-1") == -1)
check("bad quantity", clean_qty("abc") is None)
check("price with Rs.", clean_price("Rs. 120") == 120)
check("blank price", clean_price("  ") == "")
check("bad price", clean_price("free") is None)
check("slash date", clean_date("05/11/2026") == "2026-11-05")
check("dash date", clean_date("2026-11-05") == "2026-11-05")
pl = {"tea": [("2026-11-01", 50), ("2026-11-15", 60)]}
check("price before change", list_price(pl, "tea", "2026-11-14") == 50)
check("price after change", list_price(pl, "tea", "2026-11-15") == 60)
