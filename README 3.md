# Personal Expense Tracker

A desktop app that helps college students record and add up their spending.
Built with Python, Tkinter and SQLite for CINF 405 by team **Budget Builders**
(Jarvis Nyantakyi and Brandon Ryan).

## Features so far
- Add an expense (date, description, amount, category)
- Input checks (amount must be a positive number, description required)
- View all expenses, newest first
- Filter the list by category
- Delete an expense
- Running total of the expenses shown
- Data saved in `expenses.db`, so it is still there after closing the app

## Planned
- Edit an expense
- Add and rename categories
- Filter by month and a monthly budget warning
- Record credit scores and view their history

## Run it
```
python expense_tracker.py
```
Tkinter comes with Python on Windows and macOS. On Linux, install `python3-tk`.

## Run the tests
```
python -m unittest
```
