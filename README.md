# covert-diary

A Django Application that ables the user to: regiser, log in and write their secret diary entries as well as reading their diaries and searching by diary title.

**This app is made to be intentionally vulnerable** (Cyber Security Base course project). Each flaw is marked `FLAW n` in the code, with its fix commented out right below it.
The Flaws are inspired by the top 10 OWASP flaws 2021.

## Installation

    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Then open in browser: http://127.0.0.1:8000/

The screenshots of every flaw before and after its fix are in the `screenshots/` folder.
