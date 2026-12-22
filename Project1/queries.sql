CREATE TABLE students (
    student_id   VARCHAR(5) PRIMARY KEY,
    name         VARCHAR(50) NOT NULL,
    final_year   INT NOT NULL,
    unpaid_fines INT NOT NULL DEFAULT 0
);
CREATE TABLE items (
    item_code VARCHAR(10) PRIMARY KEY,
    name      VARCHAR(50) NOT NULL,
    total     INT NOT NULL,
    available INT NOT NULL
);

-- insert
INSERT INTO students VALUES ('S1', 'Ali', 0, 0);
INSERT INTO students VALUES ('S2', 'Sara', 1, 0);
INSERT INTO items VALUES ('EQ072-01', 'Arduino Uno', 3, 3);
INSERT INTO items VALUES ('EQ072-03', 'Camera', 1, 1);

-- select
SELECT * FROM students WHERE final_year = 1;
SELECT item_code, name FROM items WHERE available > 0;

-- update
UPDATE students SET unpaid_fines = 110 WHERE student_id = 'S1';
UPDATE items SET available = available - 1 WHERE item_code = 'EQ072-01';

-- delete
DELETE FROM students WHERE student_id = 'S2';
DELETE FROM items WHERE item_code = 'EQ072-03';
