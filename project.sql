/* ============================================================
   SECTION 1 — CREATE TABLES WITH PRIMARY & FOREIGN KEYS
   ============================================================ */

CREATE TABLE Book (
    isbn             VARCHAR(16)  PRIMARY KEY,
    title            VARCHAR(256) NOT NULL,
    author           VARCHAR(128) NOT NULL,
    publication_year INT,
    publisher        VARCHAR(128),
    num_owned        INT NOT NULL
);

CREATE TABLE User (
    account_id   VARCHAR(16) PRIMARY KEY,
    name         VARCHAR(64) NOT NULL,
    address      VARCHAR(128),
    phone_number VARCHAR(16),
    email        VARCHAR(64)
);

CREATE TABLE Loan (
    isbn          VARCHAR(16) NOT NULL,
    account_id    VARCHAR(16) NOT NULL,
    checkout_date DATE        NOT NULL,
    due_date      DATE        NOT NULL,
    PRIMARY KEY (isbn, account_id, checkout_date),
    FOREIGN KEY (isbn)      REFERENCES Book(isbn),
    FOREIGN KEY (account_id) REFERENCES User(account_id)
);

CREATE TABLE LoanHistory (
    isbn          VARCHAR(16) NOT NULL,
    account_id    VARCHAR(16) NOT NULL,
    checkout_date DATE        NOT NULL,
    due_date      DATE        NOT NULL,
    return_date   DATE        NOT NULL,
    PRIMARY KEY (isbn, account_id, checkout_date),
    FOREIGN KEY (isbn)      REFERENCES Book(isbn),
    FOREIGN KEY (account_id) REFERENCES User(account_id)
);

CREATE TABLE Waitlist (
    isbn          VARCHAR(16) NOT NULL,
    account_id    VARCHAR(16) NOT NULL,
    place_in_line INT NOT NULL,
    PRIMARY KEY (isbn, account_id),
    FOREIGN KEY (isbn)      REFERENCES Book(isbn),
    FOREIGN KEY (account_id) REFERENCES User(account_id)
);

/* ============================================================
   SECTION 2 — VIEWS
   ============================================================ */

-- 1. OverdueBooks
CREATE VIEW OverdueBooks AS
SELECT
    u.account_id,
    u.name,
    l.isbn,
    l.due_date,
    DATEDIFF(CURRENT_DATE(), l.due_date) AS days_overdue
FROM Loan AS l
JOIN User AS u ON l.account_id = u.account_id
WHERE l.due_date < CURRENT_DATE();

-- 2. NumOfExtensions
CREATE VIEW NumOfExtensions AS
SELECT
    u.account_id,
    u.name,
    COUNT(*) AS num_extended_loans
FROM Loan AS l
JOIN User AS u ON l.account_id = u.account_id
WHERE l.due_date > DATE_ADD(l.checkout_date, INTERVAL 14 DAY)
GROUP BY u.account_id, u.name;

/* ============================================================
   SECTION 3 — TRIGGERS
   ============================================================ */

DELIMITER //

-- 3. UpdateWaitlist
CREATE TRIGGER UpdateWaitlist
AFTER INSERT ON LoanHistory
FOR EACH ROW
BEGIN
    DELETE FROM Waitlist
    WHERE isbn = NEW.isbn
      AND place_in_line = 1;

    UPDATE Waitlist
    SET place_in_line = place_in_line - 1
    WHERE isbn = NEW.isbn;
END //

-- 4. InsertLoanHistory
CREATE TRIGGER InsertLoanHistory
AFTER DELETE ON Loan
FOR EACH ROW
BEGIN
    INSERT INTO LoanHistory (
        isbn,
        account_id,
        checkout_date,
        due_date,
        return_date
    )
    VALUES (
        OLD.isbn,
        OLD.account_id,
        OLD.checkout_date,
        OLD.due_date,
        CURRENT_DATE()
    );
END //

DELIMITER ;

/* ============================================================
   SECTION 4 — SQL QUERIES
   ============================================================ */

-- 6. Soonest due date for all waitlisted books
SELECT
    w.isbn,
    b.title,
    MIN(l.due_date) AS soonest_due_date
FROM Waitlist AS w
JOIN Loan AS l ON w.isbn = l.isbn
JOIN Book AS b ON b.isbn = w.isbn
GROUP BY w.isbn, b.title;

-- 7. Books that have been checked out, are currently checked out, and waitlisted
SELECT
    b.isbn,
    b.title,
    COALESCE(h.total_checked_out, 0)    AS total_checked_out,
    COALESCE(l.currently_checked_out, 0) AS currently_checked_out,
    COALESCE(w.currently_waitlisted, 0)  AS currently_waitlisted
FROM Book AS b
LEFT JOIN (
    SELECT isbn, COUNT(*) AS total_checked_out
    FROM LoanHistory
    GROUP BY isbn
) AS h ON b.isbn = h.isbn
LEFT JOIN (
    SELECT isbn, COUNT(*) AS currently_checked_out
    FROM Loan
    GROUP BY isbn
) AS l ON b.isbn = l.isbn
LEFT JOIN (
    SELECT isbn, COUNT(*) AS currently_waitlisted
    FROM Waitlist
    GROUP BY isbn
) AS w ON b.isbn = w.isbn
WHERE COALESCE(h.total_checked_out,0) > 0
   OR COALESCE(l.currently_checked_out,0) > 0
   OR COALESCE(w.currently_waitlisted,0) > 0;

-- 8. Users who share an address with others
SELECT u.*
FROM User AS u
JOIN (
    SELECT address
    FROM User
    WHERE address IS NOT NULL
    GROUP BY address
    HAVING COUNT(*) > 1
) AS shared ON u.address = shared.address;
