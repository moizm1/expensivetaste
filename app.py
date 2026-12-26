import base64
import datetime
import html
import math

import altair as alt
import pandas as pd
import streamlit as st

import food as fb  # your existing food.py (must be in the same folder)

st.set_page_config(page_title="Food Budget", page_icon="🥗", layout="wide")

TEAL, BLUE, AMBER, RED, GREEN = "#2DD4A7", "#7C9CFF", "#FFB84D", "#FF6B6B", "#4ADE80"

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp {font-family: 'Inter', sans-serif;}
.block-container {padding-top: 4rem; max-width: 1100px;}
#MainMenu, footer {visibility: hidden;}
h1 {font-weight: 800; letter-spacing: -0.02em;}

.hero {
  background: linear-gradient(135deg, #12332f 0%, #14213d 55%, #1b1740 100%);
  border: 1px solid #243041; border-radius: 20px; padding: 26px 30px; margin-bottom: 8px;
}
.hero .hello {font-size: 2rem; font-weight: 800; letter-spacing: -0.02em; color: #F4F8FB;}
.hero .hline {font-size: 1.05rem; color: #BFD0E0; margin-top: 6px;}
.hero .hdate {font-size: 0.8rem; color: #7F93A8; text-transform: uppercase; letter-spacing: .12em; margin-top: 14px;}

.ringcard {
  background: #111821; border: 1px solid #1F2A38; border-radius: 18px;
  padding: 20px 12px 18px; text-align: center; transition: transform .15s, border-color .15s;
}
.ringcard:hover {transform: translateY(-3px); border-color: #34506b;}
.ringcard img {width: 136px; height: 136px;}
.ringcard .rlabel {color: #8B98A9; font-size: .75rem; text-transform: uppercase; letter-spacing: .1em; margin-top: 6px;}
.ringcard .rvalue {font-size: 1.7rem; font-weight: 800; color: #F4F8FB; line-height: 1.2;}
.ringcard .rsub {color: #8B98A9; font-size: .85rem;}

.pills {display: flex; gap: 10px; flex-wrap: wrap; margin: 14px 0 4px;}
.pill {background: #111821; border: 1px solid #1F2A38; border-radius: 999px; padding: 6px 14px; color: #BFD0E0; font-size: .85rem;}
.pill b {color: #F4F8FB;}

.sec {display: flex; align-items: baseline; gap: 12px; margin: 30px 0 10px;}
.sec h3 {margin: 0; padding: 0; font-weight: 700 !important; font-size: 1.35rem !important; color: #F4F8FB;}
.sec span {color: #7F93A8; font-size: .85rem;}

.rankbox {background: #111821; border: 1px solid #1F2A38; border-radius: 18px; padding: 8px 18px;}
.rank {display: grid; grid-template-columns: 34px 1.4fr 2fr 110px; gap: 14px; align-items: center; padding: 12px 0; border-bottom: 1px solid #1A2330;}
.rank:last-child {border-bottom: none;}
.rank .rk {width: 28px; height: 28px; border-radius: 50%; background: #1A2330; color: #8B98A9; font-weight: 700; font-size: .8rem; display: flex; align-items: center; justify-content: center;}
.rank.best .rk {background: linear-gradient(135deg, #2DD4A7, #7C9CFF); color: #08110f;}
.rank .rname {font-weight: 600; color: #E6EDF3;}
.rank .rname small {display: block; font-weight: 400; color: #7F93A8; font-size: .75rem;}
.badge {display: inline-block; margin-left: 8px; padding: 2px 8px; border-radius: 999px; font-size: .65rem; font-weight: 700; background: rgba(45,212,167,.15); color: #2DD4A7; letter-spacing: .06em; text-transform: uppercase; vertical-align: middle;}
.rbar {height: 8px; background: #1A2330; border-radius: 999px; overflow: hidden;}
.rbar div {height: 100%; border-radius: 999px; background: linear-gradient(90deg, #2DD4A7, #7C9CFF);}
.rank .rnum {text-align: right; font-weight: 700; color: #F4F8FB;}
.rank .rnum span {color: #7F93A8; font-weight: 400; font-size: .75rem;}

.card {background:#111821; border:1px solid #1F2A38; border-radius:16px; padding:18px 20px;}
.card .label {color:#8B98A9; font-size:0.75rem; text-transform:uppercase; letter-spacing:.1em;}
.card .value {font-size:1.8rem; font-weight:800; color:#F4F8FB; line-height:1.25;}
.card .sub {color:#8B98A9; font-size:0.85rem;}

[data-testid="stSidebar"] {border-right: 1px solid #1A2330;}
.stButton > button {border-radius: 10px; font-weight: 600;}
</style>
""",
    unsafe_allow_html=True,
)

DEFAULT_GOALS = {"calories": 2200.0, "protein": 150.0, "cost": 12.0}

FIELDS = {
    "Name": "name",
    "Container price ($)": "container_price",
    "Container amount": "container_amount",
    "Label serving": "label_serving",
    "Calories (per label serving)": "calories",
    "Protein (per label serving)": "protein",
    "Carbs (per label serving)": "carbs",
    "Fats (per label serving)": "fats",
}


# ---------- small helpers ----------
def card(label, value, sub=""):
    st.markdown(
        f'<div class="card"><div class="label">{label}</div>'
        f'<div class="value">{value}</div><div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def section(title, sub=""):
    st.markdown(
        f'<div class="sec"><h3>{title}</h3><span>{sub}</span></div>', unsafe_allow_html=True
    )


def ring(label, frac, big, sub, color):
    """A circular gauge, drawn as an SVG image."""
    r = 52
    c = 2 * math.pi * r
    dash = c * max(0.0, min(frac, 1.0))
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
        f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="#1E2733" stroke-width="10"/>'
        f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="{color}" stroke-width="10" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {c:.1f}" transform="rotate(-90 60 60)"/>'
        '<text x="60" y="67" text-anchor="middle" fill="#E6EDF3" font-size="22" '
        f'font-weight="700" font-family="Inter, Arial, sans-serif">{frac * 100:.0f}%</text></svg>'
    )
    uri = base64.b64encode(svg.encode()).decode()
    return (
        f'<div class="ringcard"><img src="data:image/svg+xml;base64,{uri}"/>'
        f'<div class="rlabel">{label}</div><div class="rvalue">{big}</div>'
        f'<div class="rsub">{sub}</div></div>'
    )


def flash(message):
    """Show a message after the next rerun."""
    st.session_state["flash"] = message
    st.rerun()


def show_flash():
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def food_table():
    """One row per food with cost-per-serving and cost-per-protein."""
    rows = []
    for f in fb.load_foods():
        serving_cost = f.container_price / f.container_amount * f.label_serving
        row = {
            "Food": f.name,
            "Container $": f.container_price,
            "Serving $": serving_cost,
            "Protein (g/serving)": f.protein,
            "Calories (/serving)": f.calories,
            "$ per 10 g protein": None,
            "Protein per $ (g)": None,
        }
        if f.protein > 0 and serving_cost > 0:
            row["$ per 10 g protein"] = serving_cost / f.protein * 10
            row["Protein per $ (g)"] = f.protein / serving_cost
        rows.append(row)
    return pd.DataFrame(rows)


def greeting():
    hour = datetime.datetime.now().hour
    if hour < 12:
        return "Good morning ☀️"
    if hour < 18:
        return "Good afternoon 🌤️"
    return "Good evening 🌙"


# ---------- pages ----------
def page_dashboard():
    show_flash()
    top_left, top_right = st.columns([3, 1])
    with top_right:
        day = st.date_input("Day", value=datetime.date.today())
    day_str = str(day)
    totals = fb.daily_totals(day_str)
    goals = fb.load_goals()

    if goals is None:
        summary = "Set your goals on the Goals page to see how the day stacks up."
    else:
        cost_left = goals["cost"] - totals["cost"]
        prot_left = goals["protein"] - totals["protein"]
        budget_txt = f"${cost_left:.2f} left in budget" if cost_left >= 0 else f"${-cost_left:.2f} over budget"
        prot_txt = f"{prot_left:.0f} g protein to go" if prot_left > 0 else "protein goal hit 🎉"
        summary = f"{budget_txt} · {prot_txt}"
    with top_left:
        st.markdown(
            f'<div class="hero"><div class="hello">{greeting()}</div>'
            f'<div class="hline">{summary}</div>'
            f'<div class="hdate">{day:%A, %B %d, %Y}</div></div>',
            unsafe_allow_html=True,
        )

    # --- rings ---
    def frac(key):
        return totals[key] / goals[key] if goals and goals[key] > 0 else 0.0

    cal_over = bool(goals) and totals["calories"] > goals["calories"]
    cost_over = bool(goals) and totals["cost"] > goals["cost"]
    prot_hit = bool(goals) and totals["protein"] >= goals["protein"]

    r1, r2, r3 = st.columns(3)
    with r1:
        sub = f"of {goals['calories']:.0f} goal" if goals else "no goal set"
        st.markdown(ring("Calories", frac("calories"), f"{totals['calories']:.0f}", sub, RED if cal_over else TEAL), unsafe_allow_html=True)
    with r2:
        sub = f"of {goals['protein']:.0f} g goal" if goals else "no goal set"
        st.markdown(ring("Protein", frac("protein"), f"{totals['protein']:.0f} g", sub, GREEN if prot_hit else BLUE), unsafe_allow_html=True)
    with r3:
        sub = f"of ${goals['cost']:.2f} budget" if goals else "no budget set"
        st.markdown(ring("Spent", frac("cost"), f"${totals['cost']:.2f}", sub, RED if cost_over else AMBER), unsafe_allow_html=True)

    st.markdown(
        f'<div class="pills"><div class="pill">Carbs <b>{totals["carbs"]:.0f} g</b></div>'
        f'<div class="pill">Fats <b>{totals["fats"]:.0f} g</b></div></div>',
        unsafe_allow_html=True,
    )

    # --- ranking ---
    section("Best protein for your money", "dollars per 10 g of protein, lowest first")
    df = food_table()
    ranked = pd.DataFrame()
    if not df.empty:
        ranked = df.dropna(subset=["$ per 10 g protein"]).sort_values("$ per 10 g protein")
    if ranked.empty:
        st.info("Add foods with protein on the Foods page to see the ranking.")
    else:
        best = ranked["Protein per $ (g)"].max()
        rows = ""
        for i, (_, row) in enumerate(ranked.head(8).iterrows(), start=1):
            width = row["Protein per $ (g)"] / best * 100
            badge = '<span class="badge">best value</span>' if i == 1 else ""
            rows += (
                f'<div class="rank{" best" if i == 1 else ""}"><div class="rk">{i}</div>'
                f'<div class="rname">{html.escape(str(row["Food"]))}{badge}'
                f'<small>{row["Protein per $ (g)"]:.1f} g protein per $ · ${row["Serving $"]:.2f} / serving</small></div>'
                f'<div class="rbar"><div style="width:{width:.0f}%"></div></div>'
                f'<div class="rnum">${row["$ per 10 g protein"]:.2f}<span> /10 g</span></div></div>'
            )
        st.markdown(f'<div class="rankbox">{rows}</div>', unsafe_allow_html=True)

    # --- logged ---
    section("Logged", day_str)
    entries = fb.load_log().get(day_str, [])
    if not entries:
        st.caption("Nothing logged for this day yet. Head to Log food to add something.")
    for i, e in enumerate(entries):
        a, b, c, d = st.columns([4, 2, 5, 1])
        a.markdown(f"**{e['name']}**")
        b.write(f"{e['amount']:g}")
        c.write(f"{e['calories']:.0f} cal · {e['protein']:.0f} g protein · ${e['cost']:.2f}")
        if d.button("✕", key=f"rm_{day_str}_{i}"):
            fb.remove_entry(i, day_str)
            st.rerun()


def page_log():
    st.title("Log food")
    foods = fb.load_foods()
    if not foods:
        st.info("No foods saved yet. Add one on the Foods page first.")
        return

    c1, c2, c3 = st.columns([3, 2, 2])
    name = c1.selectbox("Food", [f.name for f in foods])
    amount = c2.number_input("Amount", min_value=0.0, value=1.0, step=1.0)
    day = c3.date_input("Day", value=datetime.date.today())

    food = next(f for f in foods if f.name == name)
    st.caption(
        f"Label serving: {food.label_serving:g} · Container: {food.container_amount:g} "
        "(use the same unit you entered when you added the food)"
    )

    if amount > 0:
        p = food.portion_values(amount)
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            card("Calories", f"{p['calories']:.0f}")
        with m2:
            card("Protein", f"{p['protein']:.1f} g")
        with m3:
            card("Carbs / Fats", f"{p['carbs']:.0f} / {p['fats']:.0f}")
        with m4:
            card("Cost", f"${p['cost']:.2f}")

        st.write("")
        if st.button("Log it", type="primary"):
            fb.log_food(name, amount, str(day))
            st.success(f"Logged {amount:g} of {name} on {day}")


def page_foods():
    st.title("Foods")
    show_flash()
    tab_all, tab_add, tab_edit, tab_del = st.tabs(["All foods", "Add", "Edit", "Delete"])
    foods = fb.load_foods()

    with tab_all:
        df = food_table()
        if df.empty:
            st.info("No foods saved yet.")
        else:
            st.dataframe(
                df,
                hide_index=True,
                width="stretch",
                column_config={
                    "Container $": st.column_config.NumberColumn(format="$%.2f"),
                    "Serving $": st.column_config.NumberColumn(format="$%.2f"),
                    "$ per 10 g protein": st.column_config.NumberColumn(format="$%.2f"),
                    "Protein per $ (g)": st.column_config.NumberColumn(format="%.1f"),
                },
            )

    with tab_add:
        with st.form("add_food", clear_on_submit=True):
            name = st.text_input("Name")
            a, b, c = st.columns(3)
            price = a.number_input("Container price ($)", min_value=0.0, step=0.01, format="%.2f")
            amount = b.number_input("Container amount", min_value=0.0, step=1.0)
            serving = c.number_input("Label serving", min_value=0.0, step=1.0)
            d, e, f_, g = st.columns(4)
            calories = d.number_input("Calories", min_value=0.0, step=1.0)
            protein = e.number_input("Protein (g)", min_value=0.0, step=0.5)
            carbs = f_.number_input("Carbs (g)", min_value=0.0, step=0.5)
            fats = g.number_input("Fats (g)", min_value=0.0, step=0.5)
            st.caption("Macros are for one label serving. Container amount and label serving must use the same unit.")
            submitted = st.form_submit_button("Save food", type="primary")
        if submitted:
            name = name.strip()
            if not name:
                st.error("Give the food a name.")
            elif any(f.name == name for f in foods):
                st.error("A food with that name already exists.")
            elif amount <= 0 or serving <= 0:
                st.error("Container amount and label serving must be above 0.")
            else:
                fb.add_food(fb.Food(name, price, amount, serving, calories, protein, carbs, fats))
                flash(f"Saved {name}")

    with tab_edit:
        if not foods:
            st.info("Nothing to edit yet.")
        else:
            target = st.selectbox("Food", [f.name for f in foods], key="edit_food")
            label = st.selectbox("What to change", list(FIELDS.keys()))
            key = FIELDS[label]
            if key == "name":
                new_value = st.text_input("New name")
            else:
                new_value = st.number_input("New value", min_value=0.0, step=0.01, format="%.2f")
            if st.button("Update", type="primary"):
                if key == "name" and not new_value.strip():
                    st.error("Name can't be empty.")
                else:
                    fb.update_element(target, key, new_value.strip() if key == "name" else new_value)
                    flash(f"Updated {label.lower()} for {target}")

    with tab_del:
        if not foods:
            st.info("Nothing to delete yet.")
        else:
            target = st.selectbox("Food", [f.name for f in foods], key="del_food")
            sure = st.checkbox("Yes, delete it")
            if st.button("Delete") and sure:
                fb.delete_food(target)
                flash(f"Deleted {target}")
            st.caption("Past log entries keep their own copy of the numbers, so history isn't affected.")


def page_goals():
    st.title("Goals")
    show_flash()
    goals = fb.load_goals() or DEFAULT_GOALS
    with st.form("goals"):
        calories = st.number_input("Daily calories", min_value=0.0, value=float(goals["calories"]), step=50.0)
        protein = st.number_input("Daily protein (g)", min_value=0.0, value=float(goals["protein"]), step=5.0)
        cost = st.number_input("Daily food budget ($)", min_value=0.0, value=float(goals["cost"]), step=0.5)
        saved = st.form_submit_button("Save goals", type="primary")
    if saved:
        fb.save_goals({"calories": calories, "protein": protein, "cost": cost})
        flash("Goals saved")


def bar_chart(df, col, color, goal=None, title=""):
    data = df[[col]].reset_index()
    data["date"] = pd.to_datetime(data["date"])
    bars = (
        alt.Chart(data)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, color=color)
        .encode(
            x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %d")),
            y=alt.Y(f"{col}:Q", title=title),
            tooltip=[alt.Tooltip("date:T", format="%b %d"), alt.Tooltip(f"{col}:Q", format=",.2f")],
        )
    )
    chart = bars
    if goal:
        rule = (
            alt.Chart(pd.DataFrame({"goal": [goal]}))
            .mark_rule(color="#E6EDF3", strokeDash=[6, 4], opacity=0.7)
            .encode(y="goal:Q")
        )
        chart = bars + rule
    st.altair_chart(chart.properties(height=260), width="stretch")


def page_history():
    st.title("History")
    n = st.radio("Range", [7, 14, 30], horizontal=True, format_func=lambda x: f"Last {x} days")
    today = datetime.date.today()
    days = [today - datetime.timedelta(days=i) for i in range(n - 1, -1, -1)]
    rows = [fb.daily_totals(str(d)) for d in days]
    df = pd.DataFrame(rows).set_index("date")
    logged = df[df["calories"] > 0]

    if logged.empty:
        st.info("Nothing logged in this range yet.")
        return

    a, b, c = st.columns(3)
    with a:
        card("Avg calories", f"{logged['calories'].mean():.0f}", f"{len(logged)} days logged")
    with b:
        card("Avg protein", f"{logged['protein'].mean():.0f} g")
    with c:
        card("Total spent", f"${df['cost'].sum():.2f}", f"avg ${logged['cost'].mean():.2f} / day")

    goals = fb.load_goals() or {}
    st.write("")
    t1, t2, t3 = st.tabs(["Spending", "Protein", "Calories"])
    with t1:
        bar_chart(df, "cost", AMBER, goals.get("cost"), "Dollars")
    with t2:
        bar_chart(df, "protein", BLUE, goals.get("protein"), "Grams")
    with t3:
        bar_chart(df, "calories", TEAL, goals.get("calories"), "Calories")
    if goals:
        st.caption("The dashed line is your daily goal.")


PAGES = {
    "Dashboard": page_dashboard,
    "Log food": page_log,
    "Foods": page_foods,
    "Goals": page_goals,
    "History": page_history,
}

st.sidebar.title("🥗 Food Budget")
choice = st.sidebar.radio("Go to", list(PAGES.keys()), label_visibility="collapsed")
PAGES[choice]()
