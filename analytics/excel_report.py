
import pandas as pd
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, PieChart, Reference

from config.database import create_connection


SUBJECTS = [
    "english",
    "mathematics",
    "science",
    "computer",
    "social_studies"
]

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

EXCEL_FILE = REPORT_DIR / "student_performance_report.xlsx"


def fetch_student_data():

    connection = create_connection()

    if connection is None:
        return None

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
        """

        cursor.execute(query)
        records = cursor.fetchall()

        return pd.DataFrame(records)

    except Exception as error:
        print("Database error:", error)
        return None

    finally:
        cursor.close()
        connection.close()


def prepare_student_data(df):

    for subject in SUBJECTS:
        df[subject] = pd.to_numeric(
            df[subject],
            errors="coerce"
        )

    df = df.dropna(subset=SUBJECTS).copy()

    if df.empty:
        return df

    # Calculate performance from subject marks
    df["total"] = df[SUBJECTS].sum(axis=1)
    df["percentage"] = df["total"] / len(SUBJECTS)

    # Calculate grade
    def calculate_grade(percentage):

        if percentage >= 90:
            return "A+"
        elif percentage >= 80:
            return "A"
        elif percentage >= 70:
            return "B"
        elif percentage >= 60:
            return "C"
        elif percentage >= 50:
            return "D"
        elif percentage >= 35:
            return "E"
        else:
            return "F"

    df["grade"] = df["percentage"].apply(calculate_grade)

    # A student passes only if every subject mark is at least 35
    df["status"] = df[SUBJECTS].ge(35).all(axis=1).map(
        {True: "PASS", False: "FAIL"}
    )

    return df


def create_excel_report(df):

    total_students = len(df)

    summary_data = {
        "Metric": [
            "Total Students",
            "Average Percentage",
            "Highest Percentage",
            "Lowest Percentage",
            "Passed Students",
            "Failed Students"
        ],
        "Value": [
            total_students,
            round(df["percentage"].mean(), 2),
            round(df["percentage"].max(), 2),
            round(df["percentage"].min(), 2),
            int((df["status"] == "PASS").sum()),
            int((df["status"] == "FAIL").sum())
        ]
    }

    summary_df = pd.DataFrame(summary_data)

    subject_df = pd.DataFrame({
        "Subject": SUBJECTS,
        "Average Marks": [
            round(df[subject].mean(), 2)
            for subject in SUBJECTS
        ]
    })

    grade_df = (
        df["grade"]
        .value_counts()
        .rename_axis("Grade")
        .reset_index(name="Number of Students")
    )

    # Select columns for the student records sheet
    student_columns = [
        "student_id",
        "name",
        "class_name"
    ] + SUBJECTS + [
        "total",
        "percentage",
        "grade",
        "status"
    ]

    student_df = df[student_columns].copy()

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl") as writer:

        student_df.to_excel(
            writer,
            sheet_name="Student Records",
            index=False
        )

        summary_df.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        subject_df.to_excel(
            writer,
            sheet_name="Subject Analysis",
            index=False
        )

        grade_df.to_excel(
            writer,
            sheet_name="Grade Distribution",
            index=False
        )

    format_excel_file()

    print("\nExcel report generated successfully!")
    print("File location:", EXCEL_FILE)


def format_excel_file():

    workbook = load_workbook(EXCEL_FILE)

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF"
    )

    for worksheet in workbook.worksheets:

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center"
            )

        for column in worksheet.columns:

            max_length = 0
            column_letter = column[0].column_letter

            for cell in column:
                if cell.value is not None:
                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            worksheet.column_dimensions[
                column_letter
            ].width = max_length + 4

    # Add a subject average bar chart
    subject_sheet = workbook["Subject Analysis"]

    bar_chart = BarChart()
    bar_chart.title = "Subject-wise Average Marks"
    bar_chart.x_axis.title = "Subjects"
    bar_chart.y_axis.title = "Average Marks"

    data = Reference(
        subject_sheet,
        min_col=2,
        min_row=1,
        max_row=6
    )

    categories = Reference(
        subject_sheet,
        min_col=1,
        min_row=2,
        max_row=6
    )

    bar_chart.add_data(data, titles_from_data=True)
    bar_chart.set_categories(categories)

    subject_sheet.add_chart(bar_chart, "D2")

    # Add a grade distribution pie chart
    grade_sheet = workbook["Grade Distribution"]

    pie_chart = PieChart()
    pie_chart.title = "Grade Distribution"

    pie_data = Reference(
        grade_sheet,
        min_col=2,
        min_row=1,
        max_row=grade_sheet.max_row
    )

    pie_categories = Reference(
        grade_sheet,
        min_col=1,
        min_row=2,
        max_row=grade_sheet.max_row
    )

    pie_chart.add_data(pie_data, titles_from_data=True)
    pie_chart.set_categories(pie_categories)

    grade_sheet.add_chart(pie_chart, "D2")

    workbook.save(EXCEL_FILE)


def main():

    print("Connecting to Student Performance Database...")

    df = fetch_student_data()

    if df is None or df.empty:
        print("No student records found.")
        return

    df = prepare_student_data(df)

    if df.empty:
        print("No valid student records available.")
        return

    print("Student records loaded:", len(df))

    create_excel_report(df)


if __name__ == "__main__":
    main()
