# Datheon Python Programming Internship

**Intern:** Eunice Maafia Marfo (DT-2026-OAG9P), BSc Computer Engineering, University of Ghana

| Task | Project | Run it |
|---|---|---|
| 1 | Hangman with ASCII gallows | `python task1_hangman/hangman.py` |
| 2 | Stock portfolio tracker with CSV log | `python task2_portfolio/portfolio.py` |
| 3 | File organiser with preview and logging | `python task3_organizer/organizer.py` |
| 4 | Rule-based FAQ chatbot | `python task4_chatbot/chatbot.py` |

## Setup
Needs Python 3.0 or newer. No installation is required. For live stock
prices (optional): `pip install -r requirements.txt`. Without it, the
tracker asks you to type the current price.

## Tests
`python -m unittest discover -s tests -v`

## Design
Each task has its own folder. Small functions separate calculation from
input and output, so the logic can be tested. Bad input is handled, and
the organiser previews every move and never overwrites a file.

## Data
Word list, S&P 500 list and sample FAQ were supplied with the internship
task pack. Keywords and two questions were added to the FAQ.
