import base64
import hashlib
import random
import secrets
import sqlite3
from contextlib import closing
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from src.predict import MODEL_PATH, analyse, load_model

DB = Path(__file__).resolve().parent / "users.db"


def _connect(db):
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE IF NOT EXISTS users"
                "(name TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
    return con


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def signup(name: str, password: str, db=DB) -> str | None:
    """Create an account. Returns an error message, or None on success."""
    name = name.strip().lower()
    if len(name) < 3:
        return "Username needs at least 3 characters."
    if len(password) < 8:
        return "Password needs at least 8 characters."
    salt = secrets.token_bytes(16)
    try:
        with closing(_connect(db)) as con, con:
            con.execute("INSERT INTO users VALUES (?,?,?)",
                        (name, salt, _hash(password, salt)))
    except sqlite3.IntegrityError:
        return "That username is taken."
    return None


def login(name: str, password: str, db=DB) -> bool:
    with closing(_connect(db)) as con:
        row = con.execute("SELECT salt, hash FROM users WHERE name=?",
                          (name.strip().lower(),)).fetchone()
    return bool(row) and secrets.compare_digest(row[1], _hash(password, row[0]))


st.set_page_config(page_title="TicketSense AI", page_icon="🎫", layout="wide")
st.markdown("""<style>
.stApp{background:#F3F5F9;color:#16213A}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:#16213A}
[data-testid="stSidebar"] *{color:#fff}
[data-testid="stSidebar"] button{background:#26345A;border:0;justify-content:flex-start}
.stApp h1,.stApp h3,.stApp p,.stApp label{color:#16213A}
[data-testid="stSidebar"] h2,[data-testid="stSidebar"] p{color:#fff}
.stApp textarea{background:#fff;color:#16213A;caret-color:#16213A}
.stApp textarea::placeholder{color:#6B7490}
.stApp button[kind="primary"]{background:#2F5BEA;border:0}
.stApp button[kind="primary"] p{color:#fff;font-weight:600}
.card{background:#fff;border:1px solid #DDE2EE;border-top:5px solid #2F5BEA;border-radius:12px;padding:1rem 1.2rem;min-height:110px;margin-bottom:.6rem}
.card b{display:block;font-size:1.5rem;margin-top:.4rem}
.High{border-top-color:#D0324A}.Medium{border-top-color:#D98200}.Low{border-top-color:#1D8A5F}
.stApp input{background:#fff;color:#16213A;caret-color:#16213A}
.stApp button[kind="primaryFormSubmit"]{background:#2F5BEA;border:0}
.stApp button[kind="primaryFormSubmit"] p{color:#fff;font-weight:600}
</style>""", unsafe_allow_html=True)

def skyline() -> str:
    """A night city drawn in SVG, so no image file is needed."""
    rnd = random.Random(7)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" '
           'preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="s" x1="0" '
           'y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B2A6B"/>'
           '<stop offset=".55" stop-color="#7B4B94"/><stop offset=".85" '
           'stop-color="#E9854A"/><stop offset="1" stop-color="#F2B36B"/>'
           '</linearGradient></defs><rect width="1600" height="900" fill="url(#s)"/>']
    x = -20
    while x < 1600:
        w, h = rnd.randint(70, 160), rnd.randint(180, 620)
        top = 900 - h
        out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" '
                   f'fill="{rnd.choice(["#14172E", "#1B1F3D", "#10132A"])}"/>')
        windows = "".join(f"M{wx} {wy}h6v9h-6z" for wx in range(x + 10, x + w - 12, 16)
                          for wy in range(top + 14, 880, 24) if rnd.random() < 0.3)
        out.append(f'<path d="{windows}" fill="#FFC95E" opacity=".85"/>')
        x += w + rnd.randint(-10, 8)
    return "".join(out) + "</svg>"


@st.cache_data
def background() -> str:
    """Uses background.jpg next to app.py if it exists, else the drawn skyline."""
    photo = Path(__file__).with_name("background.jpg")
    if photo.exists():
        url = "data:image/jpeg;base64," + base64.b64encode(photo.read_bytes()).decode()
    else:
        url = "data:image/svg+xml;base64," + base64.b64encode(skyline().encode()).decode()
    return ("linear-gradient(rgba(12,14,48,.5),rgba(12,14,48,.7)),"
            f"url({url}) center bottom/cover no-repeat fixed")


def go(page):
    st.session_state.page = page


def welcome():
    page = st.session_state.setdefault("page", "home")
    st.markdown(f"""<style>
.stApp{{background:{background()}}}
.block-container{{padding-top:1.5rem}}
.stApp p,.stApp label{{color:#fff}}
.stApp [data-testid="stAlert"] p{{color:#fff}}
.stApp .stButton>button{{background:transparent;border:0;border-radius:3px}}
.stApp .stButton>button p{{color:#fff;font-weight:500}}
.st-key-nav_{page} button{{background:#fff!important}}
.st-key-nav_{page} button p{{color:#16213A!important}}
.st-key-cta button{{border:1px solid #fff;background:rgba(0,0,0,.25);letter-spacing:.12em}}
.hero{{color:#fff;font:700 3.6rem Georgia,'Times New Roman',serif;text-align:center;
margin-top:22vh;letter-spacing:.02em}}
.sub{{color:#E1E6FA;text-align:center;font-size:1.15rem;margin:.6rem 0 1.8rem}}
.formtitle{{color:#fff;font:700 2.2rem Georgia,serif;text-align:center;
margin:12vh 0 1rem;letter-spacing:.05em}}
[data-testid="stForm"]{{background:rgba(10,12,36,.72);border:1px solid rgba(255,255,255,.25);
border-radius:6px;padding:1.5rem}}
</style>""", unsafe_allow_html=True)
    _, *links = st.columns([7, 1, 1, 1])
    for col, key, label in zip(links, ("home", "login", "signup"),
                               ("Home", "Log in", "Sign up")):
        col.button(label, key=f"nav_{key}", on_click=go, args=(key,), width="stretch")
    if page == "home":
        st.markdown('<div class="hero">WELCOME TO TICKETSENSE AI</div>'
                    '<div class="sub">Sort support tickets by team and urgency '
                    "in seconds.</div>", unsafe_allow_html=True)
        _, middle, _ = st.columns([2, 1, 2])
        middle.button("GET STARTED", key="cta", on_click=go, args=("signup",),
                      width="stretch")
        return
    _, middle, _ = st.columns([1, 1, 1])
    with middle:
        st.markdown('<div class="formtitle">'
                    + ("LOG IN" if page == "login" else "SIGN UP") + "</div>",
                    unsafe_allow_html=True)
        if page == "login":
            if "flash" in st.session_state:
                st.success(st.session_state.pop("flash"))
            with st.form("login"):
                name = st.text_input("Username")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Log in", type="primary", width="stretch"):
                    if login(name, password):
                        st.session_state.user = name.strip().lower()
                        st.rerun()
                    st.error("Wrong username or password.")
        else:
            with st.form("signup"):
                name = st.text_input("Choose a username")
                password = st.text_input("Choose a password (8+ characters)",
                                         type="password")
                if st.form_submit_button("Create account", type="primary",
                                         width="stretch"):
                    error = signup(name, password)
                    if error:
                        st.error(error)
                    else:
                        st.session_state.update(page="login",
                                                flash="Account created. Please log in.")
                        st.rerun()


if "user" not in st.session_state:
    welcome()
    st.stop()

if not MODEL_PATH.exists():
    st.error("No model found. Run `python train.py`, then reload this page.")
    st.stop()
model = st.cache_resource(load_model)()
history = st.session_state.setdefault("history", [])

EXAMPLES = {"Card declined": "My card keeps getting declined at checkout",
            "Reset link": "The reset link never arrives in my inbox",
            "Late parcel": "My package says delivered but nothing is at my door",
            "Complaint": "Your support agent was rude and I want to complain"}
with st.sidebar:
    st.header("🎫 TicketSense AI")
    st.write(f"Signed in as {st.session_state.user}")
    st.button("Log out", on_click=st.session_state.clear, width="stretch")
    page = st.radio("Menu", ["Sort a ticket", "History"])
    st.write("Try an example")
    for label, sample in EXAMPLES.items():
        st.button(label, on_click=st.session_state.update, kwargs={"ticket": sample},
                  width="stretch")


def card(column, title, value, style=""):
    column.markdown(f'<div class="card {style}">{title}<b>{escape(value)}</b></div>',
                    unsafe_allow_html=True)


if page == "Sort a ticket":
    st.title("Sort a ticket")
    text = st.text_area("Customer message", key="ticket", height=130,
                        placeholder="Type a ticket, or pick an example from the sidebar")
    if st.button("Sort ticket", type="primary"):
        if not text.strip():
            st.warning("Enter a message first.")
            st.stop()
        r = analyse(text, model)
        team = "Needs human review" if r["needs_review"] else r["category"]
        history.append({"Ticket": text, "Team": team, "Urgency": r["urgency"],
                        "Confidence": f"{r['confidence']:.0%}"})
        a, b, c = st.columns(3)
        card(a, "Team", team)
        card(b, "Urgency", r["urgency"], r["urgency"])
        card(c, "Confidence", f"{r['confidence']:.0%}")
        details = r["order_ids"] and "Order ID: " + ", ".join(r["order_ids"])
        for line in (details, r["products"] and "Product: " + ", ".join(r["products"]),
                     r["keywords"] and "Urgency words: " + ", ".join(r["keywords"])):
            if line:
                st.write(line)
        if not r["needs_review"]:
            st.subheader("Score for each team")
            st.bar_chart(pd.Series(r["probabilities"]), horizontal=True)
else:
    st.title("History")
    if not history:
        st.info("No tickets yet. Sort one and it will appear here.")
    else:
        df = pd.DataFrame(history)
        a, b, c = st.columns(3)
        card(a, "Tickets sorted", str(len(df)))
        card(b, "High urgency", str((df.Urgency == "High").sum()), "High")
        card(c, "Need review", str((df.Team == "Needs human review").sum()), "Medium")
        st.dataframe(df, hide_index=True, width="stretch")