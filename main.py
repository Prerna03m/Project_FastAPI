from fastapi import FastAPI

app = FastAPI()

students = []
marks_data = []


course_subjects = {

    "MSc": [
        "linear_algebra",
        "probability",
        "statistics",
        "numerical_methods",
        "python"
    ],

    "MCA": [
        "java",
        "dbms",
        "dsa",
        "computer_networks",
        "web_development"
    ],

    "MBA": [
        "finance",
        "marketing",
        "hr",
        "economics",
        "business_analytics"
    ]
}


@app.get("/")
def home():

    return {
        "message": "Student Marksheet Generator API Running"
    }


# REGISTER STUDENT
@app.post("/students")
def add_student(student: dict):

    roll_no = student["roll_no"]
    course = student["course"]

    # Validate course
    if course not in course_subjects:

        return {
            "error": "Invalid course"
        }

    # Validate roll number prefix
    if course == "MSc" and not roll_no.startswith("MS"):

        return {
            "error": "MSc roll numbers must start with MS"
        }

    if course == "MBA" and not roll_no.startswith("MB"):

        return {
            "error": "MBA roll numbers must start with MB"
        }

    if course == "MCA" and not roll_no.startswith("MC"):

        return {
            "error": "MCA roll numbers must start with MC"
        }

    # Unique roll number validation
    for s in students:

        if (
            s["roll_no"] == student["roll_no"] and
            s["academic_year"] == student["academic_year"]
        ):

            return {
                "error": "Student already exists"
            }

    # Assign subjects automatically
    student["subjects"] = course_subjects[course]

    students.append(student)

    return {
        "message": "Student Registered Successfully",
        "student": student
    }


# VIEW ALL STUDENTS
@app.get("/students")
def get_students():

    return students


# ADD MARKS
@app.post("/marks")
def add_marks(data: dict):

    roll_no = data["roll_no"]
    academic_year = data["academic_year"]

    student_found = None

    # Find student
    for student in students:

        if (
            student["roll_no"] == roll_no and
            student["academic_year"] == academic_year
        ):

            student_found = student
            break

    if not student_found:

        return {
            "error": "Student not found"
        }

    course = student_found["course"]

    subjects = course_subjects[course]

    total = 0

    # Calculate total
    for subject in subjects:

        if subject not in data:

            return {
                "error": f"{subject} marks missing"
            }

        total += data[subject]

    percentage = total / len(subjects)

    # Grade Logic
    if percentage >= 75:
        grade = "A"

    elif percentage >= 60:
        grade = "B"

    elif percentage >= 40:
        grade = "C"

    else:
        grade = "Fail"

    result = "Pass" if percentage >= 40 else "Fail"

    marksheet = {
        "roll_no": roll_no,
        "academic_year": academic_year,
        "name": student_found["name"],
        "course": course
    }

    # Add subject marks
    for subject in subjects:

        marksheet[subject] = data[subject]

    # Add calculated fields
    marksheet["total"] = total
    marksheet["percentage"] = percentage
    marksheet["grade"] = grade
    marksheet["result"] = result

    marks_data.append(marksheet)

    return {
        "message": "Marksheet Generated Successfully",
        "marksheet": marksheet
    }


# VIEW MARKSHEET
@app.get("/marksheet/{roll_no}/{academic_year}")
def view_marksheet(roll_no: str, academic_year: str):

    for marksheet in marks_data:

        if (
            marksheet["roll_no"] == roll_no and
            marksheet["academic_year"] == academic_year
        ):

            # Calculate rank
            same_course_students = []

            for m in marks_data:

                if m["course"] == marksheet["course"]:

                    same_course_students.append(m)

            sorted_students = sorted(
                same_course_students,
                key=lambda x: x["percentage"],
                reverse=True
            )

            rank = 1

            for student in sorted_students:

                if student["roll_no"] == roll_no:
                    break

                rank += 1

            marksheet["rank"] = rank

            return marksheet

    return {
        "error": "Marksheet not found"
    }


# TOPPER API
@app.get("/topper/{course}")
def topper(course: str):

    course_students = []

    for student in marks_data:

        if student["course"] == course:

            course_students.append(student)

    if not course_students:

        return {
            "error": "No students found"
        }

    topper_student = max(
        course_students,
        key=lambda x: x["percentage"]
    )

    return topper_student