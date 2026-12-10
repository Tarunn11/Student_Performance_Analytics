
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3

st.title("Student Performance Analytics and Management")

df = pd.read_csv("studentRecord.csv")

required = ["Gender", "Hours_Studied", "Attendance", "Parental_Involvement", "Access_to_Resources", "Motivation_Level", "Exam_Score"]
missing = [col for col in required if col not in df.columns]

if missing:
    st.error("Missing columns: " + str(missing))
    st.stop()

if "Age" in df.columns:
    df = df.drop(columns=["Age"])

st.header("Dataset Information")

st.write("First 10 Records")
st.dataframe(df.head(10))

st.write("Dataset Information")
info = pd.DataFrame({"Column": df.columns, "Data Type": df.dtypes.astype(str), "Missing Values": df.isnull().sum().values})
st.dataframe(info)

st.write("Missing Values Before Handling")
st.dataframe(df.isnull().sum())

for col in df.columns:
    if pd.api.types.is_numeric_dtype(df[col]):
        df[col] = df[col].fillna(df[col].median())
    else:
        mode = df[col].mode()
        df[col] = df[col].fillna(mode.iloc[0] if not mode.empty else "Unknown")

st.write("Missing Values After Handling")
st.dataframe(df.isnull().sum())

st.header("NumPy Calculations")

scores = df["Exam_Score"].to_numpy()
hours = df["Hours_Studied"].to_numpy()

c1, c2, c3 = st.columns(3)
c1.metric("Mean", round(np.mean(scores), 2))
c2.metric("Median", round(np.median(scores), 2))
c3.metric("Standard Deviation", round(np.std(scores), 2))

c1, c2, c3 = st.columns(3)
c1.metric("Minimum Study Hours", np.min(hours))
c2.metric("Maximum Study Hours", np.max(hours))
c3.metric("Students Scoring Above 80", int(np.sum(scores > 80)))

df["Study_Efficiency"] = np.where(df["Hours_Studied"] > 0, df["Exam_Score"] / df["Hours_Studied"], 0)

df["Performance_Category"] = np.where(df["Exam_Score"] >= 80, "Excellent", np.where(df["Exam_Score"] >= 60, "Good", "Needs improvement"))

st.header("New Columns")
st.dataframe(df.head(10))

st.header("Student Dashboard")

gender = st.multiselect("Gender", df["Gender"].unique(), default=list(df["Gender"].unique()))
parent = st.multiselect("Parental Involvement", df["Parental_Involvement"].unique(), default=list(df["Parental_Involvement"].unique()))
resources = st.multiselect("Access to Resources", df["Access_to_Resources"].unique(), default=list(df["Access_to_Resources"].unique()))
motivation = st.multiselect("Motivation Level", df["Motivation_Level"].unique(), default=list(df["Motivation_Level"].unique()))

filtered_df = df[(df["Gender"].isin(gender)) & (df["Parental_Involvement"].isin(parent)) & (df["Access_to_Resources"].isin(resources)) & (df["Motivation_Level"].isin(motivation))]

st.write("Total Students:", len(filtered_df))

if not filtered_df.empty:

    c1, c2, c3 = st.columns(3)
    c1.metric("Average Exam Score", round(filtered_df["Exam_Score"].mean(), 2))
    c2.metric("Average Attendance", round(filtered_df["Attendance"].mean(), 2))
    c3.metric("Average Study Hours", round(filtered_df["Hours_Studied"].mean(), 2))

    st.subheader("Average Exam Score by Gender")
    fig, ax = plt.subplots()
    filtered_df.groupby("Gender")["Exam_Score"].mean().plot(kind="bar", ax=ax)
    ax.set_ylabel("Average Exam Score")
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Performance Category Distribution")
    fig, ax = plt.subplots()
    filtered_df["Performance_Category"].value_counts().plot(kind="pie", autopct="%1.1f%%", ax=ax)
    ax.set_ylabel("")
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Exam Score Distribution")
    fig, ax = plt.subplots()
    ax.hist(filtered_df["Exam_Score"], bins=10, edgecolor="black")
    ax.set_xlabel("Exam Score")
    ax.set_ylabel("Number of Students")
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Study Hours vs Exam Score")
    fig, ax = plt.subplots()
    ax.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"])
    ax.set_xlabel("Hours Studied")
    ax.set_ylabel("Exam Score")
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Parental Involvement Comparison")
    comparison = filtered_df.groupby("Parental_Involvement")["Exam_Score"].mean().reset_index()
    comparison.columns = ["Parental Involvement", "Average Exam Score"]
    st.dataframe(comparison)

    st.download_button("Download Filtered CSV", filtered_df.to_csv(index=False), file_name="filtered_students.csv", mime="text/csv")
else:
    st.warning("No records found.")

conn = sqlite3.connect("student_performance.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    Gender TEXT,
    Hours_Studied REAL,
    Attendance REAL,
    Parental_Involvement TEXT,
    Access_to_Resources TEXT,
    Motivation_Level TEXT,
    Exam_Score REAL,
    Study_Efficiency REAL,
    Performance_Category TEXT
)
""")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM students")

if cursor.fetchone()[0] == 0:
    for _, row in df.iterrows():
        cursor.execute("""
        INSERT INTO students
        (Gender, Hours_Studied, Attendance, Parental_Involvement,
         Access_to_Resources, Motivation_Level, Exam_Score,
         Study_Efficiency, Performance_Category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row["Gender"], row["Hours_Studied"], row["Attendance"],
            row["Parental_Involvement"], row["Access_to_Resources"],
            row["Motivation_Level"], row["Exam_Score"],
            row["Study_Efficiency"], row["Performance_Category"]
        ))
    conn.commit()

st.header("SQLite Database and CRUD Operations")

st.subheader("Read Student Records")
db_df = pd.read_sql_query("SELECT * FROM students", conn)
st.dataframe(db_df)

st.subheader("Search Student by ID")
search_id = st.number_input("Enter Student ID", min_value=1, step=1)

if st.button("Search Student"):
    result = pd.read_sql_query("SELECT * FROM students WHERE student_id = ?", conn, params=(search_id,))
    if result.empty:
        st.warning("Student not found.")
    else:
        st.dataframe(result)

st.subheader("Add New Student")

with st.form("add_student"):
    new_gender = st.selectbox("Gender", list(df["Gender"].dropna().unique()))
    new_hours = st.number_input("Hours Studied", min_value=0.0)
    new_attendance = st.number_input("Attendance", min_value=0.0, max_value=100.0)
    new_exam = st.number_input("Exam Score", min_value=0.0, max_value=100.0)
    add = st.form_submit_button("Add Student")

if add:
    efficiency = new_exam / new_hours if new_hours > 0 else 0
    category = "Excellent" if new_exam >= 80 else "Good" if new_exam >= 60 else "Needs improvement"

    cursor.execute("""
    INSERT INTO students
    (Gender, Hours_Studied, Attendance, Parental_Involvement,
     Access_to_Resources, Motivation_Level, Exam_Score,
     Study_Efficiency, Performance_Category)
    VALUES (?, ?, ?, NULL, NULL, NULL, ?, ?, ?)
    """, (new_gender, new_hours, new_attendance, new_exam, efficiency, category))

    conn.commit()
    st.success("Student added successfully.")
    st.rerun()

st.subheader("Update Student")

student_ids = pd.read_sql_query("SELECT student_id FROM students", conn)["student_id"].tolist()

if student_ids:
    update_id = st.selectbox("Select Student ID", student_ids)
    student = pd.read_sql_query("SELECT * FROM students WHERE student_id = ?", conn, params=(update_id,)).iloc[0]

    with st.form("update_student"):
        update_gender = st.selectbox("Update Gender", list(df["Gender"].dropna().unique()), index=list(df["Gender"].dropna().unique()).index(student["Gender"]) if student["Gender"] in df["Gender"].dropna().unique() else 0)
        update_hours = st.number_input("Update Hours Studied", min_value=0.0, value=float(student["Hours_Studied"]))
        update_attendance = st.number_input("Update Attendance", min_value=0.0, max_value=100.0, value=float(student["Attendance"]))
        update_exam = st.number_input("Update Exam Score", min_value=0.0, max_value=100.0, value=float(student["Exam_Score"]))
        update = st.form_submit_button("Update Student")

    if update:
        efficiency = update_exam / update_hours if update_hours > 0 else 0
        category = "Excellent" if update_exam >= 80 else "Good" if update_exam >= 60 else "Needs improvement"

        cursor.execute("""
        UPDATE students
        SET Gender = ?, Hours_Studied = ?, Attendance = ?,
            Exam_Score = ?, Study_Efficiency = ?, Performance_Category = ?
        WHERE student_id = ?
        """, (update_gender, update_hours, update_attendance, update_exam, efficiency, category, update_id))

        conn.commit()
        st.success("Student updated successfully.")
        st.rerun()

st.subheader("Delete Student")

if student_ids:
    delete_id = st.selectbox("Select Student ID to Delete", student_ids, key="delete_id")
    if st.button("Delete Student"):
        cursor.execute("DELETE FROM students WHERE student_id = ?", (delete_id,))
        conn.commit()
        st.success("Student deleted successfully.")
        st.rerun()

st.subheader("Updated Student Records")
updated_df = pd.read_sql_query("SELECT * FROM students ORDER BY student_id", conn)
st.dataframe(updated_df)

conn.close()
