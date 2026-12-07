
# ==========================================
# STUDENT PERFORMANCE ANALYZER
# Step 3: Python Fundamentals
# ==========================================

print("=" * 45)
print("       STUDENT PERFORMANCE ANALYZER")
print("=" * 45)

# 1. Student Information
student_id = input("Enter Student ID: ")
student_name = input("Enter Student Name: ")
student_class = input("Enter Class: ")

# 2. Subject Marks
print("\nEnter marks out of 100")

english = float(input("Enter English marks: "))
mathematics = float(input("Enter Mathematics marks: "))
science = float(input("Enter Science marks: "))
computer = float(input("Enter Computer marks: "))
social_science = float(input("Enter Social Science marks: "))

# 3. Store marks in a list
marks = [
    english,
    mathematics,
    science,
    computer,
    social_science
]

# 4. Calculate Total and Percentage
total_marks = sum(marks)
maximum_marks = 500

percentage = (total_marks / maximum_marks) * 100

# 5. Calculate Average
average = total_marks / len(marks)

# 6. Calculate Grade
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

# 7. Calculate Pass or Fail
if all(mark >= 35 for mark in marks):
    status = "PASS"
else:
    status = "FAIL"

# 8. Display Student Result
print("\n" + "=" * 45)
print("             STUDENT RESULT")
print("=" * 45)

print("Student ID:", student_id)
print("Student Name:", student_name)
print("Class:", student_class)

print("-" * 45)
print("English:", english)
print("Mathematics:", mathematics)
print("Science:", science)
print("Computer:", computer)
print("Social Science:", social_science)

print("-" * 45)
print("Total Marks:", total_marks, "/", maximum_marks)
print("Percentage:", round(percentage, 2), "%")
print("Average:", round(average, 2))
print("Grade:", grade)
print("Result:", status)

print("=" * 45)
print("       RESULT GENERATED SUCCESSFULLY")
print("=" * 45)
