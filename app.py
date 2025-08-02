# app.py
import streamlit as st
from planner_logic import generate_schedule
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from datetime import datetime

# Set page layout and title
st.set_page_config(page_title="AI Daily Planner", layout="wide")
st.title("📖 Daily Timetable Generator")

# Optional custom CSS
try:
    with open("styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    st.warning("Custom styles.css not found. Default style will be used.")

# Step 1: Time Inputs
wake = st.time_input("⏰ Wake Up Time", value=pd.to_datetime("08:30").time())
sleep = st.time_input("🌙 Sleep Time", value=pd.to_datetime("01:30").time())

# Step 2: Task Input
st.markdown("### 📋 Enter Your Tasks")
tasks = []

for i in range(5):  
    with st.expander(f"Task {i+1}"):
        name = st.text_input(f"📝 Task Name {i+1}", key=f"name_{i}")
        duration = st.slider("⏱️ Duration (minutes)", 15, 180, 60, key=f"duration_{i}")
        ttype = st.selectbox("📂 Task Type", ["Study", "Extra-curriculars", "Leisure", "Project"], key=f"type_{i}")
        priority = st.slider("⭐ Priority (1–5)", 1, 5, 3, key=f"priority_{i}")
        if name.strip():
            tasks.append({
                'name': name.strip(),
                'duration': duration,
                'type': ttype,
                'priority': priority
            })

# Step 3: Generate Schedule
if st.button("🪻 Generate My Timetable"):
    if not tasks:
        st.warning("⚠️ Please enter at least one task.")
    else:
        # Handle overnight sleep
        wake_dt = datetime.combine(datetime.today(), wake)
        sleep_dt = datetime.combine(datetime.today(), sleep)
        if sleep_dt <= wake_dt:
            sleep_dt += pd.Timedelta(days=1)

        total_required_time = sum(task['duration'] for task in tasks) + (len(tasks) - 1) * 10
        total_available_time = (sleep_dt - wake_dt).total_seconds() / 60

        st.markdown(f"🕒 **Available Time:** `{int(total_available_time)} minutes`")
        st.markdown(f"📝 **Required Time:** `{total_required_time} minutes` (including breaks)")

        if total_required_time > total_available_time:
            extra_needed = int(total_required_time - total_available_time)
            st.error(f"⚠️ Not enough time to schedule all tasks! You need **{extra_needed} more minutes**.")
        else:
            schedule = generate_schedule(wake.strftime("%H:%M"), sleep.strftime("%H:%M"), tasks)
            df = pd.DataFrame(schedule)

            if df.empty:
                st.warning("⚠️ No tasks could be scheduled within the available time.")
            else:
                st.success("✅ Here's your personalized schedule!")
                st.dataframe(df)

                # PIE CHART
                st.markdown("### 📊 Time Distribution (Pie Chart)")
                category_totals = df.groupby('type')['duration'].sum()
                fig, ax = plt.subplots()
                pastel_colors = ['#ffc0cb', '#dda0dd', '#ffb6c1', '#da70d6', '#d8bfd8']
                ax.pie(category_totals, labels=category_totals.index, autopct='%1.1f%%', startangle=90, colors=pastel_colors)
                ax.axis('equal')
                st.pyplot(fig)

                # GANTT STYLE TIMELINE
                st.markdown("### 🗓️ Task Timeline")
                gantt = px.timeline(
                    df,
                    x_start="start",
                    x_end="end",
                    y="task",
                    color="type",
                    color_discrete_sequence=pastel_colors,
                    title="Your Daily Task Timeline"
                )
                gantt.update_yaxes(categoryorder="total ascending")
                st.plotly_chart(gantt)

                # DOWNLOAD
                st.download_button("📥 Download Schedule", data=df.to_csv(index=False), file_name="AI_Timetable.csv", mime="text/csv")
