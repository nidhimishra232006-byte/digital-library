# Athenaeum — Digital Library Management UI

A modern, responsive digital library front-end built with **Flask + Jinja2, HTML, CSS and vanilla JavaScript** — no build tools required.

## Features

- **9 pages**: Home, Books, Categories, Book Details, My Library, Dashboard, Login, Sign Up, Profile
- Blue/purple glassmorphism theme with a light/dark mode toggle (persisted in `localStorage`)
- Fully responsive layout (desktop, tablet, mobile) with a collapsible mobile nav
- Book cards with cover, title, author, rating, availability and a Borrow action
- Dashboard with stats, borrowed books, due dates, reading progress bars and notifications
- Scroll-reveal animations, hover micro-interactions, and CSS-only loading of Google Fonts (Fraunces + Inter)
- Simple in-memory "backend": borrowing, login, signup and profile editing all work end-to-end for the demo

## Folder structure

```
digital-library/
├── app.py                  # Flask app: routes + in-memory demo data
├── requirements.txt
├── templates/
│   ├── base.html            # Shared layout: navbar, footer, flash messages
│   ├── _macros.html         # Reusable book-card component
│   ├── home.html
│   ├── books.html
│   ├── categories.html
│   ├── book_details.html
│   ├── my_library.html
│   ├── dashboard.html
│   ├── login.html
│   ├── signup.html
│   └── profile.html
└── static/
    ├── css/style.css        # Design tokens, layout, components, responsive rules
    ├── js/main.js            # Dark mode, mobile nav, scroll reveal, flash dismiss
    └── images/               # (placeholder — covers are CSS gradients, no external assets needed)
```

## Getting started

```bash
cd digital-library
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000**.

## Demo login

- Username: `demo`
- Password: `demo1234`

Or use **Sign Up** to create a new account — it's stored in memory for the life of the server process.

## Notes for extending this into a real app

- Replace the in-memory `BOOKS`, `USERS` and `LOANS` structures in `app.py` with a real database (e.g. SQLAlchemy + PostgreSQL/SQLite).
- Passwords are stored in plain text for demo simplicity — use `werkzeug.security.generate_password_hash` / `check_password_hash` before shipping this anywhere real.
- Book covers are CSS gradients with an initial letter (no external image dependency). Swap the `.book-cover` styling in `book_card` (see `templates/_macros.html`) for real `<img>` cover art whenever you have assets.
- All copy and book data is placeholder — replace freely.
