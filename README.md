# Library Management System

A backend implementation for a Library Management System using Python and MariaDB. This project is designed for the CIS 4301 course.

## Overview

This application provides a Command Line Interface (CLI) for librarians to manage books, users, loans, and waitlists. The frontend interacts with a MariaDB database through a Python backend.

## Prerequisites

- Python 3.x
- MariaDB Server
- Python `mariadb` connector

```bash
pip install mariadb
```

## Setup & Installation

1.  **Configure Credentials:**
    Open `MARIADB_CREDS.py` and update the `DB_CONFIG` dictionary with your MariaDB username, password, host, and port.

    ```python
    DB_CONFIG = {
        "username": "your_username",
        "password": "your_password",
        "host": "localhost",
        "database": "library_db",
        "port": 3306
    }
    ```

2.  **Initialize Database:**
    Run the database loader script to create tables and populate them with initial data.
    ```bash
    python load_db.py
    ```

## Usage

Start the application by running the main script:

```bash
python main.py
```

### Main Menu Options

1.  **Checkout Book:** Process a book loan for a user.
2.  **Return Book:** Return a borrowed book.
3.  **Grant Extension:** Extend the due date of a loan by 14 days.
4.  **Search:** Search for Books, Users, Loans, Loan History, or Waitlists using filters.
5.  **Add Book:** Add a new book to the library inventory.
6.  **Add User:** Register a new user.
7.  **Edit User:** Update existing user information.

## File Structure

- **`db_handler.py`**: The core backend logic containing all database interaction functions.
- **`main.py`**: The entry point for the CLI frontend.
- **`project.sql`**: Contains the SQL schema definitions, views, triggers, and complex queries.
- **`models/`**: Python classes representing database entities (`Book`, `User`, `Loan`, etc.).
- **`helper_functions.py`**: Utility functions used by the CLI.
- **`public_tests.py`**: Unit tests to verify the correctness of the backend functions.
- **`data/`**: SQL files containing initial dataset.

## Database Schema

The system uses the following tables:
- `Book`: Stores book details (ISBN, title, author, etc.).
- `User`: Stores user information (Account ID, name, contact info).
- `Loan`: Tracks currently active book loans.
- `LoanHistory`: Archives returned loans.
- `Waitlist`: Manages users waiting for books that are out of stock.

## Testing

To run the provided unit tests:

```bash
python public_tests.py
```

## Advanced Features

The system includes several advanced database features defined in `project.sql`:
- **Views:** `OverdueBooks` (users with late fees) and `NumOfExtensions`.
- **Triggers:**
    - `UpdateWaitlist`: Automatically manages queue positions when books are returned.
    - `InsertLoanHistory`: Archives loan data upon deletion from the active loans table.

## Author

**Name:** Leimer, Patrick
**UFID:** 88717127
