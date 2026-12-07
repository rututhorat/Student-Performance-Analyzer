
import streamlit as st
import pandas as pd
import joblib
from pathlib import Path


from config.database import create_connection
from database.authentication import authenticate_user


SUBJECTS = [
    "english",
    "mathematics",
    "science",
    "computer",
    "social_studies"
]
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_FILE = (
    BASE_DIR
    / "models"
    / "student_performance_model.pkl"
)

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="📊",
    layout="wide"
)


def fetch_student_data():

    connection = create_connection()

    if connection is None:
        return pd.DataFrame()

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
        SELECT
            student_id,
            name,
            class_name,
            english,
            mathematics,
            science,
            computer,
            social_studies,
            total,
            percentage,
            grade,
            status
        FROM students
        ORDER BY student_id
        """

        cursor.execute(query)

        records = cursor.fetchall()

        return pd.DataFrame(records)

    except Exception as error:

        st.error(f"Database error: {error}")
        return pd.DataFrame()

    finally:

        cursor.close()
        connection.close()

def prediction_section():

    st.divider()

    st.header("🤖 Student Performance Prediction")

    st.write(
        "Enter subject marks to estimate the student's percentage "
        "using the trained Machine Learning model."
    )

    if not MODEL_FILE.exists():

        st.warning(
            "Trained model not found. "
            "Please run Step 15 to train and save the model."
        )
        return

    try:
        model = joblib.load(MODEL_FILE)

    except Exception as error:
        st.error(f"Unable to load model: {error}")
        return

    with st.form("prediction_form"):

        st.subheader("Enter Subject Marks")

        col1, col2 = st.columns(2)

        with col1:
            english = st.number_input(
                "English",
                min_value=0.0,
                max_value=100.0,
                value=70.0
            )

            mathematics = st.number_input(
                "Mathematics",
                min_value=0.0,
                max_value=100.0,
                value=70.0
            )

            science = st.number_input(
                "Science",
                min_value=0.0,
                max_value=100.0,
                value=70.0
            )

        with col2:
            computer = st.number_input(
                "Computer",
                min_value=0.0,
                max_value=100.0,
                value=70.0
            )

            social_studies = st.number_input(
                "Social Studies",
                min_value=0.0,
                max_value=100.0,
                value=70.0
            )

        submitted = st.form_submit_button(
            "Predict Performance"
        )

    if submitted:

        input_data = pd.DataFrame(
            [[
                english,
                mathematics,
                science,
                computer,
                social_studies
            ]],
            columns=SUBJECTS
        )

        try:

            prediction = model.predict(input_data)[0]

            prediction = max(
                0,
                min(100, prediction)
            )

            calculated_percentage = (
                input_data[SUBJECTS].sum(axis=1).iloc[0] / 5
            )

            st.subheader("Prediction Result")

            col1, col2 = st.columns(2)

            col1.metric(
                "Predicted Percentage",
                f"{prediction:.2f}%"
            )

            col2.metric(
                "Calculated Percentage",
                f"{calculated_percentage:.2f}%"
            )

            st.success("Prediction completed successfully!")

            st.caption(
                "This is an educational demonstration. "
                "Since percentage is calculated directly from subject marks, "
                "the model is estimating a known mathematical relationship, "
                "not forecasting future academic performance."
            )

        except Exception as error:

            st.error(f"Prediction failed: {error}")

def require_admin():

    user = st.session_state.get("user")

    if not st.session_state.get("logged_in", False):
        st.error("Please log in first.")
        return False

    if not user or user.get("role") != "admin":
        st.error("Access denied! Admin permission is required.")
        return False

    return True

def validate_student_data(name, class_name, marks):
    errors = []

    if not name or not name.strip():
        errors.append("Student name cannot be empty.")

    if not class_name or not class_name.strip():
        errors.append("Class name cannot be empty.")

    for subject, mark in marks.items():
        if mark is None or mark < 0 or mark > 100:
            errors.append(
                f"{subject} marks must be between 0 and 100."
            )

    return errors


def student_registration_section():

    if not require_admin():
        return

    st.divider()
    st.header("Add New Student")

    with st.form("student_registration_form"):

        name = st.text_input("Student Name")
        class_name = st.text_input("Class")

        st.subheader("Enter Subject Marks")

        col1, col2 = st.columns(2)

        with col1:
            english = st.number_input(
                "English",
                min_value=0.0,
                max_value=100.0,
                value=0.0
            )

            mathematics = st.number_input(
                "Mathematics",
                min_value=0.0,
                max_value=100.0,
                value=0.0
            )

            science = st.number_input(
                "Science",
                min_value=0.0,
                max_value=100.0,
                value=0.0
            )

        with col2:
            computer = st.number_input(
                "Computer",
                min_value=0.0,
                max_value=100.0,
                value=0.0
            )

            social_studies = st.number_input(
                "Social Studies",
                min_value=0.0,
                max_value=100.0,
                value=0.0
            )

        submitted = st.form_submit_button("Register Student")

    if submitted:

        # Step 1: Prepare marks
        marks = {
            "English": english,
            "Mathematics": mathematics,
            "Science": science,
            "Computer": computer,
            "Social Studies": social_studies
        }

        # Step 2: Validate input
        errors = validate_student_data(
            name,
            class_name,
            marks
        )

        if errors:
            for error in errors:
                st.error(error)
            return

        # Step 3: Calculate result
        marks_list = list(marks.values())

        total = sum(marks_list)
        percentage = total / 5

        # Step 4: Calculate grade
        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        elif percentage >= 35:
            grade = "E"
        else:
            grade = "F"

        # Step 5: Calculate pass/fail status
        status = (
            "PASS"
            if all(mark >= 35 for mark in marks_list)
            else "FAIL"
        )

        # Step 6: Connect to database
        connection = create_connection()

        if connection is None:
            st.error("Unable to connect to MySQL.")
            return

        cursor = connection.cursor()

        try:

            query = """
                INSERT INTO students
                (
                    name,
                    class_name,
                    english,
                    mathematics,
                    science,
                    computer,
                    social_studies,
                    total,
                    percentage,
                    grade,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                name.strip(),
                class_name.strip(),
                *marks_list,
                total,
                percentage,
                grade,
                status
            )

            cursor.execute(query, values)
            connection.commit()

            st.success("Student registered successfully!")

            st.subheader("Student Result")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Marks", f"{total:.2f}/500")
            col2.metric("Percentage", f"{percentage:.2f}%")
            col3.metric("Grade", grade)

            st.write("Status:", status)

        except Exception as error:

            connection.rollback()
            st.error(f"Unable to register student: {error}")

        finally:

            cursor.close()
            connection.close()

def edit_student_section():
    if not require_admin():
        return

    st.divider()

    st.header("Edit Student Records")

    connection = create_connection()

    if connection is None:
        st.error("Unable to connect to MySQL.")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT student_id, name, class_name,
                   english, mathematics, science,
                   computer, social_studies
            FROM students
            ORDER BY student_id
        """)

        students = cursor.fetchall()

    except Exception as error:

        st.error(f"Database error: {error}")
        return

    finally:

        cursor.close()
        connection.close()

    if not students:
        st.info("No student records available.")
        return

    student_options = {
        f"{student['name']} (ID: {student['student_id']})":
        student['student_id']
        for student in students
    }

    selected_student = st.selectbox(
        "Select Student",
        options=list(student_options.keys()),
        key="edit_student_select"
    )

    student_id = student_options[selected_student]

    student = next(
        item for item in students
        if item["student_id"] == student_id
    )

    with st.form("edit_student_form"):

        name = st.text_input(
            "Student Name",
            value=student["name"]
        )

        class_name = st.text_input(
            "Class",
            value=student["class_name"]
        )

        st.subheader("Update Subject Marks")

        col1, col2 = st.columns(2)

        with col1:

            english = st.number_input(
                "English",
                min_value=0.0,
                max_value=100.0,
                value=float(student["english"])
            )

            mathematics = st.number_input(
                "Mathematics",
                min_value=0.0,
                max_value=100.0,
                value=float(student["mathematics"])
            )

            science = st.number_input(
                "Science",
                min_value=0.0,
                max_value=100.0,
                value=float(student["science"])
            )

        with col2:

            computer = st.number_input(
                "Computer",
                min_value=0.0,
                max_value=100.0,
                value=float(student["computer"])
            )

            social_studies = st.number_input(
                "Social Studies",
                min_value=0.0,
                max_value=100.0,
                value=float(student["social_studies"])
            )

        submitted = st.form_submit_button(
            "Update Student"
        )

    if submitted:

        if not name.strip() or not class_name.strip():
            st.error("Name and class cannot be empty.")
            return

        marks = [
            english,
            mathematics,
            science,
            computer,
            social_studies
        ]

        total = sum(marks)
        percentage = total / 5

        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        elif percentage >= 35:
            grade = "E"
        else:
            grade = "F"

        status = (
            "PASS"
            if all(mark >= 35 for mark in marks)
            else "FAIL"
        )

        connection = create_connection()

        if connection is None:
            st.error("Unable to connect to MySQL.")
            return

        cursor = connection.cursor()

        try:

            query = """
            UPDATE students
            SET name = %s,
                class_name = %s,
                english = %s,
                mathematics = %s,
                science = %s,
                computer = %s,
                social_studies = %s,
                total = %s,
                percentage = %s,
                grade = %s,
                status = %s
            WHERE student_id = %s
            """

            values = (
                name.strip(),
                class_name.strip(),
                *marks,
                total,
                percentage,
                grade,
                status,
                student_id
            )

            cursor.execute(query, values)
            connection.commit()

            if cursor.rowcount == 1:
                st.success("Student record updated successfully!")
            else:
                st.warning("No changes were made.")

        except Exception as error:

            connection.rollback()
            st.error(f"Update failed: {error}")

        finally:

            cursor.close()
            connection.close()

def delete_student_section():
    if not require_admin():
        return

    st.divider()

    st.header("Delete Student Records")

    connection = create_connection()

    if connection is None:
        st.error("Unable to connect to MySQL.")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT student_id, name, class_name
            FROM students
            ORDER BY student_id
        """)

        students = cursor.fetchall()

    except Exception as error:

        st.error(f"Database error: {error}")
        return

    finally:

        cursor.close()
        connection.close()

    if not students:
        st.info("No student records available.")
        return

    student_options = {
        f"{student['name']} (ID: {student['student_id']})":
        student['student_id']
        for student in students
    }

    selected_student = st.selectbox(
        "Select Student to Delete",
        options=list(student_options.keys()),
        key="delete_student_select"
    )

    student_id = student_options[selected_student]

    st.warning(
        "Deleting a student permanently removes their database record."
    )

    confirm = st.checkbox(
        "I confirm that I want to delete this student.",
        key="confirm_student_delete"
    )

    if st.button(
        "Delete Student",
        type="primary",
        disabled=not confirm
    ):

        connection = create_connection()

        if connection is None:
            st.error("Unable to connect to MySQL.")
            return

        cursor = connection.cursor()

        try:

            cursor.execute(
                "DELETE FROM students WHERE student_id = %s",
                (student_id,)
            )

            connection.commit()

            if cursor.rowcount == 1:
                st.success("Student deleted successfully!")
            else:
                st.warning("Student record was not found.")

        except Exception as error:

            connection.rollback()
            st.error(f"Deletion failed: {error}")

        finally:

            cursor.close()
            connection.close()


def dashboard_overview_section():

    df = fetch_student_data()

    if df.empty:
        st.warning("No student records found in the database.")
        return

    for column in SUBJECTS + ["percentage", "total"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df["status"] = (
        df["status"].astype(str).str.strip().str.upper()
    )

    df["grade"] = df["grade"].astype(str).str.upper()

    df = df.dropna(subset=SUBJECTS + ["percentage"])

    if df.empty:
        st.warning("No valid student records available.")
        return

    st.sidebar.subheader("Student Filters")

    grades = sorted(df["grade"].unique())

    selected_grades = st.sidebar.multiselect(
        "Select Grade",
        options=grades,
        default=grades
    )

    statuses = sorted(df["status"].unique())

    selected_statuses = st.sidebar.multiselect(
        "Select Status",
        options=statuses,
        default=statuses
    )

    filtered_df = df[
        df["grade"].isin(selected_grades)
        & df["status"].isin(selected_statuses)
    ]

    st.header("Performance Overview")

    total_students = len(filtered_df)

    average_percentage = (
        filtered_df["percentage"].mean()
        if total_students > 0 else 0
    )

    passed_students = (
        filtered_df["status"] == "PASS"
    ).sum()

    failed_students = (
        filtered_df["status"] == "FAIL"
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Average Percentage", f"{average_percentage:.2f}%")
    col3.metric("Passed Students", int(passed_students))
    col4.metric("Failed Students", int(failed_students))

    if filtered_df.empty:
        st.info("No students match the selected filters.")
        return

    st.divider()
    st.header("Student Records")

    display_columns = [
        "student_id",
        "name",
        "class_name"
    ] + SUBJECTS + [
        "total",
        "percentage",
        "grade",
        "status"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.divider()
    st.header("Subject-wise Average Marks")

    subject_average = filtered_df[SUBJECTS].mean()

    subject_average.index = [
        subject.replace("_", " ").title()
        for subject in subject_average.index
    ]

    st.bar_chart(subject_average)

    st.divider()
    st.header("Student Performance Comparison")

    performance_df = filtered_df[
        ["student_id", "name", "percentage"]
    ].copy()

    performance_df["Student"] = (
        performance_df["name"]
        + " (ID: "
        + performance_df["student_id"].astype(str)
        + ")"
    )

    performance_df = performance_df.set_index("Student")

    st.bar_chart(performance_df[["percentage"]])

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Grade Distribution")

        grade_counts = (
            filtered_df["grade"]
            .value_counts()
            .sort_index()
        )

        st.bar_chart(grade_counts)

    with col2:
        st.subheader("Pass/Fail Distribution")

        status_counts = filtered_df["status"].value_counts()

        st.bar_chart(status_counts)


def reports_section():

    st.header("Student Reports")

    df = fetch_student_data()

    if df.empty:
        st.warning("No student records available for reporting.")
        return

    st.subheader("All Student Records")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = df.to_csv(index=False)

    st.download_button(
        label="Download Student Records CSV",
        data=csv_data,
        file_name="student_performance_report.csv",
        mime="text/csv"
    )

def login_section():

    st.title("Student Performance Analyzer")
    st.subheader("Login to Your Account")

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button("Login")

    if submitted:

        if not username.strip() or not password:
            st.error("Please enter username and password.")
            return

        user = authenticate_user(username, password)

        if user is not None:

            st.session_state["logged_in"] = True
            st.session_state["user"] = user

            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Invalid username or password.")



def main():

    # Check login status
    if not st.session_state.get("logged_in", False):
        login_section()
        return

    user = st.session_state.get("user")

    if not user:
        st.session_state["logged_in"] = False
        st.rerun()
        return

    st.title("📊 Student Performance Analyzer")

    st.sidebar.success(
        f"Logged in: {user['username']}"
    )

    st.sidebar.write(
        f"Role: {user['role'].title()}"
    )

    if st.sidebar.button("Logout"):
        st.session_state["logged_in"] = False
        st.session_state.pop("user", None)
        st.rerun()

    st.sidebar.divider()
    st.sidebar.header("Navigation")

    # Pages available to everyone
    pages = [
        "Dashboard Overview",
        "Performance Prediction",
        "Reports"
    ]

    # Admin-only pages
    if user["role"] == "admin":
        pages = [
            "Dashboard Overview",
            "Register Student",
            "Edit Student",
            "Delete Student",
            "Performance Prediction",
            "Reports"
        ]

    selected_page = st.sidebar.radio(
        "Go to",
        pages
    )

    if selected_page == "Dashboard Overview":
        dashboard_overview_section()

    elif selected_page == "Register Student":
        student_registration_section()

    elif selected_page == "Edit Student":
        edit_student_section()

    elif selected_page == "Delete Student":
        delete_student_section()

    elif selected_page == "Performance Prediction":
        prediction_section()

    elif selected_page == "Reports":
        reports_section()

    st.sidebar.divider()

    st.sidebar.caption(
        "Student Performance Analyzer"
    )


if __name__ == "__main__":
    main()
