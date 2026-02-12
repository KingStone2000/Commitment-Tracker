import streamlit as st
from datetime import datetime, timedelta
import json
import os
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="60-Day Commitment Tracker",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Space+Mono:wght@400;700&display=swap');

    /* Main container */
    .main {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        color: white;
    }

    /* Headers */
    h1 {
        font-family: 'Instrument Serif', Georgia, serif !important;
        font-size: 4rem !important;
        font-weight: 400 !important;
        letter-spacing: -0.02em !important;
        background: linear-gradient(135deg, #ff6b6b 0%, #feca57 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 10px !important;
    }

    h2, h3 {
        font-family: 'Instrument Serif', Georgia, serif !important;
        color: white !important;
    }

    /* Subtitle */
    .subtitle {
        text-align: center;
        font-family: 'Space Mono', monospace;
        font-size: 1.2rem;
        opacity: 0.7;
        letter-spacing: 0.05em;
        margin-bottom: 50px;
    }

    /* Stats cards */
    .stat-card {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.1) 0%, rgba(255, 107, 107, 0.05) 100%);
        border: 1px solid rgba(255, 107, 107, 0.3);
        border-radius: 16px;
        padding: 25px;
        text-align: center;
        margin-bottom: 20px;
    }

    .stat-value {
        font-family: 'Space Mono', monospace;
        font-size: 3rem;
        font-weight: 700;
        color: #ff6b6b;
        margin-bottom: 10px;
    }

    .stat-label {
        font-family: 'Space Mono', monospace;
        font-size: 0.9rem;
        opacity: 0.7;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }

    /* Calendar day */
    .calendar-day {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 16px 12px;
        text-align: center;
        margin: 6px;
        cursor: pointer;
        transition: all 0.3s ease;
        min-width: 90px;
    }

    .calendar-day:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 20px rgba(255, 107, 107, 0.3);
    }

    .calendar-day.completed {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        border: 2px solid transparent;
    }

    .calendar-day.today {
        background: linear-gradient(135deg, rgba(254, 202, 87, 0.3) 0%, rgba(254, 202, 87, 0.2) 100%);
        border: 2px solid #feca57;
    }

    .calendar-day.future {
        opacity: 0.3;
        cursor: not-allowed;
    }

    /* Task item */
    .task-item {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 12px;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 18px;
        font-family: 'Space Mono', monospace;
        font-weight: 700;
        font-size: 1.1rem;
        width: 100%;
        transition: all 0.3s;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 30px rgba(255, 107, 107, 0.5);
    }

    /* Remove Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Text inputs */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 8px;
        color: white;
        font-family: 'Space Mono', monospace;
    }

    /* Streamlit default text color */
    p, label, span {
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# Data file path
DATA_FILE = Path("tracker_data.json")

# Initialize session state
if 'tasks' not in st.session_state:
    st.session_state.tasks = [
        'Meditate for 10 min',
        'Drink 8 glasses of water',
        'Read 20 pages (non-fiction)',
        '30 minutes of physical activity',
        'Journal one positive memory'
    ]

if 'completed_days' not in st.session_state:
    st.session_state.completed_days = {}

if 'selected_date' not in st.session_state:
    st.session_state.selected_date = datetime.now().date()


# Load data from file
def load_data():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                st.session_state.tasks = data.get('tasks', st.session_state.tasks)
                st.session_state.completed_days = data.get('completed_days', {})
        except Exception as e:
            st.error(f"Error loading data: {e}")


# Save data to file
def save_data():
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump({
                'tasks': st.session_state.tasks,
                'completed_days': st.session_state.completed_days
            }, f)
    except Exception as e:
        st.error(f"Error saving data: {e}")


# Load data on startup
load_data()


# Helper functions
def get_dates():
    start_date = datetime.now().date()
    return [start_date + timedelta(days=i) for i in range(60)]


def is_today(date):
    return date == datetime.now().date()


def is_future(date):
    return date > datetime.now().date()


def calculate_stats():
    today = datetime.now().date()
    start_date = datetime.now().date()

    completed_count = 0
    current_streak = 0
    streak_broken = False

    for i in range(60):
        date = start_date + timedelta(days=i)
        date_key = date.isoformat()

        if date <= today:
            if st.session_state.completed_days.get(date_key, False):
                completed_count += 1
                if not streak_broken:
                    current_streak += 1
            elif date < today:
                streak_broken = True

    days_elapsed = min(60, (today - start_date).days + 1)
    percentage = round((completed_count / days_elapsed) * 100) if days_elapsed > 0 else 0

    return {
        'streak': current_streak,
        'total_days': completed_count,
        'percentage': percentage
    }


def toggle_day_complete(date):
    if is_future(date):
        return

    date_key = date.isoformat()
    if date_key in st.session_state.completed_days:
        del st.session_state.completed_days[date_key]
    else:
        st.session_state.completed_days[date_key] = True

    save_data()
    st.rerun()


def add_task(task):
    if task.strip():
        st.session_state.tasks.append(task.strip())
        save_data()
        st.rerun()


def remove_task(index):
    st.session_state.tasks.pop(index)
    save_data()
    st.rerun()


# Main app
st.markdown("<h1>60-Day Commitment Tracker</h1>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Build lasting habits, one day at a time</div>", unsafe_allow_html=True)

# Calculate stats
stats = calculate_stats()

# Stats Dashboard
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-value">{stats['streak']}</div>
        <div class="stat-label">Day Streak 🔥</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stat-card" style="background: linear-gradient(135deg, rgba(254, 202, 87, 0.1) 0%, rgba(254, 202, 87, 0.05) 100%); border-color: rgba(254, 202, 87, 0.3);">
        <div class="stat-value" style="color: #feca57;">{stats['total_days']}</div>
        <div class="stat-label">Days Completed</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="stat-card" style="background: linear-gradient(135deg, rgba(72, 219, 251, 0.1) 0%, rgba(72, 219, 251, 0.05) 100%); border-color: rgba(72, 219, 251, 0.3);">
        <div class="stat-value" style="color: #48dbfb;">{stats['percentage']}%</div>
        <div class="stat-label">Success Rate</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main content
col_left, col_right = st.columns([2, 1])

with col_left:
    st.markdown("### 📅 The Next 60 Days")
    st.markdown(
        "<p style='opacity: 0.7; font-size: 0.9rem; margin-bottom: 20px;'>Click any day to toggle completion status</p>",
        unsafe_allow_html=True)

    # Calendar grid
    dates = get_dates()
    cols_per_row = 8

    for row_start in range(0, len(dates), cols_per_row):
        cols = st.columns(cols_per_row)
        for idx, date in enumerate(dates[row_start:row_start + cols_per_row]):
            with cols[idx]:
                date_key = date.isoformat()
                is_complete = st.session_state.completed_days.get(date_key, False)
                is_today_date = is_today(date)
                is_future_date = is_future(date)

                # Display date info
                weekday = date.strftime('%a').upper()
                day_num = date.day
                month = date.strftime('%b').upper()

                # Button to toggle
                if not is_future_date:
                    # Create visual indicator
                    status_emoji = "✓" if is_complete else "○"
                    button_label = f"{status_emoji} {day_num}"

                    # Determine button type based on state
                    if is_complete:
                        button_type = "primary"
                    else:
                        button_type = "secondary"

                    if st.button(
                            button_label,
                            key=f"day_{date}",
                            use_container_width=True,
                            type=button_type,
                            help=f"{weekday}, {month} {day_num} - Click to {'unmark' if is_complete else 'mark'} as complete"
                    ):
                        toggle_day_complete(date)
                        st.session_state.selected_date = date

                    # Show month below for context
                    st.markdown(
                        f"<div style='text-align: center; font-size: 0.7rem; opacity: 0.5; margin-top: -8px;'>{weekday[:2]}</div>",
                        unsafe_allow_html=True)
                else:
                    # Future dates - non-clickable
                    st.markdown(f"""
                    <div style="padding: 16px 12px; text-align: center; border-radius: 12px; background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.1); opacity: 0.3;">
                        <div style="font-size: 0.7rem; opacity: 0.7; margin-bottom: 4px;">{weekday}</div>
                        <div style="font-size: 1.6rem; font-weight: 700; font-family: 'Space Mono', monospace;">{day_num}</div>
                        <div style="font-size: 0.7rem; opacity: 0.6;">{month}</div>
                    </div>
                    """, unsafe_allow_html=True)

with col_right:
    st.markdown("### 📝 Daily Tasks")
    st.markdown(f"**{st.session_state.selected_date.strftime('%A, %B %d, %Y')}**")

    selected_date = st.session_state.selected_date

    if is_future(selected_date):
        st.info("📅 This day hasn't arrived yet")
    else:
        # Display tasks
        for idx, task in enumerate(st.session_state.tasks):
            st.markdown(f"""
            <div class="task-item">
                <div style="width: 24px; height: 24px; border-radius: 6px; background: rgba(255, 107, 107, 0.2); border: 2px solid #ff6b6b; display: flex; align-items: center; justify-content: center; flex-shrink: 0; float: left; margin-right: 12px;">
                    ✓
                </div>
                <span style="font-family: 'Space Mono', monospace;">{task}</span>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🗑️ Remove", key=f"remove_{idx}", help="Remove task"):
                remove_task(idx)

        # Add new task
        st.markdown("<br>", unsafe_allow_html=True)
        new_task = st.text_input("Add new task", key="new_task_input", placeholder="➕ Enter new task...",
                                 label_visibility="collapsed")

        col_add1, col_add2 = st.columns([3, 1])
        with col_add1:
            if st.button("Add Task", use_container_width=True, type="secondary", key="add_task_btn"):
                if new_task:
                    add_task(new_task)

        st.markdown("<br>", unsafe_allow_html=True)

        # Mark day complete button
        date_key = selected_date.isoformat()
        is_day_complete = st.session_state.completed_days.get(date_key, False)

        button_text = "✓ Day Completed!" if is_day_complete else "Mark Day Complete"
        if st.button(button_text, use_container_width=True, key="complete_day"):
            toggle_day_complete(selected_date)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align: center; opacity: 0.5; font-family: "Space Mono", monospace; font-size: 0.8rem;'>
    💪 Stay committed • Track progress • Build habits
</div>
""", unsafe_allow_html=True)