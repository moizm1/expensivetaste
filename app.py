import datetime

import pandas as pd
import streamlit as st

import food as fb  # your existing food.py (must be in the same folder)

st.set_page_config(page_title="Food Budget", page_icon="🥗", layout="wide")

st.markdown(
    """
<style>
.block-container {padding-top: 2.2rem; max-width: 1100px;}
.card {background:#141A22; border:1px solid #243041; border-radius:14px; padding:18px 20px;}
.card .label {color:#8B98A9; font-size:0.78rem; text-transform:uppercase; letter-spacing:.08em;}
.card .value {font-size:1.9rem; font-weight:700; color:#E6EDF3; line-height:1.25;}
.card .sub {color:#8B98A9; font-size:0.85rem;}
h1, h2, h3 {letter-spacing:-0.01em;}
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


# ---------- pages ----------
def page_dashboard():
    st.title("Today")
    show_flash()

    day = st.date_input("Day", value=datetime.date.today())
    day_str = str(day)
    totals = fb.daily_totals(day_str)
    goals = fb.load_goals()

    c1, c2, c3 = st.columns(3)
    with c1:
        sub = f"of {goals['calories']:.0f}" if goals else ""
        card("Calories", f"{totals['calories']:.0f}", sub)
    with c2:
        sub = f"of {goals['protein']:.0f} g" if goals else ""
        card("Protein", f"{totals['protein']:.0f} g", sub)
    with c3:
        sub = f"of ${goals['cost']:.2f}" if goals else ""
        card("Spent", f"${totals['cost']:.2f}", sub)

    st.write("")
    st.subheader("Progress")
    if goals is None:
        st.info("No goals yet. Set them on the Goals page.")
    else:
        for key, label in [("calories", "Calories"), ("protein", "Protein"), ("cost", "Budget")]:
            total, goal = totals[key], goals[key]
            if goal <= 0:
                continue
            left = goal - total
            if key == "protein":
                note = f"{left:.0f} g to go" if left > 0 else f"{-left:.0f} g over goal"
            elif key == "cost":
                note = f"${left:.2f} left" if left >= 0 else f"${-left:.2f} over budget"
            else:
                note = f"{left:.0f} left" if left >= 0 else f"{-left:.0f} over"
            st.progress(min(total / goal, 1.0), text=f"{label}: {note}")

    st.write("")
    st.subheader("Best protein for your money")
    df = food_table()
    ranked = pd.DataFrame()
    if not df.empty:
        ranked = df.dropna(subset=["$ per 10 g protein"]).sort_values("$ per 10 g protein")
    if ranked.empty:
        st.info("Add foods with protein on the Foods page to see the ranking.")
    else:
        st.dataframe(
            ranked[["Food", "$ per 10 g protein", "Protein per $ (g)", "Serving $", "Container $"]],
            hide_index=True,
            width="stretch",
            column_config={
                "$ per 10 g protein": st.column_config.NumberColumn(format="$%.2f"),
                "Protein per $ (g)": st.column_config.NumberColumn(format="%.1f g"),
                "Serving $": st.column_config.NumberColumn(format="$%.2f"),
                "Container $": st.column_config.NumberColumn(format="$%.2f"),
            },
        )
        st.caption("Lower is better. Based on one label serving of each food.")

    st.write("")
    st.subheader("Logged")
    entries = fb.load_log().get(day_str, [])
    if not entries:
        st.caption("Nothing logged for this day yet.")
    for i, e in enumerate(entries):
        a, b, c, d = st.columns([4, 2, 4, 1])
        a.write(f"**{e['name']}**")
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

    st.write("")
    st.subheader("Spending")
    st.bar_chart(df["cost"])
    st.subheader("Protein")
    st.bar_chart(df["protein"])
    st.subheader("Calories")
    st.bar_chart(df["calories"])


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
