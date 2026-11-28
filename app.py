import streamlit as st
import json
import time
import pandas as pd
import os
import streamlit.components.v1 as components

st.set_page_config(page_title="Quiz by Er. Divyang Prajapati", page_icon="🧪", layout="centered")

# --- 100% WORKING ANTI-CHEATING (TAB SWITCH) ---
components.html(
    """
    <script>
    var doc = window.parent.document;
    doc.addEventListener("visibilitychange", function() {
        if (doc.hidden) {
            // Tab change hote hi button dhoondo aur click karo
            var buttons = doc.querySelectorAll('button');
            for (var i = 0; i < buttons.length; i++) {
                if (buttons[i].innerText.includes("Submit Quiz")) {
                    buttons[i].click();
                    break;
                }
            }
        }
    });
    </script>
    """,
    height=0,
    width=0
)

@st.cache_data
def load_questions():
    with open("questions.json", "r", encoding="utf-8") as f:
        return json.load(f)

questions = load_questions()

# --- SESSION STATE INIT ---
if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "answers" not in st.session_state:
    st.session_state.answers = {}
if "start_time" not in st.session_state:
    st.session_state.start_time = time.time()
if "student_name" not in st.session_state:
    st.session_state.student_name = ""

# --- SIDEBAR: ADMIN DASHBOARD ---
with st.sidebar:
    st.header("🔐 Admin Login")
    admin_pass = st.text_input("Enter Admin Password", type="password")
    if admin_pass == "admin123":  # Aap ise change kar sakte hain
        st.success("Welcome Admin!")
        if os.path.exists("results.csv"):
            df = pd.read_csv("results.csv")
            st.write(f"Total Submissions: {len(df)}")
            st.dataframe(df)
            # Download button
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download All Results (CSV)",
                data=csv,
                file_name='quiz_results.csv',
                mime='text/csv',
            )
        else:
            st.info("No results yet.")

# --- MAIN APP ---
st.title("🧪 Food Technology Mastery Quiz")
st.markdown("### By Er. Divyang Prajapati")
st.markdown("**ASRB-NET / CSIR-NET / FSSAI TO-FSO Level**")
st.markdown(f"**Total Questions:** {len(questions)} | **Time Limit:** 60 minutes")
st.warning("⚠️ **ANTI-CHEATING ENABLED:** If you switch tabs or minimize the window, your quiz will be automatically submitted!")

# Timer
if not st.session_state.submitted:
    elapsed = int(time.time() - st.session_state.start_time)
    remaining = max(0, 3600 - elapsed)
    mins, secs = divmod(remaining, 60)
    st.info(f"⏱️ Time remaining: **{mins:02d}:{secs:02d}**")
    if remaining == 0:
        st.session_state.submitted = True
        st.rerun()

st.markdown("---")

# QUIZ FORM
if not st.session_state.submitted:
    with st.form("quiz_form"):
        st.session_state.student_name = st.text_input("Enter your Full Name / Roll No. (Required):")
        
        for q in questions:
            st.markdown(f"### Q{q['id']}. {q['question']}")
            st.caption(f"_{q['section']}_")
            choice = st.radio(
                "Choose one:",
                q["options"],
                key=f"q_{q['id']}",
                index=None,
                label_visibility="collapsed"
            )
            st.session_state.answers[q["id"]] = choice
            st.markdown("")
            
        submitted = st.form_submit_button("✅ Submit Quiz", use_container_width=True)
        
        if submitted:
            if not st.session_state.student_name:
                st.error("Please enter your name before submitting.")
            else:
                st.session_state.submitted = True
                st.rerun()

# RESULT PAGE & SAVING TO CSV
else:
    correct_count = 0
    wrong_count = 0
    unattempted = 0
    score = 0

    for q in questions:
        user_ans = st.session_state.answers.get(q["id"])
        if user_ans is None:
            unattempted += 1
        elif user_ans == q["answer"]:
            correct_count += 1
            score += 4
        else:
            wrong_count += 1
            score -= 1

    percentage = (correct_count/len(questions))*100

    # SAVE TO CSV
    if not st.session_state.get("saved_to_csv", False):
        result_data = {
            "Name": [st.session_state.student_name],
            "Score": [score],
            "Correct": [correct_count],
            "Wrong": [wrong_count],
            "Unattempted": [unattempted],
            "Percentage": [percentage],
            "Timestamp": [time.strftime("%Y-%m-%d %H:%M:%S")]
        }
        df_new = pd.DataFrame(result_data)
        
        if os.path.exists("results.csv"):
            df_new.to_csv("results.csv", mode='a', header=False, index=False)
        else:
            df_new.to_csv("results.csv", index=False)
            
        st.session_state.saved_to_csv = True

    # FINAL SCORE DISPLAY
    st.success(f"🎉 Quiz Submitted Successfully, {st.session_state.student_name}!")
    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Score", f"{score} / {len(questions)*4}")
    col2.metric("✅ Correct", correct_count)
    col3.metric("❌ Wrong", wrong_count)
    col4.metric("⚪ Unattempted", unattempted)

    st.markdown(f"### Percentage: **{percentage:.1f}%**")
    st.info("Your response has been recorded. Please review your answers and explanations below.")
    st.markdown("---")

    # --- DETAILED REVIEW (Correct Answers & Explanations) ---
    st.subheader("📋 Detailed Review (with explanations)")
    for q in questions:
        user_ans = st.session_state.answers.get(q["id"])
        
        # Color coding based on correct/wrong/unattempted
        if user_ans is None:
            icon = "⚪"
        elif user_ans == q["answer"]:
            icon = "✅"
        else:
            icon = "❌"

        with st.expander(f"{icon} Q{q['id']}. {q['question'][:80]}..."):
            st.markdown(f"**Question:** {q['question']}")
            st.markdown(f"**Your Answer:** `{user_ans if user_ans else 'Not Attempted'}`")
            st.markdown(f"**Correct Answer:** ✅ `{q['answer']}`")
            st.markdown(f"**Explanation:** {q['explanation']}")