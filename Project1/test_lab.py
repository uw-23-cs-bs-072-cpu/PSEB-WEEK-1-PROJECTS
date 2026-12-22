# Stage 8: eight test cases for Project 1
from lab import *

def check(name, condition):
    print("PASS" if condition else "FAIL", "-", name)

A, B, C = "EQ072-01", "EQ072-02", "EQ072-03"

load_data()
ok = borrow("S1", [A], 2, 6)[0]
check("borrow reduces stock", ok and items[A]["available"] == 2)

load_data()
borrow("S1", [C], 2, 6)
ok = borrow("S2", [A, C], 2, 6)[0]
check("request is all-or-nothing", not ok and items[A]["available"] == 3)

load_data()
codes = ["EQ072-01", "EQ072-02", "EQ072-04", "EQ072-05", "EQ072-06"]
check("limit of 4 items", not borrow("S1", codes, 2, 6)[0])

load_data()
borrow("S1", [A, B], 2, 6)
return_items("S1", [A], 5)
check("partial return", list(students["S1"]["loans"]) == [B])

check("fine skips Sunday and grace", fine_for(6, 10) == 110)

load_data()
students["S1"]["fines"] = 290
allowed = borrow("S1", [A], 2, 6)[0]
students["S1"]["fines"] = 291
check("blocked only above Rs. 290", allowed and not borrow("S1", [B], 2, 6)[0])

load_data()
borrow("S1", [C], 2, 6)
join_waiting("S3", C, 3)
join_waiting("S2", C, 3)
return_items("S1", [C], 5)
check("final-year student served first", C in students["S2"]["loans"])

undo()
check("undo restores loan, fine and queue",
      C in students["S1"]["loans"] and C not in students["S2"]["loans"]
      and len(waiting.data) == 2 and students["S1"]["fines"] == 0)
