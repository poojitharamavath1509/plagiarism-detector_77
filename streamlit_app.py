
import streamlit as st
import pandas as pd
from main import manager, Submission, Checker, get_results

st.set_page_config(page_title="Plagiarism Detector", layout="wide")

st.title("Assignment Plagiarism Detector")
st.write("Detect similarity between student assignments.")

menu = st.sidebar.selectbox(
    "Select Option",
    ["Dashboard", "Add Submission", "View Submissions",
     "Compare Two", "Compare All"]
)

if menu == "Dashboard":
    results = get_results()

    st.metric("Total Submissions", len(manager.items))
    st.metric("Comparison Pairs", len(results))
    st.metric("High Risk Pairs", sum(r[4] == "HIGH" for r in results))

elif menu == "Add Submission":
    roll = st.text_input("Roll Number")
    name = st.text_input("Student Name")
    subject = st.text_input("Subject")
    text = st.text_area("Assignment Text")

    file = st.file_uploader("Upload TXT file", type=["txt"])

    if file:
        text = file.getvalue().decode("utf-8-sig")

    if st.button("Add Submission"):
        if not all([roll.strip(), name.strip(), subject.strip(), text.strip()]):
            st.warning("Fill all fields.")
        elif roll.strip() in manager.items:
            st.error("Roll number already exists.")
        else:
            manager.items[roll.strip()] = Submission(
                roll.strip(), name.strip(), subject.strip(), text.strip()
            )
            manager.save()
            st.success("Submission added successfully!")
            st.rerun()

elif menu == "View Submissions":
    if manager.items:
        data = [
            {"Roll No": s.roll_no, "Name": s.name,
             "Subject": s.subject, "Date": s.date}
            for s in manager.items.values()
        ]
        st.dataframe(pd.DataFrame(data), use_container_width=True)
    else:
        st.info("No submissions found.")

elif menu == "Compare Two":
    submissions = list(manager.items.values())

    if len(submissions) >= 2:
        options = {
            f"{s.roll_no} - {s.name} ({s.subject})": s
            for s in submissions
        }

        names = list(options.keys())
        first = st.selectbox("First Student", names)
        second = st.selectbox("Second Student", names, index=1)

        if st.button("Check Similarity"):
            a, b = options[first], options[second]

            if a.roll_no == b.roll_no:
                st.warning("Select two different students.")
            elif a.subject.lower() != b.subject.lower():
                st.warning("Select students from the same subject.")
            else:
                score = Checker.similarity(a.text, b.text)
                st.metric("Similarity", f"{score}%")
                st.write("Level:", Checker.level(score))
                st.write("Common Sentences:")
                st.write(list(Checker.common_sentences(a.text, b.text)))
    else:
        st.info("Add at least two submissions.")

elif menu == "Compare All":
    results = get_results()

    if results:
        df = pd.DataFrame(
            results,
            columns=["Roll 1", "Roll 2", "Subject", "Similarity %", "Level"]
        )
        st.dataframe(df, use_container_width=True)
        st.download_button(
            "Download Report",
            df.to_csv(index=False),
            "report.csv",
            "text/csv"
        )
    else:
        st.info("Need two submissions in the same subject.")
