from MARIADB_CREDS import DB_CONFIG
import mariadb
from mariadb import connect
from models.LoanHistory import LoanHistory
from models.Waitlist import Waitlist
from models.Book import Book
from models.Loan import Loan
from models.User import User

UFID = "88717127"
FULLNAME = "Leimer, Patrick"

# Connecting to the database
conn = connect(user=DB_CONFIG["username"], password=DB_CONFIG["password"], host=DB_CONFIG["host"],
               database=DB_CONFIG["database"], port=DB_CONFIG["port"])#, collation='utf8mb4_unicode_ci')

# Disable Auto-Commit
# conn.autocommit = False

cur = conn.cursor()
# What does cursor() do?
# It creates a cursor object that allows you to execute SQL commands and fetch results from the database.
# what is a cursor object? 
# A cursor object is a database object that allows you to execute SQL commands and fetch results from the database.

# -------------------- Helper functions --------------------------
def convert_db_book_to_object(rows: list) -> list[Book]:
    """
    Converts a list of database rows (from fetchall()) to a list of Book objects.
    
    rows - A list of tuples, where each tuple contains (isbn, title, author, publication_year, publisher, num_owned)
    
    returns a list of Book objects
    """
    if rows is None or len(rows) == 0:
        return []

    return [Book(
        isbn=row[0],
        title=row[1],
        author=row[2],
        publication_year=row[3] if row[3] is not None else -1,
        publisher=row[4],
        num_owned=row[5] if row[5] is not None else -1
    ) for row in rows]
    

def convert_db_user_to_object(rows: list) -> list[User]:
    """
    Converts a list of database rows (from fetchall()) to a list of User objects.
    
    rows - A list of tuples, where each tuple contains (account_id, name, address, phone_number, email)
    
    returns a list of User objects
    """
    if rows is None or len(rows) == 0:
        return []
    
    return [User(
        account_id=row[0],
        name=row[1],
        address=row[2],
        phone_number=row[3],
        email=row[4]
    ) for row in rows]


def convert_db_loan_to_object(rows: list) -> list[Loan]:
    """
    Converts a list of database rows (from fetchall()) to a list of Loan objects.
    
    rows - A list of tuples, where each tuple contains (isbn, account_id, checkout_date, due_date)
    
    returns a list of Loan objects
    """
    if rows is None or len(rows) == 0:
        return []
    
    return [Loan(
        isbn=row[0],
        account_id=row[1],
        checkout_date=row[2].isoformat() if row[2] is not None else None,
        due_date=row[3].isoformat() if row[3] is not None else None
    ) for row in rows]


def convert_db_loan_history_to_object(rows: list) -> list[LoanHistory]:
    """
    Converts a list of database rows (from fetchall()) to a list of LoanHistory objects.
    
    rows - A list of tuples, where each tuple contains (isbn, account_id, checkout_date, due_date, return_date)
    
    returns a list of LoanHistory objects
    """
    if rows is None or len(rows) == 0:
        return []
    
    return [LoanHistory(
        isbn=row[0],
        account_id=row[1],
        checkout_date=row[2].isoformat() if row[2] is not None else None,
        due_date=row[3].isoformat() if row[3] is not None else None,
        return_date=row[4].isoformat() if row[4] is not None else None
    ) for row in rows]



def convert_db_waitlist_to_object(rows: list) -> list[Waitlist]:
    """
    Converts a list of database rows (from fetchall()) to a list of Waitlist objects.
    
    rows - A list of tuples, where each tuple contains (isbn, account_id, place_in_line)
    
    returns a list of Waitlist objects
    """
    if rows is None or len(rows) == 0:
        return []
    
    return [Waitlist(
        isbn=row[0],
        account_id=row[1],
        place_in_line=row[2] if row[2] is not None else -1
    ) for row in rows]

# -------------------- Helper functions --------------------------



def add_book(new_book: Book = None):
    """
    new_book - A Book object containing a new book to be inserted into the DB in the Books table.
        new_book and its attributes will never be None.
    """
    try:
        cur.execute(
            "INSERT INTO Book (isbn, title, author, publication_year, publisher, num_owned) VALUES (?, ?, ?, ?, ?, ?)",
            (new_book.isbn, new_book.title, new_book.author, new_book.publication_year, new_book.publisher, new_book.num_owned)
        )
        print("Book added successfully.")    
    
    except mariadb.Error as e:
        print(f"Error adding book: {e}")
    

def add_user(new_user: User = None):
    """
    new_user - A User object containing a new user to be inserted into the DB in the Users table.
        new_user and its attributes will never be None.
    """
    
    try: 
        cur.execute( 
            "INSERT INTO User (account_id, name, address, phone_number, email) VALUES (?, ?, ?, ?, ?)",
            (new_user.account_id, new_user.name, new_user.address, new_user.phone_number, new_user.email)
        )
        print("User added successfully.")

    except mariadb.Error as e:
        print(f"Error adding user: {e}")
    


def edit_user(original_account_id: str = None, new_user: User = None):
    """
    original_account_id - A string containing the account id for the user to be edited. e.g. if the original_account_id =
        "f3aa549b042a", then all attributes that are being updated should be applied to the user in the DB with account_id ==
        "f3aa549b042a". original_account_id will never be None
    new_user - A User object containing attributes to update for a user in the database. If an attribute is None,
        then it should not be altered. e.g. if new_user.name = "John" then the user with the same account_id as
        original_account_id should have their name updated to "John". If filter_attributes.name = None, then the name should
        not be altered. new_user will never be None, but any attribute not being updated will be None.
    """
    updates = []
    values = []
    
    if new_user.account_id:
        updates.append("account_id = ?")
        values.append(new_user.account_id)
    if new_user.name:
        updates.append("name = ?")
        values.append(new_user.name)
    if new_user.address:
        updates.append("address = ?")
        values.append(new_user.address)
    if new_user.phone_number:
        updates.append("phone_number = ?")
        values.append(new_user.phone_number)
    if new_user.email:
        updates.append("email = ?")
        values.append(new_user.email)
        
    if not updates:
        return

    query = f"UPDATE User SET {', '.join(updates)} WHERE account_id = ?"
    values.append(original_account_id)
    
    try:
        cur.execute(query, tuple(values))
        print("User updated successfully.")
    except mariadb.Error as e:
        print(f"Error updating user: {e}")


def checkout_book(isbn: str = None, account_id: str = None):
    """
    isbn - A string containing the ISBN for the book being checked out. isbn will never be None.
    account_id - A string containing the account id of the user checking out a book. account_id will never be None.
    """
    try: 
        cur.execute(
            "INSERT INTO Loan (isbn, account_id, checkout_date, due_date) VALUES (?, ?, CURRENT_DATE, DATE_ADD(CURRENT_DATE, INTERVAL 14 DAY))",
            (isbn, account_id)
        )
        print("Book checked out successfully.")
    except mariadb.Error as e:
        print(f"Error checking out book: {e}")
                
    


def waitlist_user(isbn: str = None, account_id: str = None) -> int:
    """
    isbn - A string containing the ISBN for the book that a user desires to be waitlisted for. isbn will never be None.
    account_id - A string containing the account id for the user that wants to be waitlisted. account_id will never be None.

    returns an integer that is the user's place in line to check out the book.
    """
    try:
        # Get current max place
        cur.execute("SELECT MAX(place_in_line) FROM Waitlist WHERE isbn = ?", (isbn,))
        res = cur.fetchone()
        max_place = res[0] if res and res[0] is not None else 0
        new_place = max_place + 1
        
        cur.execute("INSERT INTO Waitlist (isbn, account_id, place_in_line) VALUES (?, ?, ?)", 
                    (isbn, account_id, new_place))
        print("User waitlisted successfully.")
        return new_place
    except mariadb.Error as e:
        print(f"Error waitlisting user: {e}")
        return -1


def update_waitlist(isbn: str = None):
    """
    isbn - A string containing the ISBN for a book on the waitlist. isbn will never be None.
    """
    try:
        # Delete the person who was first
        cur.execute("DELETE FROM Waitlist WHERE isbn = ? AND place_in_line = 1", (isbn,))
        
        # Decrement others
        cur.execute("UPDATE Waitlist SET place_in_line = place_in_line - 1 WHERE isbn = ?", (isbn,))
        
        print("Waitlist updated.")
    except mariadb.Error as e:
        print(f"Error updating waitlist: {e}")


def return_book(isbn: str = None, account_id: str = None):
    """
    isbn - A string containing the ISBN for the book that the user desires to return. isbn will never be None
    account_id - A string containing the account id for the user that wants to return the book. account_id will never be None
    """
    try:
        # Get loan details to move to history
        cur.execute("SELECT checkout_date, due_date FROM Loan WHERE isbn = ? AND account_id = ?", (isbn, account_id))
        loan = cur.fetchone()
        if not loan:
            print("Loan not found.")
            return

        checkout_date = loan[0]
        due_date = loan[1]
        
        # Insert into History
        cur.execute("INSERT INTO LoanHistory (isbn, account_id, checkout_date, due_date, return_date) VALUES (?, ?, ?, ?, CURRENT_DATE)",
                    (isbn, account_id, checkout_date, due_date))
        
        # Delete from Loan
        cur.execute("DELETE FROM Loan WHERE isbn = ? AND account_id = ?", (isbn, account_id))
        
        print("Book returned successfully.")
    except mariadb.Error as e:
        print(f"Error returning book: {e}")


def grant_extension(isbn: str = None, account_id: str = None):
    """
    isbn - A string containing the ISBN for a book. isbn will never be None.
    account_id - A string containing the account id for a user. account_id will never be None.
    """
    try:
        cur.execute("UPDATE Loan SET due_date = DATE_ADD(due_date, INTERVAL 14 DAY) WHERE isbn = ? AND account_id = ?",
                    (isbn, account_id))
        print("Extension granted.")
    except mariadb.Error as e:
        print(f"Error granting extension: {e}")


def get_filtered_books(filter_attributes: Book = None,
                       use_patterns: bool = False,
                       min_publication_year: int = -1,
                       max_publication_year: int = -1) -> list[Book]:
    """
    filter_attributes - A Book object containing attributes to filter books in the database. If an attribute is None,
        then it should not be considered for the search. e.g. if filter_attributes.title = "1984" then all books returned
        should have their title == "1984". If filter_attributes.author = None, then we do not care what the author is when
        filtering. It is important to note that filter_attributes.publication_year will always be -1 since we have
        separate parameters to handle publication_year. It is also worth noting that since num_owned is an integer, it
        can't be None, so it will default to -1 instead when not used. Additionally, many attributes may be used as a
        filter simultaneously. filter_attributes will never be None, but any attribute not being used as a filter will be None.
        It is also possible all the attributes in filter_attributes to be None, if that is the case then all rows should be returned.
    use_patterns - If True, then the string attributes in filter_attributes may contain string patterns rather than typical
        string literals, so the filtering should handle this accordingly. e.g. if filter_attributes.title = "The Great%" and
        use_patterns = True, then all Books returned should have their title start with "The Great%". If use_patterns = False,
        then all books returned should have their title == "The Great%".
    min_publication_year - The minimum publication year to filter books by, inclusively. e.g. if min_publication_year = 2000,
        then all books should be published between 2000 and the current year, including 2000 and the current year. If
        min_publication_year is not used, it will be -1.
    max_publication_year - The maximum publication year to filter books by, inclusively. e.g. if max_publication_year = 1999,
        then all books should be published before the year 2000, not including 2000. If max_publication_year is not used,
        it will be -1.

    returns a list of Book objects with books that meet the qualifications of the filtered attributes. If no books meet the
        requirements, then an empty list is returned.
    """
    conditions = []
    values = []
    op = "LIKE" if use_patterns else "="

    if filter_attributes.isbn:
        conditions.append(f"isbn {op} ?")
        values.append(filter_attributes.isbn)
    if filter_attributes.title:
        conditions.append(f"title {op} ?")
        values.append(filter_attributes.title)
    if filter_attributes.author:
        conditions.append(f"author {op} ?")
        values.append(filter_attributes.author)
    if filter_attributes.publisher:
        conditions.append(f"publisher {op} ?")
        values.append(filter_attributes.publisher)
    if filter_attributes.num_owned != -1:
        conditions.append("num_owned = ?")
        values.append(filter_attributes.num_owned)
    
    if min_publication_year != -1:
        conditions.append("publication_year >= ?")
        values.append(min_publication_year)
    if max_publication_year != -1:
        conditions.append("publication_year <= ?")
        values.append(max_publication_year)

    query = "SELECT isbn, title, author, publication_year, publisher, num_owned FROM Book"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    
    try:
        cur.execute(query, tuple(values))
        return convert_db_book_to_object(cur.fetchall())
    except mariadb.Error as e:
        print(f"Error filtering books: {e}")
        return []


def get_filtered_users(filter_attributes: User = None, use_patterns: bool = False) -> list[User]:
    """
    filter_attributes - A User object containing attributes to filter users in the database. If an attribute is None,
        then it should not be considered for the search. e.g. if filter_attributes.name = "John" then all users returned
        should have their name == "John". If filter_attributes.address = None, then we do not care what the address is when
        filtering. Additionally, many attributes may be used as a filter simultaneously. filter_attributes will never be
        None, but any attribute not being used as a filter will be None. It is also possible all the attributes in
        filter_attributes to be None, if that is the case then all rows should be returned.
    use_patterns - If True, then the string attributes in filter_attributes may contain string patterns rather than typical
        string literals, so the search should handle this accordingly. e.g. if filter_attributes.name = "John%" and
        use_patterns = True, then all Users returned should have their name start with "John". If use_patterns = False, then
        all users returned should have their name == "John%".

    returns a list of User objects with users who meet the qualifications of the filters. If no users meet the requirements,
     then an empty list is returned.
    """
    conditions = []
    values = []
    op = "LIKE" if use_patterns else "="

    if filter_attributes.account_id:
        conditions.append(f"account_id {op} ?")
        values.append(filter_attributes.account_id)
    if filter_attributes.name:
        conditions.append(f"name {op} ?")
        values.append(filter_attributes.name)
    if filter_attributes.address:
        conditions.append(f"address {op} ?")
        values.append(filter_attributes.address)
    if filter_attributes.phone_number:
        conditions.append(f"phone_number {op} ?")
        values.append(filter_attributes.phone_number)
    if filter_attributes.email:
        conditions.append(f"email {op} ?")
        values.append(filter_attributes.email)

    query = "SELECT account_id, name, address, phone_number, email FROM User"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    try:
        cur.execute(query, tuple(values))
        return convert_db_user_to_object(cur.fetchall())
    except mariadb.Error as e:
        print(f"Error filtering users: {e}")
        return []


def get_filtered_loans(filter_attributes: Loan = None,
                       min_checkout_date: str = None,
                       max_checkout_date: str = None,
                       min_due_date: str = None,
                       max_due_date: str = None, ) -> list[Loan]:
    """
    filter_attributes - A Loan object containing attributes to filter loan in the database. If an attribute is None,
        then it should not be considered for the search. e.g. if filter_attributes.isbn = "123456789" then all loans returned
        should have their isbn == "123456789". If filter_attributes.isbn = None, then we do not care what the isbn is, when
        filtering. Additionally, many attributes may be used as a filter simultaneously. filter_attributes will never be
        None, but any attribute not being used as a filter will be None. It is also possible all the attributes in
        filter_attributes to be None, if that is the case then all rows should be returned.
    min_checkout_date - The minimum checkout date (formatted in YYYY-mm-dd) to filter loans by, inclusively. e.g. if
        min_checkout_date = "2025-01-02", then all loans should be checked out after "2025-01-01", not including
        "2025-01-01". If min_checkout_date is not used, it will be None
    max_checkout_date - The maximum checkout date (formatted in YYYY-mm-dd) to filter loans by, inclusively. e.g. if
        max_checkout_date = "2025-01-02", then all loans should be checked out before "2025-01-03", not including
        "2025-01-03". If max_checkout_date is not used, it will be None
    min_due_date - like min_checkout_date but with the due date instead. If min_due_date is not used, it will be None.
    max_due_date - like max_checkout_date but with the due date instead. If max_due_date is not used, it will be None.

    returns a list of Loan objects with loans that meet the qualifications of the filters. If no loans meet the
        requirements, then an empty list is returned.
    """
    conditions = []
    values = []

    if filter_attributes.isbn:
        conditions.append("isbn = ?")
        values.append(filter_attributes.isbn)
    if filter_attributes.account_id:
        conditions.append("account_id = ?")
        values.append(filter_attributes.account_id)
    
    if min_checkout_date:
        conditions.append("checkout_date >= ?")
        values.append(min_checkout_date)
    if max_checkout_date:
        conditions.append("checkout_date <= ?")
        values.append(max_checkout_date)
    
    if min_due_date:
        conditions.append("due_date >= ?")
        values.append(min_due_date)
    if max_due_date:
        conditions.append("due_date <= ?")
        values.append(max_due_date)

    query = "SELECT isbn, account_id, checkout_date, due_date FROM Loan"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    try:
        cur.execute(query, tuple(values))
        return convert_db_loan_to_object(cur.fetchall())
    except mariadb.Error as e:
        print(f"Error filtering loans: {e}")
        return []


def get_filtered_loan_histories(filter_attributes: LoanHistory = None,
                                min_checkout_date: str = None,
                                max_checkout_date: str = None,
                                min_due_date: str = None,
                                max_due_date: str = None,
                                min_return_date: str = None,
                                max_return_date: str = None) -> list[LoanHistory]:
    """
    filter_attributes - A LoanHistory object containing attributes to filter loan histories in the database. If an attribute is None,
        then it should not be considered for the search. e.g. if filter_attributes.isbn = "123456789" then all rows returned
        should have their isbn == "123456789". If filter_attributes.isbn = None, then we do not care what the isbn is when
        filtering. Additionally, many attributes may be used as a filter simultaneously. filter_attributes will never be
        None, but any attribute not being used as a filter will be None. It is also possible all the attributes in
        filter_attributes to be None, if that is the case then all rows should be returned.
    min_checkout_date - The minimum checkout date (formatted in YYYY-mm-dd) to filter loans by, inclusively. e.g. if
        min_checkout_date = "2025-01-02", then all loans should be checked out after "2025-01-01", not including
        "2025-01-01". If min_checkout_date is not used, it will be None
    max_checkout_date - The maximum checkout date (formatted in YYYY-mm-dd) to filter loans by, inclusively. e.g. if
        max_checkout_date = "2025-01-02", then all loans should be checked out before "2025-01-03", not including
        "2025-01-03". If max_checkout_date is not used, it will be None
    min_due_date - like min_checkout_date but with the due date instead. If min_due_date is not used, it will be None.
    max_due_date - like max_checkout_date but with the due date instead. If max_due_date is not used, it will be None.
    min_return_date - like min_checkout_date but with the return date instead. If min_return_date is not used, it will be
        None.
    max_return_date - like max_checkout_date but with the return date instead. If max_return_date is not used, it will be
        None.

    returns a list of LoanHistory objects with return entries that meet the qualifications of the filters. If no entries
    meet the requirements, then an empty list is returned
    """
    conditions = []
    values = []

    if filter_attributes.isbn:
        conditions.append("isbn = ?")
        values.append(filter_attributes.isbn)
    if filter_attributes.account_id:
        conditions.append("account_id = ?")
        values.append(filter_attributes.account_id)
    
    if min_checkout_date:
        conditions.append("checkout_date >= ?")
        values.append(min_checkout_date)
    if max_checkout_date:
        conditions.append("checkout_date <= ?")
        values.append(max_checkout_date)
    
    if min_due_date:
        conditions.append("due_date >= ?")
        values.append(min_due_date)
    if max_due_date:
        conditions.append("due_date <= ?")
        values.append(max_due_date)
        
    if min_return_date:
        conditions.append("return_date >= ?")
        values.append(min_return_date)
    if max_return_date:
        conditions.append("return_date <= ?")
        values.append(max_return_date)

    query = "SELECT isbn, account_id, checkout_date, due_date, return_date FROM LoanHistory"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    try:
        cur.execute(query, tuple(values))
        return convert_db_loan_history_to_object(cur.fetchall())
    except mariadb.Error as e:
        print(f"Error filtering loan history: {e}")
        return []


def get_filtered_waitlist(filter_attributes: Waitlist = None,
                          min_place_in_line: int = -1,
                          max_place_in_line: int = -1) -> list[Waitlist]:
    """
    filter_attributes - A Waitlist object containing attributes to filter waitlists in the database. If an attribute is None,
        then it should not be considered for the search. e.g. if filter_attributes.isbn = "123456789" then all rows returned
        should have their isbn == "123456789". If filter_attributes.isbn = None, then we do not care what the isbn is when
        filtering. Additionally, many attributes may be used as a filter simultaneously. filter_attributes will never be
        None, but any attribute not being used as a filter will be None. It is also possible all the attributes in
        filter_attributes to be None, if that is the case then all rows should be returned.
    min_place_in_line - The minimum place in line for a waitlist to be. e.g. if min_place_in_line = 3 then only entries
        where the place_in_line is greater than or equal to 3 should be included. If min_place_in_line is not used, it will
        be -1.
    max_place_in_line - The minimum place in line for a waitlist to be. e.g. if max_place_in_line = 3 then only entries
        where the place_in_line is less than or equal to 3 should be included. If max_place_in_line is not used, it will be
        -1.

    returns a list of Waitlist objects with waitlist entries that meet the qualifications of the filters. If no entries meet
     the requirements, then an empty list is returned.
    """
    conditions = []
    values = []

    if filter_attributes.isbn:
        conditions.append("isbn = ?")
        values.append(filter_attributes.isbn)
    if filter_attributes.account_id:
        conditions.append("account_id = ?")
        values.append(filter_attributes.account_id)
    
    if min_place_in_line != -1:
        conditions.append("place_in_line >= ?")
        values.append(min_place_in_line)
    if max_place_in_line != -1:
        conditions.append("place_in_line <= ?")
        values.append(max_place_in_line)

    query = "SELECT isbn, account_id, place_in_line FROM Waitlist"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    try:
        cur.execute(query, tuple(values))
        return convert_db_waitlist_to_object(cur.fetchall())
    except mariadb.Error as e:
        print(f"Error filtering waitlist: {e}")
        return []


def number_in_stock(isbn: str = None) -> int:
    """
    isbn - A string containing the ISBN for a book. ISBN will never be None.

    returns the quantity of books available with their ISBN equal to the isbn parameter. The quantity available should be
        calculated as how many copies the branch owns minus how many copies are checked out to users. If the library does
        not own the book, then -1 should be returned.
    """
    try:
        cur.execute(
            "SELECT num_owned FROM Book WHERE isbn = ?",
            (isbn,)    )
        bOwnedCt = cur.fetchone()
        
        if bOwnedCt is None:
            return -1
        
        cur.execute(
            "SELECT COUNT(*) FROM Loan WHERE isbn = ?",
            (isbn,)
        )

        bLoanedCt = cur.fetchone()
        num_checked_out = bLoanedCt[0] if bLoanedCt else 0

        return max(bOwnedCt[0] - num_checked_out, 0)
    except mariadb.Error as e:
        print(f"Error checking stock: {e}")
        return -1


def place_in_line(isbn: str = None, account_id: str = None) -> int:
    """
    isbn - A string containing the ISBN for a book. ISBN will never be None.
    account_id - A string containing the account id for a user. account_id will never be None.

    returns what place in line the user with the corresponding account_id is in for the book with the corresponding ISBN. If
        the user is not on the waitlist for that book, then -1 should be returned.
    """
    try:
        cur.execute(
            "SELECT place_in_line FROM Waitlist WHERE isbn = ? AND account_id = ?",
            (isbn, account_id)
        )
        plcInLine = cur.fetchone()
        if plcInLine is None:
            return -1
        return plcInLine[0]
    except mariadb.Error as e:
        print(f"Error retrieving place in line: {e}")
        
    return -1

def line_length(isbn: str = None) -> int:
    """
    isbn - A string containing the ISBN for a book. ISBN will never be None.

    returns how many people are on the waitlist for the book with the corresponding ISBN. e.g. if there are 5 people on the
        waitlist for a book, 5 should be returned. If there is no waitlist for the book, then 0 should be returned.
    """
    try:
        cur.execute("SELECT COUNT(*) FROM Waitlist WHERE isbn = ?", (isbn,))
        res = cur.fetchone()
        return res[0] if res else 0
    except mariadb.Error as e:
        print(f"Error getting line length: {e}")
        return 0


def save_changes():
    """
    Commits all changes made to the db.
    """
    try:
        conn.commit()
        print("Changes saved successfully.")
    except mariadb.Error as e:
        print(f"Error saving changes: {e}")
        conn.rollback()



def close_connection():
    """
    Closes the cursor and connection.
    """
    if cur is not None:
        cur.close()
    if conn is not None:
        conn.close()
    print("Connection closed.")
    