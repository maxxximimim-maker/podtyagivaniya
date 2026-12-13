
import streamlit as st
import json
import os
import time
from datetime import datetime, date

# =========================
# НАСТРОЙКИ
# =========================

st.set_page_config(
    page_title="PULL UP CLUB",
    page_icon="💪",
    layout="centered"
)

DATA_FILE = "training_data.json"
REST_SECONDS = 105

LEAGUES = [
    ("🥉", "Бронза", 0),
    ("🥈", "Серебро", 100),
    ("🥇", "Золото", 250),
    ("💠", "Платина", 500),
    ("💎", "Алмаз", 900),
    ("👑", "Легенда", 1500),
]

ACHIEVEMENTS = [
    (1, "Первый шаг", "Первая тренировка"),
    (5, "Входим в ритм", "5 тренировок"),
    (10, "Постоянство", "10 тренировок"),
    (25, "Железная воля", "25 тренировок"),
    (50, "Машина", "50 тренировок"),
]

# =========================
# ДИЗАЙН
# =========================

st.markdown("""
<style>
.stApp {
    background: #080d18;
    color: #f3f5fa;
}
.block-container {
    max-width: 760px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}
h1, h2, h3 {
    color: #ffffff !important;
}
p, label, span {
    color: #cbd3e1;
}
div[data-testid="stMetric"] {
    background: #111b2d;
    border: 1px solid #263650;
    padding: 15px;
    border-radius: 14px;
}
div[data-testid="stMetricValue"] {
    color: #ffffff;
}
.stButton > button {
    width: 100%;
    border-radius: 12px;
    min-height: 46px;
    background: #2463eb;
    color: white;
    border: none;
    font-weight: 700;
}
.stButton > button:hover {
    background: #3978ff;
    color: white;
}
div[data-testid="stNumberInput"] input {
    background: #111b2d;
    color: white;
}
div[data-testid="stTabs"] button {
    color: #dce5f5;
}
.club-card {
    background: linear-gradient(135deg, #14233b, #101827);
    border: 1px solid #2b4265;
    border-radius: 18px;
    padding: 20px;
    margin: 10px 0;
}
.big-number {
    font-size: 38px;
    font-weight: 800;
    color: #69a0ff;
}
.small-muted {
    color: #8d9bb1;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# ДАННЫЕ
# =========================

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    return {"workouts": []}


def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.data, f, ensure_ascii=False, indent=2)


if "data" not in st.session_state:
    st.session_state.data = load_data()

if "sets" not in st.session_state:
    st.session_state.sets = []

if "active" not in st.session_state:
    st.session_state.active = False

if "rest_until" not in st.session_state:
    st.session_state.rest_until = 0

if "last_rest" not in st.session_state:
    st.session_state.last_rest = False

if "reps_input" not in st.session_state:
    st.session_state.reps_input = 5


# =========================
# СТАТИСТИКА
# =========================

workouts = st.session_state.data["workouts"]

total_reps = sum(w["total"] for w in workouts)
total_workouts = len(workouts)

best_workout = max(
    [w["total"] for w in workouts],
    default=0
)

xp = total_reps

current_league = LEAGUES[0]
next_league = None

for i, league in enumerate(LEAGUES):
    if xp >= league[2]:
        current_league = league
        if i + 1 < len(LEAGUES):
            next_league = LEAGUES[i + 1]

if next_league:
    progress = min(
        100,
        int((xp - current_league[2]) /
            (next_league[2] - current_league[2]) * 100)
    )
else:
    progress = 100


# =========================
# ШАПКА
# =========================

st.markdown("""
<div style="text-align:center; padding: 10px 0 20px;">
    <div style="font-size:42px;">💪</div>
    <div style="font-size:30px; font-weight:900; letter-spacing:2px;">
        PULL UP CLUB
    </div>
    <div style="color:#8293ad; letter-spacing:3px; font-size:11px;">
        YOUR ONLY COMPETITION IS YOU
    </div>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

col1.metric("Повторения", total_reps)
col2.metric("Тренировки", total_workouts)
col3.metric("Рекорд", best_workout)

st.markdown("---")

# =========================
# ВКЛАДКИ
# =========================

tab1, tab2, tab3 = st.tabs([
    "🏋️ Тренировка",
    "📈 Прогресс",
    "🏆 Лиги"
])

# =========================
# ТРЕНИРОВКА
# =========================

with tab1:

    st.subheader("Текущая тренировка")

    if not st.session_state.active:

        st.markdown("""
        <div class="club-card">
            <div style="font-size:22px; font-weight:800;">
                Готов к работе?
            </div>
            <div class="small-muted">
                Начни тренировку и запиши свои подходы.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("НАЧАТЬ ТРЕНИРОВКУ", type="primary"):
            st.session_state.active = True
            st.session_state.sets = []
            st.session_state.rest_until = 0
            st.rerun()

    else:

        st.markdown(
            f"**Подходов выполнено:** {len(st.session_state.sets)}"
        )

        current_total = sum(st.session_state.sets)

        st.markdown(
            f'<div class="big-number">{current_total}</div>'
            '<div class="small-muted">ПОВТОРЕНИЙ ЗА ТРЕНИРОВКУ</div>',
            unsafe_allow_html=True
        )

        st.markdown("---")

        # Таймер отдыха
        @st.fragment(run_every="1s")
        def rest_timer():
            remaining = int(
                st.session_state.rest_until - time.time()
            )

            if remaining > 0:
                minutes = remaining // 60
                seconds = remaining % 60

                st.markdown(
                    f"""
                    <div class="club-card" style="text-align:center;">
                        <div style="font-size:14px; color:#8da7d0;">
                            ВРЕМЯ ОТДЫХА
                        </div>
                        <div style="font-size:52px; font-weight:900;">
                            {minutes:02d}:{seconds:02d}
                        </div>
                        <div class="small-muted">
                            Восстановись перед следующим подходом
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            elif st.session_state.last_rest:
                st.success("Отдых окончен. Можно продолжать!")
                st.session_state.last_rest = False

        rest_timer()

        st.markdown("### Добавить подход")

        reps = st.number_input(
            "Количество повторений",
            min_value=1,
            max_value=200,
            value=st.session_state.reps_input,
            step=1,
            key="reps_input"
        )

        resting = time.time() < st.session_state.rest_until

        if st.button(
            "➕ ДОБАВИТЬ ПОДХОД",
            disabled=resting
        ):
            st.session_state.sets.append(int(reps))
            st.session_state.rest_until = time.time() + REST_SECONDS
            st.session_state.last_rest = True
            st.rerun()

        if st.session_state.sets:

            st.markdown("### Твои подходы")

            for i, value in enumerate(st.session_state.sets):
                a, b = st.columns([3, 1])
                a.markdown(f"**Подход {i + 1}**")
                b.markdown(f"**{value} раз**")

            if st.button("↩️ ОТМЕНИТЬ ПОСЛЕДНИЙ ПОДХОД"):
                st.session_state.sets.pop()
                st.session_state.rest_until = 0
                st.rerun()

        st.markdown("---")

        if st.button("🏁 ЗАВЕРШИТЬ ТРЕНИРОВКУ"):
            if not st.session_state.sets:
                st.warning("Сначала добавь хотя бы один подход.")
            else:
                workout = {
                    "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                    "sets": st.session_state.sets.copy(),
                    "total": sum(st.session_state.sets)
                }

                st.session_state.data["workouts"].append(workout)
                save_data()

                st.session_state.active = False
                st.session_state.sets = []
                st.session_state.rest_until = 0

                st.success("Тренировка сохранена! Отличная работа 💪")
                st.rerun()

        if st.button("❌ ОТМЕНИТЬ ТРЕНИРОВКУ"):
            st.session_state.active = False
            st.session_state.sets = []
            st.session_state.rest_until = 0
            st.rerun()


# =========================
# ПРОГРЕСС
# =========================

with tab2:

    st.subheader("Твоя история")

    if workouts:

        st.markdown("### Объём тренировок")

        chart_data = {
            "Тренировка": list(range(1, len(workouts) + 1)),
            "Повторения": [w["total"] for w in workouts]
        }

        st.line_chart(
            chart_data,
            x="Тренировка",
            y="Повторения"
        )

        st.markdown("### Последние тренировки")

        for i, workout in enumerate(reversed(workouts)):
            with st.container(border=True):
                st.markdown(
                    f"**Тренировка №{len(workouts) - i}**"
                )
                st.caption(workout["date"])
                st.markdown(
                    f"**{workout['total']} повторений**"
                )
                st.caption(
                    "Подходы: " + " / ".join(
                        str(x) for x in workout["sets"]
                    )
                )

        st.markdown("---")
        st.markdown("### Резервная копия")

        backup = json.dumps(
            st.session_state.data,
            ensure_ascii=False,
            indent=2
        )

        st.download_button(
            "⬇️ СКАЧАТЬ МОИ ДАННЫЕ",
            data=backup,
            file_name="pull_up_club_backup.json",
            mime="application/json"
        )

    else:
        st.info("Пока нет тренировок. Самое время начать!")

    st.markdown("---")
    st.markdown("### Восстановить данные")

    uploaded = st.file_uploader(
        "Загрузи ранее скачанную резервную копию",
        type=["json"]
    )

    if uploaded is not None:
        if st.button("ВОССТАНОВИТЬ ДАННЫЕ"):
            try:
                restored = json.load(uploaded)
                if "workouts" not in restored:
                    raise ValueError("Неверный формат файла")

                st.session_state.data = restored
                save_data()
                st.success("Данные восстановлены!")
                st.rerun()
            except Exception:
                st.error("Не удалось прочитать файл.")


# =========================
# ЛИГИ И НАГРАДЫ
# =========================

with tab3:

    st.subheader("Твоя лига")

    st.markdown(
        f"""
        <div class="club-card" style="text-align:center;">
            <div style="font-size:48px;">{current_league[0]}</div>
            <div style="font-size:27px; font-weight:900;">
                {current_league[1]}
            </div>
            <div class="small-muted">
                {xp} XP
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if next_league:
        st.markdown(
            f"**Следующая лига: {next_league[0]} {next_league[1]}**"
        )
        st.progress(progress / 100)
        st.caption(
            f"До следующей лиги осталось {next_league[2] - xp} XP"
        )
    else:
        st.success("Ты достиг высшей лиги!")

    st.markdown("---")
    st.markdown("### Все лиги")

    for icon, name, points in LEAGUES:
        if xp >= points:
            status = "✅ Открыта"
        else:
            status = f"🔒 {points} XP"

        st.markdown(
            f"**{icon} {name}** — {status}"
        )

    st.markdown("---")
    st.markdown("### Достижения")

    for target, name, description in ACHIEVEMENTS:
        unlocked = total_workouts >= target

        with st.container(border=True):
            if unlocked:
                st.markdown(f"🏅 **{name}**")
                st.caption(description)
                st.success("Получено")
            else:
                st.markdown(f"🔒 **{name}**")
                st.caption(description)
                st.progress(min(1.0, total_workouts / target))
                st.caption(
                    f"{total_workouts} из {target} тренировок"
                )

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#65748c; font-size:12px;">
        PULL UP CLUB · KEEP GETTING STRONGER
    </div>
    """,
    unsafe_allow_html=True
)
