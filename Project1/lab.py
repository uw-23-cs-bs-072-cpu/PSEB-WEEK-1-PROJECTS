# Project 1: Lab Equipment Lending System (November 2026)
d1, d2, d3 = 0, 7, 2

LIMIT = 2 + (d3 % 3)                  # 4 items
FINE_RATE = 20 + 5 * d2               # Rs. 55
GRACE = 1 + (d1 % 2)                  # 1 day
BLOCK_AT = 200 + 10 * (d1 + d2 + d3)  # Rs. 290
SUNDAYS = {1, 8, 15, 22, 29}

# ---------- Stage 4, 5, 6: classes ----------
class Queue:
    def __init__(self):
        self.data = []                 # oldest request is first

    def add(self, entry):
        self.data.append(entry)

    def best_index(self, code):
        best = None
        for i in range(len(self.data)):
            sid, item, days = self.data[i]
            if item != code or not can_receive(sid, code):
                continue
            # only a strictly better student replaces an earlier one
            if best is None or rank(sid) < rank(self.data[best][0]):
                best = i
        return best

class Stack:
    def __init__(self):
        self.data = []

    def push(self, x):
        self.data.append(x)

    def pop(self):
        if len(self.data) == 0:
            return None
        return self.data.pop()

    def clear(self):
        self.data = []

class Node:
    def __init__(self, text):
        self.text = text
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None

    def add(self, text):
        node = Node(text)
        if self.head is None:
            self.head = node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = node

    def remove_last(self):
        if self.head is None:
            return
        if self.head.next is None:
            self.head = None
            return
        cur = self.head
        while cur.next.next:
            cur = cur.next
        cur.next = None

    def to_list(self):
        result = []
        cur = self.head
        while cur:
            result.append(cur.text)
            cur = cur.next
        return result

# ---------- Stage 1: data ----------
items = {}
students = {}
final_year = set()
history = {}
waiting = Queue()
undo_stack = Stack()

def load_data():
    items.clear()
    students.clear()
    final_year.clear()
    history.clear()
    waiting.data = []
    undo_stack.clear()
    stock = [("Arduino Uno", 3), ("Ultrasonic Sensor", 5), ("Camera", 1),
             ("Raspberry Pi", 2), ("Multimeter", 4), ("Breadboard", 10),
             ("Servo Motor", 6), ("DHT11 Sensor", 4), ("Oscilloscope", 1),
             ("Soldering Iron", 3)]
    for i in range(len(stock)):
        name, qty = stock[i]
        code = "EQ072-" + str(i + 1).zfill(2)
        items[code] = {"name": name, "total": qty, "available": qty, "times": 0}
    names = ["Ali", "Sara", "Usman", "Ayesha", "Bilal", "Hina", "Hamza", "Zara"]
    for i in range(len(names)):
        sid = "S" + str(i + 1)
        students[sid] = {"name": names[i], "fines": 0, "late": 0, "loans": {}}
        history[sid] = LinkedList()
    final_year.update({"S2", "S5", "S8"})

# ---------- helpers ----------
def rank(sid):                         # smaller number = higher priority
    if d3 % 2 == 0:
        if sid in final_year:
            return 0
        return 1
    return students[sid]["late"]

def blocked(sid):
    return students[sid]["fines"] > BLOCK_AT

def can_receive(sid, code):
    loans = students[sid]["loans"]
    return not blocked(sid) and len(loans) < LIMIT and code not in loans

def snapshot():
    item_copy = {}
    for code in items:
        item_copy[code] = dict(items[code])
    student_copy = {}
    for sid in students:
        student_copy[sid] = dict(students[sid])
        student_copy[sid]["loans"] = dict(students[sid]["loans"])
    return item_copy, student_copy

def give(sid, code, day, due):
    students[sid]["loans"][code] = (day, due)
    items[code]["available"] -= 1
    items[code]["times"] += 1
    history[sid].add("Day " + str(day) + ": borrowed " + code + ", due " + str(due))

# ---------- Stage 2: borrow and return ----------
def borrow(sid, codes, day, due):
    if sid not in students:
        return False, "Unknown student"
    if not (1 <= day <= due <= 30):
        return False, "Days must be 1-30 and due day not before borrow day"
    if blocked(sid):
        return False, "Blocked: unpaid fines Rs. " + str(students[sid]["fines"])
    if len(codes) == 0 or len(codes) != len(set(codes)):
        return False, "Enter each item code once"
    loans = students[sid]["loans"]
    if len(loans) + len(codes) > LIMIT:
        return False, "Limit is " + str(LIMIT) + " items"
    for code in codes:                 # check everything before changing anything
        if code not in items:
            return False, "Unknown item " + code
        if code in loans:
            return False, "Student already has " + code
        if items[code]["available"] == 0:
            return False, code + " is not available"
    saved = snapshot()
    for code in codes:
        give(sid, code, day, due)
    undo_stack.push((saved, [sid] * len(codes), []))
    return True, "Borrowed"

# ---------- Stage 3: fines ----------
def late_days(due, day):
    count = 0
    for d in range(due + 1, day + 1):
        if d not in SUNDAYS:
            count += 1
    return count

def fine_for(due, day):
    return max(0, late_days(due, day) - GRACE) * FINE_RATE

def return_items(sid, codes, day):
    if sid not in students:
        return False, "Unknown student"
    if len(codes) == 0 or len(codes) != len(set(codes)):
        return False, "Enter each item code once"
    loans = students[sid]["loans"]
    for code in codes:
        if code not in loans:
            return False, "Student does not have " + code
        if not (loans[code][0] <= day <= 30):
            return False, "Invalid return day"
    saved = snapshot()
    added = []                         # whose history got a new line
    served = []                        # waiting entries that were used
    total = 0
    for code in codes:
        due = loans[code][1]
        fine = fine_for(due, day)
        if late_days(due, day) > 0:
            students[sid]["late"] += 1
        students[sid]["fines"] += fine
        total += fine
        del loans[code]
        items[code]["available"] += 1
        history[sid].add("Day " + str(day) + ": returned " + code + ", fine Rs. " + str(fine))
        added.append(sid)
    message = "Returned. Fine Rs. " + str(total)
    for code in codes:                 # Stage 4: hand on to waiting students
        i = waiting.best_index(code)
        if i is not None:
            entry = waiting.data.pop(i)
            next_sid, item, days = entry
            give(next_sid, code, day, min(30, day + days))
            added.append(next_sid)
            served.append((i, entry))
            message += "\n" + code + " given to " + students[next_sid]["name"]
    undo_stack.push((saved, added, served))
    return True, message

def join_waiting(sid, code, days):
    if sid not in students or code not in items:
        return False, "Unknown student or item"
    if items[code]["available"] > 0:
        return False, "Item is available, borrow it instead"
    if code in students[sid]["loans"]:
        return False, "Student already has this item"
    for entry in waiting.data:
        if entry[0] == sid and entry[1] == code:
            return False, "Already waiting"
    waiting.add((sid, code, days))
    return True, "Added to waiting list"

# ---------- Stage 5: undo ----------
def undo():
    action = undo_stack.pop()
    if action is None:
        return False, "Nothing to undo"
    saved, added, served = action
    items.clear()
    items.update(saved[0])
    students.clear()
    students.update(saved[1])
    for sid in added:
        history[sid].remove_last()
    for k in range(len(served) - 1, -1, -1):
        i, entry = served[k]
        waiting.data.insert(i, entry)
    return True, "Last borrow/return undone"

def pay_fine(sid, amount):
    if sid not in students or not (0 < amount <= students[sid]["fines"]):
        return False, "Invalid student or amount"
    students[sid]["fines"] -= amount
    undo_stack.clear()                 # a payment is final
    return True, "Paid"

# ---------- Stage 7: reports ----------
def top_three():
    remaining = list(items)
    result = []
    while len(result) < 3 and remaining:
        best = remaining[0]
        for code in remaining:
            if items[code]["times"] > items[best]["times"]:
                best = code
        result.append(best)
        remaining.remove(best)
    return result

def sorted_codes():                    # own insertion sort
    result = []
    for code in items:
        i = 0
        while i < len(result) and result[i] < code:
            i += 1
        result.insert(i, code)
    return result

def binary_search(code):
    codes = sorted_codes()
    low, high = 0, len(codes) - 1
    while low <= high:
        mid = (low + high) // 2
        if codes[mid] == code:
            return items[code]
        if codes[mid] < code:
            low = mid + 1
        else:
            high = mid - 1
    return None

# ---------- menu ----------
def ask_number(prompt):
    text = input(prompt).strip()
    while not text.isdecimal():
        text = input("Enter a number: ").strip()
    return int(text)

def ask_id(prompt):
    return input(prompt).strip().upper()

def main():
    load_data()
    while True:
        print("\n1 Items  2 Borrow  3 Return  4 Join waiting list  5 Undo")
        print("6 History  7 Top 3  8 Search item  9 Pay fine  0 Exit")
        choice = input("Choice: ").strip()
        if choice == "1":
            for code in items:
                print(code, items[code]["name"], "available:", items[code]["available"])
        elif choice == "2" or choice == "3":
            sid = ask_id("Student ID (S1-S8): ")
            codes = ask_id("Item codes, separated by spaces: ").split()
            day = ask_number("Today (1-30): ")
            if choice == "2":
                print(borrow(sid, codes, day, ask_number("Due day: "))[1])
            else:
                print(return_items(sid, codes, day)[1])
        elif choice == "4":
            sid = ask_id("Student ID: ")
            code = ask_id("Item code: ")
            print(join_waiting(sid, code, ask_number("Days needed: "))[1])
        elif choice == "5":
            print(undo()[1])
        elif choice == "6":
            sid = ask_id("Student ID: ")
            if sid in students:
                print(students[sid]["name"], "unpaid fines: Rs.", students[sid]["fines"])
                for line in history[sid].to_list():
                    print(" ", line)
            else:
                print("Unknown student")
        elif choice == "7":
            for code in top_three():
                print(code, items[code]["name"], items[code]["times"])
        elif choice == "8":
            found = binary_search(ask_id("Item code: "))
            print(found if found else "Not found")
        elif choice == "9":
            sid = ask_id("Student ID: ")
            print(pay_fine(sid, ask_number("Amount: "))[1])
        elif choice == "0":
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
