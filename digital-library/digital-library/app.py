"""
Athenaeum — Digital Library Management System
------------------------------------------------
A Flask backend serving a fully responsive digital library UI.

Folder structure:
    app.py                 -> Flask app, routes, in-memory demo data
    templates/              -> Jinja2 templates (one per page + shared partials)
    static/css/style.css    -> All styling (design tokens, layout, components)
    static/js/main.js       -> Interactivity (dark mode, search, animations, borrow logic)

NOTE: This project uses simple in-memory Python data structures instead of a
real database so it runs anywhere with zero setup. Swap `BOOKS`, `USERS`, etc.
for real models (e.g. SQLAlchemy) when wiring up persistence.
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import date, timedelta
import itertools

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-me"  # replace in production

# ---------------------------------------------------------------------------
# Placeholder / demo data
# ---------------------------------------------------------------------------

CATEGORIES = [
    {"slug": "fiction", "name": "Fiction", "icon": "📖", "color": "#6366f1"},
    {"slug": "sci-fi", "name": "Sci-Fi", "icon": "🚀", "color": "#8b5cf6"},
    {"slug": "fantasy", "name": "Fantasy", "icon": "🐉", "color": "#a855f7"},
    {"slug": "biography", "name": "Biography", "icon": "🧭", "color": "#06b6d4"},
    {"slug": "technology", "name": "Technology", "icon": "💡", "color": "#3b82f6"},
    {"slug": "history", "name": "History", "icon": "🏛️", "color": "#6366f1"},
    {"slug": "romance", "name": "Romance", "icon": "🌷", "color": "#ec4899"},
    {"slug": "mystery", "name": "Mystery", "icon": "🔍", "color": "#7c3aed"},
    {"slug": "self-help", "name": "Self-Help", "icon": "🌱", "color": "#22c55e"},
    {"slug": "poetry", "name": "Poetry", "icon": "🖋️", "color": "#0ea5e9"},
]

_id_counter = itertools.count(1)

def make_book(title, author, category, rating, copies, total_copies, year, pages, blurb, tag=None):
    return {
        "id": next(_id_counter),
        "title": title,
        "author": author,
        "category": category,
        "rating": rating,
        "copies_available": copies,
        "total_copies": total_copies,
        "year": year,
        "pages": pages,
        "blurb": blurb,
        "tag": tag,  # e.g. "New Arrival", "Popular", "Featured"
    }

BOOKS = [
    make_book("The Glass Meridian", "Nadia Ferris", "fiction", 4.6, 3, 5, 2024, 312,
              "A sweeping story of two sisters separated by a border that keeps moving, and the letters that keep them close.",
              "Featured"),
    make_book("Ion Tide", "Marcus Wren", "sci-fi", 4.8, 0, 4, 2023, 428,
              "A generation ship's AI must decide whether to wake its sleeping crew as the destination star begins to flicker.",
              "Popular"),
    make_book("The Cartographer's Oath", "Selene Okafor", "fantasy", 4.7, 2, 6, 2022, 512,
              "A mapmaker discovers that every place she draws quietly begins to exist — including the ones she imagined.",
              "Popular"),
    make_book("Undersong", "Priya Malhotra", "poetry", 4.4, 5, 5, 2024, 96,
              "A debut collection tracing a year of migration, kitchens, and the sounds a new language makes in the mouth.",
              "New Arrival"),
    make_book("Building Quiet Systems", "Devon Achebe", "technology", 4.5, 1, 3, 2023, 264,
              "A field guide to designing software that fails gracefully, written by an engineer who has paged at 3am too many times.",
              "Featured"),
    make_book("The Long Ledger", "Corinne Vasquez", "history", 4.3, 4, 4, 2021, 388,
              "A social history of a river port town told entirely through 200 years of its shipping receipts.",
              None),
    make_book("Salt and Static", "Ines Bragg", "mystery", 4.6, 0, 3, 2024, 302,
              "A radio operator on a remote coastline starts picking up a distress call from a ship that sank decades ago.",
              "New Arrival"),
    make_book("Where the Light Pools", "Tomas Reyer", "romance", 4.2, 3, 5, 2020, 276,
              "Two rival lighthouse keepers are forced to share a single beam of light, and eventually, a single life.",
              None),
    make_book("The Unhurried Mind", "Alina Kwan", "self-help", 4.5, 6, 6, 2023, 224,
              "A practical, research-grounded case for doing less, better — from a former hedge fund analyst turned potter.",
              "Popular"),
    make_book("Nine Winters in Kael", "Rustam Bey", "fantasy", 4.9, 1, 4, 2019, 604,
              "An exiled general spends nine winters teaching a mountain village to fight — and slowly forgets how to leave.",
              "Featured"),
    make_book("The Perihelion Papers", "Lucas Osei", "sci-fi", 4.1, 2, 4, 2022, 356,
              "Declassified transcripts from humanity's first, quietly disastrous conversation with something else.",
              None),
    make_book("A Ledger of Small Gods", "Femi Ardara", "fiction", 4.4, 0, 2, 2021, 340,
              "In a coastal village, minor deities are elected yearly by popular vote — and this year's race is close.",
              None),
    make_book("Field Notes on Rust", "Harriet Solano", "technology", 4.3, 3, 3, 2024, 210,
              "A pragmatic, occasionally funny introduction to systems programming for people who learned to code in the browser.",
              "New Arrival"),
    make_book("The Restless Atlas", "Ben Okonkwo", "biography", 4.7, 2, 3, 2020, 288,
              "The life of a self-taught surveyor who redrew three national borders and never once left his home province.",
              None),
    make_book("Hollow Bright", "Freya Lindqvist", "mystery", 4.0, 1, 2, 2023, 298,
              "A jewel theft with no evidence, no witnesses, and — the detective slowly realizes — no actual missing jewel.",
              None),
    make_book("Everything We Didn't Say", "Marisol Trent", "romance", 4.6, 4, 4, 2022, 260,
              "Told in alternating silences, a couple's twelve-year relationship reconstructed entirely from what went unsaid.",
              "Popular"),
]

# username -> user dict (demo auth; passwords stored in plain text ONLY because
# this is placeholder UI data — never do this in a real application)
USERS = {
    "demo": {"name": "Demo Reader", "email": "demo@athenaeum.app", "password": "demo1234",
              "member_since": "March 2023", "bio": "Reads mostly on the bus. Currently obsessed with generation-ship novels."}
}

# username -> list of {book_id, borrowed_on, due_on, progress}
LOANS = {
    "demo": [
        {"book_id": 2, "borrowed_on": date.today() - timedelta(days=9), "due_on": date.today() + timedelta(days=5), "progress": 62},
        {"book_id": 7, "borrowed_on": date.today() - timedelta(days=2), "due_on": date.today() + timedelta(days=12), "progress": 8},
        {"book_id": 15, "borrowed_on": date.today() - timedelta(days=16), "due_on": date.today() - timedelta(days=2), "progress": 91},
    ]
}

NOTIFICATIONS = [
    {"icon": "⏰", "text": "“Hollow Bright” was due 2 days ago — renew or return to avoid a hold.", "time": "2h ago"},
    {"icon": "📚", "text": "A copy of “Ion Tide” you reserved is ready for pickup.", "time": "1d ago"},
    {"icon": "✨", "text": "New arrivals just landed in Poetry and Technology.", "time": "3d ago"},
]


def current_username():
    return session.get("user")


def book_by_id(book_id):
    return next((b for b in BOOKS if b["id"] == book_id), None)


def enrich_loans(username):
    """Attach full book data + computed fields to a user's loan records."""
    result = []
    for loan in LOANS.get(username, []):
        b = book_by_id(loan["book_id"])
        if not b:
            continue
        days_left = (loan["due_on"] - date.today()).days
        result.append({**loan, "book": b, "days_left": days_left, "overdue": days_left < 0})
    return result


@app.context_processor
def inject_globals():
    category_map = {c["slug"]: c for c in CATEGORIES}
    return {
        "current_user": USERS.get(current_username()) if current_username() else None,
        "categories_nav": CATEGORIES,
        "category_map": category_map,
        "loan_count": len(LOANS.get(current_username(), [])) if current_username() else 0,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    featured = [b for b in BOOKS if b["tag"] == "Featured"][:4]
    new_arrivals = [b for b in BOOKS if b["tag"] == "New Arrival"][:4]
    popular = [b for b in BOOKS if b["tag"] == "Popular"][:4]
    return render_template("home.html", featured=featured, new_arrivals=new_arrivals,
                            popular=popular, categories=CATEGORIES)


@app.route("/books")
def books():
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "")
    results = BOOKS
    if category:
        results = [b for b in results if b["category"] == category]
    if query:
        results = [b for b in results if query in b["title"].lower() or query in b["author"].lower()]
    return render_template("books.html", books=results, categories=CATEGORIES,
                            active_category=category, query=query)


@app.route("/categories")
def categories():
    counts = {c["slug"]: len([b for b in BOOKS if b["category"] == c["slug"]]) for c in CATEGORIES}
    return render_template("categories.html", categories=CATEGORIES, counts=counts)


@app.route("/book/<int:book_id>")
def book_details(book_id):
    b = book_by_id(book_id)
    if not b:
        flash("That book could not be found.", "error")
        return redirect(url_for("books"))
    related = [x for x in BOOKS if x["category"] == b["category"] and x["id"] != b["id"]][:4]
    return render_template("book_details.html", book=b, related=related)


@app.route("/book/<int:book_id>/borrow", methods=["POST"])
def borrow_book(book_id):
    if not current_username():
        flash("Log in to borrow a book.", "error")
        return redirect(url_for("login"))
    b = book_by_id(book_id)
    if not b or b["copies_available"] < 1:
        flash("No copies available right now.", "error")
        return redirect(url_for("book_details", book_id=book_id))
    b["copies_available"] -= 1
    LOANS.setdefault(current_username(), []).append({
        "book_id": book_id,
        "borrowed_on": date.today(),
        "due_on": date.today() + timedelta(days=14),
        "progress": 0,
    })
    flash(f"“{b['title']}” has been added to My Library. Due in 14 days.", "success")
    return redirect(url_for("my_library"))


@app.route("/my-library")
def my_library():
    if not current_username():
        flash("Log in to view your library.", "error")
        return redirect(url_for("login"))
    loans = enrich_loans(current_username())
    return render_template("my_library.html", loans=loans)


@app.route("/dashboard")
def dashboard():
    if not current_username():
        flash("Log in to view your dashboard.", "error")
        return redirect(url_for("login"))
    loans = enrich_loans(current_username())
    stats = {
        "borrowed": len(loans),
        "overdue": len([l for l in loans if l["overdue"]]),
        "avg_progress": round(sum(l["progress"] for l in loans) / len(loans)) if loans else 0,
        "finished": len([l for l in loans if l["progress"] >= 100]),
    }
    return render_template("dashboard.html", loans=loans, stats=stats, notifications=NOTIFICATIONS)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = USERS.get(username)
        if user and user["password"] == password:
            session["user"] = username
            flash(f"Welcome back, {user['name']}.", "success")
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password. Try “demo” / “demo1234”.", "error")
    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        if not all([name, email, username, password]):
            flash("Please fill in every field.", "error")
        elif username in USERS:
            flash("That username is already taken.", "error")
        else:
            USERS[username] = {"name": name, "email": email, "password": password,
                                 "member_since": date.today().strftime("%B %Y"),
                                 "bio": "New member — hasn't written a bio yet."}
            LOANS[username] = []
            session["user"] = username
            flash(f"Account created. Welcome to Athenaeum, {name}.", "success")
            return redirect(url_for("dashboard"))
    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if not current_username():
        flash("Log in to view your profile.", "error")
        return redirect(url_for("login"))
    user = USERS[current_username()]
    if request.method == "POST":
        user["name"] = request.form.get("name", user["name"])
        user["bio"] = request.form.get("bio", user["bio"])
        flash("Profile updated.", "success")
        return redirect(url_for("profile"))
    loans = enrich_loans(current_username())
    return render_template("profile.html", user=user, loan_count=len(loans))


if __name__ == "__main__":
    app.run(debug=True)
