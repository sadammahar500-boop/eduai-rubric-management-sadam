import json
from pathlib import Path

import pandas as pd
import streamlit as st


# =========================================================
# LOGIN CREDENTIALS
# =========================================================

INSTRUCTOR_USERNAME = "instructor"
INSTRUCTOR_PASSWORD = "NASEEM777"


STUDENT_PASSWORD = "salman123"



# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="EduAI Portal",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# FOLDERS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

ASSIGNMENT_UPLOAD_DIR = BASE_DIR / "uploads" / "assignments"
SUBMISSION_UPLOAD_DIR = BASE_DIR / "uploads" / "submissions"

ASSIGNMENT_DATA_DIR = BASE_DIR / "data" / "assignments"
RUBRIC_DATA_DIR = BASE_DIR / "data" / "rubrics"
EVALUATION_DATA_DIR = BASE_DIR / "data" / "evaluations"

for folder in [
    ASSIGNMENT_UPLOAD_DIR,
    SUBMISSION_UPLOAD_DIR,
    ASSIGNMENT_DATA_DIR,
    RUBRIC_DATA_DIR,
    EVALUATION_DATA_DIR,
]:
    folder.mkdir(parents=True, exist_ok=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def save_uploaded_file(uploaded_file, destination_folder, custom_name=None):
    if uploaded_file is None:
        return None

    if custom_name:
        file_name = custom_name
    else:
        file_name = Path(uploaded_file.name).name

    file_path = destination_folder / file_name

    with open(file_path, "wb") as file:
        file.write(uploaded_file.getbuffer())

    return str(file_path)


def save_json_file(data, destination_folder, file_name):
    safe_name = Path(file_name).stem
    file_path = destination_folder / f"{safe_name}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False, default=str)

    return str(file_path)


def load_assignments():
    assignments = []

    for file_path in ASSIGNMENT_DATA_DIR.glob("*.json"):
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                data["_json_file"] = str(file_path)
                assignments.append(data)
        except (OSError, json.JSONDecodeError):
            continue

    return assignments


def get_submission_files():
    return sorted(
        [file_path.name for file_path in SUBMISSION_UPLOAD_DIR.iterdir()
         if file_path.is_file()]
    )


def make_safe_name(value):
    return "".join(
        character if character.isalnum() or character in "-_" else "_"
        for character in value.strip()
    )


def logout():
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None
    st.rerun()


# =========================================================
# SESSION STATE
# =========================================================

default_state = {
    "logged_in": False,
    "role": None,
    "username": None,
    "assignment_info": None,
    "submission_names": [],
    "submission_file_paths": [],
    "rubric": pd.DataFrame(),
    "rubric_approved": False,
    "rubric_file_path": None,
    "evaluation": pd.DataFrame(),
    "corrected_evaluation": pd.DataFrame(),
    "finalized": False,
}

for key, value in default_state.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# LOGIN PAGE
# =========================================================

if not st.session_state.logged_in:
    st.title("📘 EduAI Portal")
    st.write("Select your role and log in.")

    role = st.radio(
        "Login As",
        ["Instructor", "Student"],
        horizontal=True,
    )

    username = st.text_input("Username")

    if role == "Instructor":
        password = st.text_input("Password", type="password")

        if st.button(
            "Instructor Login",
            type="primary",
            use_container_width=True,
        ):
            if username == INSTRUCTOR_USERNAME and password == INSTRUCTOR_PASSWORD:
                st.session_state.logged_in = True
                st.session_state.role = "Instructor"
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid instructor username or password.")

    else:
        roll_number = st.text_input("Roll Number / Student ID")
        student_password = st.text_input(
            "Student Password",
            type="password",
        )

        if st.button(
            "Student Login",
            type="primary",
            use_container_width=True,
        ):
            if not username.strip() or not roll_number.strip():
                st.error(
                    "Please enter the student name and roll number."
                )
            elif student_password != STUDENT_PASSWORD:
                st.error("Invalid student password.")
            else:
                st.session_state.logged_in = True
                st.session_state.role = "Student"
                st.session_state.username = username.strip()
                st.session_state.student_roll_number = roll_number.strip()
                st.rerun()

    st.stop()


# =========================================================
# INSTRUCTOR DASHBOARD
# =========================================================

if st.session_state.role == "Instructor":

    st.sidebar.title("👨‍🏫 Instructor Dashboard")
    st.sidebar.caption("EduAI Rubric & Evaluation")

    screen = st.sidebar.radio(
        "Instructor Workflow",
        [
            "1. Upload Assignment",
            "2. Rubric Approval",
            "3. Evaluation Preview",
            "4. Manual Correction",
        ],
    )

    st.sidebar.divider()

    if st.session_state.assignment_info:
        st.sidebar.success("Assignment uploaded")
    else:
        st.sidebar.info("Assignment pending")

    if st.session_state.rubric_approved:
        st.sidebar.success("Rubric approved")
    else:
        st.sidebar.info("Rubric pending")

    if not st.session_state.evaluation.empty:
        st.sidebar.success("Evaluation generated")
    else:
        st.sidebar.info("Evaluation pending")

    st.sidebar.divider()

    if st.sidebar.button("Logout", use_container_width=True):
        logout()

    # -----------------------------------------------------
    # SCREEN 1: UPLOAD ASSIGNMENT
    # -----------------------------------------------------

    if screen == "1. Upload Assignment":
        st.title("📤 Upload Assignment")
        st.write("Only the instructor can upload assignment instructions.")

        col1, col2 = st.columns(2)

        with col1:
            course_name = st.selectbox(
                "Select Course",
                [
                    "Python Programming",
                    "Artificial Intelligence",
                    "Web Development",
                    "Data Science",
                ],
            )

            assignment_title = st.text_input(
                "Assignment Title",
                placeholder="Example: Python Functions Assignment",
            )

            total_marks = st.number_input(
                "Total Marks",
                min_value=1,
                max_value=1000,
                value=100,
            )

        with col2:
            difficulty = st.selectbox(
                "Assignment Difficulty",
                ["Easy", "Medium", "Hard"],
            )

            due_date = st.date_input("Submission Due Date")

        assignment_file = st.file_uploader(
            "Upload Assignment Instructions",
            type=["pdf", "docx", "pptx", "txt"],
        )

        if st.button(
            "Save Assignment",
            type="primary",
            use_container_width=True,
        ):
            if not assignment_title.strip():
                st.error("Assignment title enter karein.")
            elif assignment_file is None:
                st.error("Assignment file upload karein.")
            else:
                assignment_file_path = save_uploaded_file(
                    assignment_file,
                    ASSIGNMENT_UPLOAD_DIR,
                )

                assignment_data = {
                    "course": course_name,
                    "title": assignment_title,
                    "total_marks": total_marks,
                    "difficulty": difficulty,
                    "due_date": str(due_date),
                    "assignment_file": assignment_file.name,
                    "assignment_file_path": assignment_file_path,
                }

                st.session_state.assignment_info = assignment_data

                save_json_file(
                    assignment_data,
                    ASSIGNMENT_DATA_DIR,
                    f"{assignment_title}_assignment",
                )

                st.session_state.rubric = pd.DataFrame()
                st.session_state.rubric_approved = False
                st.session_state.evaluation = pd.DataFrame()
                st.session_state.corrected_evaluation = pd.DataFrame()
                st.session_state.finalized = False

                st.success("Assignment successfully save.")

        st.divider()
        st.subheader("Received Student Submissions")

        submission_files = get_submission_files()

        if submission_files:
            st.session_state.submission_names = submission_files
            st.session_state.submission_file_paths = [
                str(SUBMISSION_UPLOAD_DIR / file_name)
                for file_name in submission_files
            ]

            st.success(
                f"{len(submission_files)} student submission(s) receive hui."
            )

            st.dataframe(
                pd.DataFrame({"Submitted Files": submission_files}),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No student submissions have been received yet.")

    # -----------------------------------------------------
    # SCREEN 2: RUBRIC APPROVAL
    # -----------------------------------------------------

    elif screen == "2. Rubric Approval":
        st.title("📋 Rubric Generation and Approval")

        assignments = load_assignments()

        if not assignments:
            st.warning("Pehle assignment upload karein.")
        else:
            assignment_labels = [
                f"{item['title']} — {item['course']}"
                for item in assignments
            ]

            selected_label = st.selectbox(
                "Select Assignment",
                assignment_labels,
            )

            selected_assignment = assignments[
                assignment_labels.index(selected_label)
            ]

            st.session_state.assignment_info = selected_assignment

            col1, col2, col3 = st.columns(3)
            col1.metric("Course", selected_assignment["course"])
            col2.metric("Assignment", selected_assignment["title"])
            col3.metric("Total Marks", selected_assignment["total_marks"])

            if st.button(
                "✨ Generate Rubric with AI",
                type="primary",
            ):
                total_marks = selected_assignment["total_marks"]

                st.session_state.rubric = pd.DataFrame(
                    [
                        {
                            "Criterion": "Concept Understanding",
                            "Description": "Student understands the main concepts.",
                            "Weight (%)": 30,
                            "Max Marks": total_marks * 0.30,
                        },
                        {
                            "Criterion": "Implementation",
                            "Description": "Solution is correctly implemented.",
                            "Weight (%)": 35,
                            "Max Marks": total_marks * 0.35,
                        },
                        {
                            "Criterion": "Code Quality",
                            "Description": "Code is clean and properly structured.",
                            "Weight (%)": 20,
                            "Max Marks": total_marks * 0.20,
                        },
                        {
                            "Criterion": "Documentation",
                            "Description": "Required explanation and comments are provided.",
                            "Weight (%)": 15,
                            "Max Marks": total_marks * 0.15,
                        },
                    ]
                )

                st.session_state.rubric_approved = False

            if not st.session_state.rubric.empty:
                edited_rubric = st.data_editor(
                    st.session_state.rubric,
                    num_rows="dynamic",
                    use_container_width=True,
                )

                st.session_state.rubric = edited_rubric

                total_weight = edited_rubric["Weight (%)"].sum()
                total_rubric_marks = edited_rubric["Max Marks"].sum()

                col1, col2 = st.columns(2)
                col1.metric("Total Weight", f"{total_weight}%")
                col2.metric("Rubric Marks", f"{total_rubric_marks:.1f}")

                valid_rubric = True

                if total_weight != 100:
                    st.error("The total rubric weight must be 100%.")
                    valid_rubric = False

                if round(total_rubric_marks, 2) != round(
                    selected_assignment["total_marks"],
                    2,
                ):
                    st.error(
                        "Rubric marks must be equal to the assignment’s total marks"
                    )
                    valid_rubric = False

                if valid_rubric:
                    st.success("Rubric validation successful.")

                    if st.button(
                        "✅ Approve Rubric",
                        type="primary",
                        use_container_width=True,
                    ):
                        rubric_data = {
                            "assignment": selected_assignment["title"],
                            "course": selected_assignment["course"],
                            "total_marks": selected_assignment["total_marks"],
                            "status": "Approved",
                            "criteria": edited_rubric.to_dict(
                                orient="records"
                            ),
                        }

                        rubric_path = save_json_file(
                            rubric_data,
                            RUBRIC_DATA_DIR,
                            f"{selected_assignment['title']}_rubric",
                        )

                        st.session_state.rubric_approved = True
                        st.session_state.rubric_file_path = rubric_path

                        st.success("Rubric approve and save.")

    # -----------------------------------------------------
    # SCREEN 3: EVALUATION PREVIEW
    # -----------------------------------------------------

    elif screen == "3. Evaluation Preview":
        st.title("🤖 AI Evaluation Preview")

        submission_files = get_submission_files()

        if not st.session_state.rubric_approved:
            st.warning("fist rubric generate aur approve.")
        elif not submission_files:
            st.warning("student submission are not available.")
        else:
            selected_submission = st.selectbox(
                "Select Student Submission",
                submission_files,
            )

            if st.button(
                "▶ Run AI Evaluation",
                type="primary",
                use_container_width=True,
            ):
                evaluation_rows = []

                for _, row in st.session_state.rubric.iterrows():
                    max_marks = float(row["Max Marks"])
                    obtained_marks = round(max_marks * 0.80, 1)

                    evaluation_rows.append(
                        {
                            "Criterion": row["Criterion"],
                            "Max Marks": max_marks,
                            "AI Score": obtained_marks,
                            "AI Feedback": (
                                f"Student ne {row['Criterion']} mein "
                                "acha performance show kiya hai."
                            ),
                        }
                    )

                st.session_state.evaluation = pd.DataFrame(
                    evaluation_rows
                )

                st.session_state.corrected_evaluation = (
                    st.session_state.evaluation.copy()
                )

            if not st.session_state.evaluation.empty:
                st.dataframe(
                    st.session_state.evaluation,
                    use_container_width=True,
                    hide_index=True,
                )

                total_score = st.session_state.evaluation[
                    "AI Score"
                ].sum()

                total_marks = st.session_state.evaluation[
                    "Max Marks"
                ].sum()

                percentage = (
                    total_score / total_marks * 100
                    if total_marks > 0
                    else 0
                )

                col1, col2, col3 = st.columns(3)
                col1.metric("Obtained Marks", f"{total_score:.1f}")
                col2.metric("Total Marks", f"{total_marks:.1f}")
                col3.metric("Percentage", f"{percentage:.1f}%")

    # -----------------------------------------------------
    # SCREEN 4: MANUAL CORRECTION
    # -----------------------------------------------------

    elif screen == "4. Manual Correction":
        st.title("✏️ Manual Correction and Finalization")

        if st.session_state.evaluation.empty:
            st.warning("Pehle AI evaluation run karein.")
        else:
            corrected_data = st.data_editor(
                st.session_state.corrected_evaluation,
                use_container_width=True,
                hide_index=True,
            )

            invalid_scores = corrected_data[
                corrected_data["AI Score"]
                > corrected_data["Max Marks"]
            ]

            if not invalid_scores.empty:
                st.error(
                    "Final score Max Marks se zyada nahi ho sakta."
                )
            else:
                st.session_state.corrected_evaluation = corrected_data

                final_score = corrected_data["AI Score"].sum()
                total_marks = corrected_data["Max Marks"].sum()

                percentage = (
                    final_score / total_marks * 100
                    if total_marks > 0
                    else 0
                )

                col1, col2, col3 = st.columns(3)
                col1.metric("Final Score", f"{final_score:.1f}")
                col2.metric("Total Marks", f"{total_marks:.1f}")
                col3.metric("Percentage", f"{percentage:.1f}%")

                instructor_notes = st.text_area(
                    "Instructor Comments"
                )

                result_status = st.selectbox(
                    "Result Status",
                    [
                        "Pass",
                        "Needs Improvement",
                        "Resubmission Required",
                        "Fail",
                    ],
                )

                if st.button(
                    "🔒 Finalize Evaluation",
                    type="primary",
                    use_container_width=True,
                ):
                    evaluation_data = {
                        "assignment": (
                            st.session_state.assignment_info["title"]
                            if st.session_state.assignment_info
                            else "Unknown"
                        ),
                        "result_status": result_status,
                        "instructor_notes": instructor_notes,
                        "final_score": float(final_score),
                        "total_marks": float(total_marks),
                        "percentage": float(percentage),
                        "criteria": corrected_data.to_dict(
                            orient="records"
                        ),
                    }

                    save_json_file(
                        evaluation_data,
                        EVALUATION_DATA_DIR,
                        "final_evaluation",
                    )

                    st.session_state.finalized = True
                    st.success("Evaluation successfully finalized.")

                if st.session_state.finalized:
                    csv_data = corrected_data.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        "⬇ Download Evaluation CSV",
                        data=csv_data,
                        file_name="final_evaluation.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )


# =========================================================
# STUDENT DASHBOARD
# =========================================================

elif st.session_state.role == "Student":

    st.sidebar.title("🎓 Student Dashboard")
    st.sidebar.write(
        f"Welcome, {st.session_state.username}"
    )

    st.sidebar.divider()

    student_screen = st.sidebar.radio(
        "Student Menu",
        [
            "Available Assignments",
            "Submit Assignment",
        ],
    )

    st.sidebar.divider()

    if st.sidebar.button("Logout", use_container_width=True):
        logout()

    assignments = load_assignments()

    if student_screen == "Available Assignments":
        st.title("📚 Available Assignments")

        if not assignments:
            st.warning(" assignment are not available.")
        else:
            for assignment in assignments:
                with st.container(border=True):
                    st.subheader(assignment.get("title", "Assignment"))
                    st.write(
                        f"**Course:** {assignment.get('course', '-')}"
                    )
                    st.write(
                        f"**Total Marks:** "
                        f"{assignment.get('total_marks', '-')}"
                    )
                    st.write(
                        f"**Difficulty:** "
                        f"{assignment.get('difficulty', '-')}"
                    )
                    st.write(
                        f"**Due Date:** "
                        f"{assignment.get('due_date', '-')}"
                    )

    elif student_screen == "Submit Assignment":
        st.title("📤 Submit Assignment")

        if not assignments:
            st.warning(
                " instructor are not publish assignment."
            )
        else:
            assignment_labels = [
                f"{item['title']} — {item['course']}"
                for item in assignments
            ]

            selected_label = st.selectbox(
                "Select Assignment",
                assignment_labels,
            )

            selected_assignment = assignments[
                assignment_labels.index(selected_label)
            ]

            col1, col2, col3 = st.columns(3)
            col1.metric(
                "Course",
                selected_assignment.get("course", "-"),
            )
            col2.metric(
                "Total Marks",
                selected_assignment.get("total_marks", "-"),
            )
            col3.metric(
                "Due Date",
                selected_assignment.get("due_date", "-"),
            )

            submission_file = st.file_uploader(
                "Upload Your Submission",
                type=[
                    "pdf", "docx", "txt", "py", "ipynb",
                    "java", "cpp", "c", "html", "css",
                    "js", "sql", "zip",
                ],
            )

            if st.button(
                "Submit Assignment",
                type="primary",
                use_container_width=True,
            ):
                if submission_file is None:
                    st.error("Please upload the submission file.")
                else:
                    student_name = make_safe_name(
                        st.session_state.username
                    )

                    roll_number = make_safe_name(
                        st.session_state.student_roll_number
                    )

                    assignment_name = make_safe_name(
                        selected_assignment["title"]
                    )

                    extension = Path(
                        submission_file.name
                    ).suffix

                    custom_name = (
                        f"{assignment_name}__"
                        f"{roll_number}__"
                        f"{student_name}{extension}"
                    )

                    save_uploaded_file(
                        submission_file,
                        SUBMISSION_UPLOAD_DIR,
                        custom_name,
                    )

                    st.success(
                        "Assignment successfully submit ."
                    )