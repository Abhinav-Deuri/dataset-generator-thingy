"""
generate_moodle_jsons.py

Reads CSV at default path /mnt/data/3f0c6dd8-9366-44c4-9d18-921080ec61e8.csv (change path if needed)
and generates:
 - users.json
 - courses.json
 - enrollments.json
 - clo_frameworks.json
 - clos.json
 - clo_assignments.json
 - assignments.json
 - grades.json
 - clo_grades.json
 - moodle_like_export.json (combined all data)

Assumes CSV columns:
Student_ID, Course_ID, Attendance_Percentage, Assignment_Score, Quiz_Score,
Midterm_Score, Final_Exam_Score, Forum_Participation, Video_Engagement_Hours,
Content_Access_Count, Login_Frequency_Per_Week, CLO1_Score, CLO2_Score, CLO3_Score, CLO4_Score


JSON format
{  
    "users": [  
        {  
        "username": "student1",  
        "firstname": "John",  
        "lastname": "Doe",  
        "email": "john@example.com",  
        "password": "Password123!",  
        "auth": "manual"  
        },  
        {  
        "username": "faculty1",  
        "firstname": "Jane",  
        "lastname": "Smith",  
        "email": "jane@example.com",  
        "password": "FacultyPass123!"  
        }  
    ],  
        
    "courses": [  
        {  
        "fullname": "Introduction to Computer Science",  
        "shortname": "CS101",  
        "categoryid": 1,  
        "summary": "Foundational CS course covering programming basics"  
        },  
        {  
        "fullname": "English Composition",  
        "shortname": "ENG102",  
        "categoryid": 1,  
        "summary": "Writing and composition course"  
        }  
    ],  
        
    "enrollments": [  
        {  
        "roleid": 5,  
        "userid": 3,  
        "courseid": 2  
        },  
        {  
        "roleid": 3,  
        "userid": 4,  
        "courseid": 2  
        }  
    ],  
        
    "clo_frameworks": [  
        {  
        "shortname": "CS101_Framework",  
        "idnumber": "CS101_FW_2024",  
        "description": "Competency framework for CS101 course learning outcomes"  
        },  
        {  
        "shortname": "ENG102_Framework",  
        "idnumber": "ENG102_FW_2024",  
        "description": "Competency framework for ENG102 course learning outcomes"  
        }  
    ],  
        
    "clos": [  
        {  
        "framework_id": 1,  
        "shortname": "CLO1",  
        "idnumber": "CS101_CLO1",  
        "description": "Understand fundamental programming concepts and syntax"  
        },  
        {  
        "framework_id": 1,  
        "shortname": "CLO2",  
        "idnumber": "CS101_CLO2",  
        "description": "Apply data structures to solve computational problems"  
        },  
        {  
        "framework_id": 1,  
        "shortname": "CLO3",  
        "idnumber": "CS101_CLO3",  
        "description": "Analyze algorithm efficiency and complexity"  
        },  
        {  
        "framework_id": 1,  
        "shortname": "CLO4",  
        "idnumber": "CS101_CLO4",  
        "description": "Design and implement object-oriented solutions"  
        }  
    ],  
        
    "clo_assignments": [  
        {  
        "course_id": 2,  
        "competency_id": 1  
        },  
        {  
        "course_id": 2,  
        "competency_id": 2  
        },  
        {  
        "course_id": 2,  
        "competency_id": 3  
        },  
        {  
        "course_id": 2,  
        "competency_id": 4  
        }  
    ],  
        
    "assignments": [  
        {  
        "course_id": 2,  
        "name": "Programming Assignment 1",  
        "intro": "Implement basic data structures",  
        "introformat": 1,  
        "assignsubmission_file_enabled": 1  
        },  
        {  
        "course_id": 2,  
        "name": "Midterm Project",  
        "intro": "Complete midterm programming project"  
        }  
    ],  
        
    "grades": [  
        {  
        "studentid": 3,  
        "grade": 85.5,  
        "assignmentid": 1  
        },  
        {  
        "studentid": 4,  
        "grade": 92.0,  
        "assignmentid": 1  
        },  
        {  
        "studentid": 3,  
        "grade": 78.3,  
        "assignmentid": 2  
        }  
    ],  
        
    "clo_grades": [  
        {  
        "course_id": 2,  
        "user_id": 3,  
        "competency_id": 1,  
        "grade": 96,  
        "note": "Excellent understanding of programming fundamentals"  
        },  
        {  
        "course_id": 2,  
        "user_id": 3,  
        "competency_id": 2,  
        "grade": 70,  
        "note": "Good application of data structures"  
        },  
        {  
        "course_id": 2,  
        "user_id": 3,  
        "competency_id": 3,  
        "grade": 46,  
        "note": "Needs improvement in algorithm analysis"  
        },  
        {  
        "course_id": 2,  
        "user_id": 3,  
        "competency_id": 4,  
        "grade": 84,  
        "note": "Strong OOP design skills"  
        }  
    ]  
}
"""

import pandas as pd
import json
import random
import string
from collections import defaultdict
from pathlib import Path

# ---------- Config ----------
CSV_PATH = Path(r"D:\SIU_MajorResearchProject\week13\synthetic_data\Balanced_SIU_Dataset.csv")  # change if needed
OUTPUT_DIR = Path(r"json_data\\")
SEED = 42
random.seed(SEED)
# ----------------------------

# Small lists of first/last names to synthesize names (no external deps)
FIRST_NAMES = [
    "Aarav","Vivaan","Aditya","Vihaan","Arjun","Ishaan","Kabir","Reyansh","Shaurya","Kartik",
    "Anaya","Aadhya","Mira","Isha","Sanya","Diya","Riya","Aarya","Avantika","Kavya"
]
LAST_NAMES = [
    "Sharma","Verma","Gupta","Singh","Patel","Kumar","Joshi","Mehta","Nair","Iyer",
    "Rao","Dubey","Chaudhary","Khan","Malhotra","Saxena","Shah","Ghosh","Bose","Trivedi"
]

COURSE_FULLNAME_TEMPLATES = [
    "Introduction to {}",
    "Fundamentals of {}",
    "Advanced {}",
    "{}: Theory & Practice",
    "Applied {}",
]

DISCIPLINES = [
    "Computer Science", "Data Science", "Machine Learning", "Algorithms",
    "Software Engineering", "Databases", "Computer Networks",
    "Operating Systems", "Artificial Intelligence", "Human-Computer Interaction"
]


def rand_password(length=10):
    # At least one uppercase, lowercase, digit, special
    specials = "!@#$%^&*()"
    password_chars = [
        random.choice(string.ascii_uppercase),
        random.choice(string.ascii_lowercase),
        random.choice(string.digits),
        random.choice(specials)
    ]
    if length < 4: length = 4
    password_chars += random.choices(string.ascii_letters + string.digits + specials, k=length-4)
    random.shuffle(password_chars)
    return "".join(password_chars)


def make_username(first, last, taken):
    base = (first[0] + last).lower()
    base = "".join(ch for ch in base if ch.isalnum())
    username = base
    suffix = 1
    while username in taken:
        username = f"{base}{suffix}"
        suffix += 1
    taken.add(username)
    return username


def synthesize_users(student_ids, num_teachers):
    users = []
    username_taken = set()
    id_map = {}  # Student_ID -> userid (int)
    next_userid = 1000

    # Students
    for sid in student_ids:
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        username = make_username(first, last, username_taken)
        email = f"{username}@example.edu"
        pwd = rand_password(12)
        users.append({
            "userid": next_userid,
            "username": username,
            "firstname": first,
            "lastname": last,
            "email": email,
            "password": pwd,
            "auth": "manual",
            "role": "student"
        })
        id_map[sid] = next_userid
        next_userid += 1

    # Teachers / faculty (one or more, will be assigned as supervisors)
    teacher_ids = []
    for i in range(num_teachers):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        username = make_username(first, last, username_taken)
        email = f"{username}@faculty.example.edu"
        pwd = rand_password(14)
        users.append({
            "userid": next_userid,
            "username": username,
            "firstname": first,
            "lastname": last,
            "email": email,
            "password": pwd,
            "auth": "manual",
            "role": "teacher"
        })
        teacher_ids.append(next_userid)
        next_userid += 1

    return users, id_map, teacher_ids


def synthesize_courses(unique_course_ids):
    courses = []
    course_idx_map = {}  # Course_ID -> courseid (int index starting at 1)
    for i, cid in enumerate(sorted(unique_course_ids), start=1):
        discipline = random.choice(DISCIPLINES)
        template = random.choice(COURSE_FULLNAME_TEMPLATES)
        fullname = template.format(discipline)
        summary = f"{fullname} — core topics in {discipline}."
        courses.append({
            "courseid": i,
            "fullname": fullname,
            "shortname": str(cid),
            "categoryid": 1,
            "summary": summary
        })
        course_idx_map[cid] = i
    return courses, course_idx_map


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV file not found at {CSV_PATH}. Update CSV_PATH if needed.")

    df = pd.read_csv(CSV_PATH)
    # Normalize column names (strip whitespace)
    df.columns = [c.strip() for c in df.columns]

    # Required columns check
    required = ["Student_ID","Course_ID","Attendance_Percentage","Assignment_Score","Quiz_Score",
                "Midterm_Score","Final_Exam_Score","Forum_Participation","Video_Engagement_Hours",
                "Content_Access_Count","Login_Frequency_Per_Week","CLO1_Score","CLO2_Score","CLO3_Score","CLO4_Score"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"The CSV is missing required columns: {missing}")

    # Unique students and courses
    unique_students = df["Student_ID"].unique().tolist()
    unique_courses = df["Course_ID"].unique().tolist()

    # Synthesize users (students + teachers)
    users_list, student_id_to_userid, teacher_userids = synthesize_users(unique_students, num_teachers=len(unique_courses))
    # Create courses
    courses_list, courseid_map = synthesize_courses(unique_courses)

    # Enrollments: for each course, pick 1 supervising teacher at random and 5-10 students from that course
    enrollments = []
    # Build per-course student lists (rows in CSV)
    per_course_students = defaultdict(list)
    for _, row in df.iterrows():
        per_course_students[row["Course_ID"]].append(row["Student_ID"])

    for short_course_id, course_idx in courseid_map.items():
        students_in_course = list(dict.fromkeys(per_course_students.get(short_course_id, [])))  # unique
        # Ensure we have at least 5 students per course - if not, sample from global student pool
        if len(students_in_course) < 5:
            # add random other students to make it >=5 (without duplicates)
            pool = [s for s in unique_students if s not in students_in_course]
            add_needed = max(0, 5 - len(students_in_course))
            if pool and add_needed > 0:
                students_in_course += random.sample(pool, k=min(add_needed, len(pool)))

        # Select subset of students to enroll (5-10)
        num_enroll = random.randint(5, min(10, max(5, len(students_in_course))))
        if len(students_in_course) == 0:
            selected_students = []
        else:
            selected_students = random.sample(students_in_course, k=min(num_enroll, len(students_in_course)))

        # Student enrollments (roleid 5)
        for sid in selected_students:
            enrollments.append({"roleid": 5, "userid": student_id_to_userid[sid], "courseid": course_idx})

        # Teacher enrollment (roleid 3) - pick a teacher at random
        teacher_for_course = random.choice(teacher_userids)
        enrollments.append({"roleid": 3, "userid": teacher_for_course, "courseid": course_idx})

    # CLO frameworks and CLOs (per-course frameworks)
    clo_frameworks = []
    clos = []
    clo_assignments = []
    framework_id_counter = 1
    competency_id_counter = 1

    # assignments list (simple examples)
    assignments = []
    assignment_id_counter = 1

    for course in courses_list:
        fw_short = f"{course['shortname']}_Framework"
        fw_idnum = f"{course['shortname']}_FW_2025"
        clo_frameworks.append({
            "framework_id": framework_id_counter,
            "shortname": fw_short,
            "idnumber": fw_idnum,
            "description": f"Competency framework for {course['shortname']}"
        })

        # create 4 CLOs per course: CLO1..CLO4
        for clo_n in range(1,5):
            clo_short = f"CLO{clo_n}"
            idnum = f"{course['shortname']}_CLO{clo_n}"
            clos.append({
                "framework_id": framework_id_counter,
                "competency_id": competency_id_counter,
                "shortname": clo_short,
                "idnumber": idnum,
                "description": f"{clo_short} for {course['shortname']}"
            })
            # create mapping (clo_assignments)
            clo_assignments.append({
                "course_id": course["courseid"],
                "competency_id": competency_id_counter
            })
            competency_id_counter += 1

        # create a couple of assignments for the course
        assignments.append({
            "assignment_id": assignment_id_counter,
            "course_id": course["courseid"],
            "name": "Programming Assignment 1",
            "intro": "Implement the required tasks",
            "introformat": 1,
            "assignsubmission_file_enabled": 1
        })
        assignment_id_counter += 1
        assignments.append({
            "assignment_id": assignment_id_counter,
            "course_id": course["courseid"],
            "name": "Midterm Project",
            "intro": "Complete the midterm project",
            "introformat": 1,
            "assignsubmission_file_enabled": 1
        })
        assignment_id_counter += 1

        framework_id_counter += 1

    # Grades (assignment grades) - we'll create simple synthetic grades based on assignment score or final score if present
    grades = []
    clo_grades = []

    # build a mapping from Student_ID & Course_ID -> row (if multiple rows exist take first)
    grouped = df.groupby(["Student_ID", "Course_ID"]).first().reset_index()

    for _, row in grouped.iterrows():
        sid = row["Student_ID"]
        cid = row["Course_ID"]
        # map to user id and course numeric id
        if sid not in student_id_to_userid or cid not in courseid_map:
            continue
        userid = student_id_to_userid[sid]
        course_numeric = courseid_map[cid]

        # assign grades for the two sample assignments created earlier for that course:
        # Use Assignment_Score and Midterm/Final_Exam_Score to derive numbers if available
        base_assign_score = float(row.get("Assignment_Score", 0) or 0)
        midterm_score = float(row.get("Midterm_Score", 0) or 0)
        final_score = float(row.get("Final_Exam_Score", 0) or 0)

        # Normalize/clip if needed (we won't enforce scale)
        a1_grade = min(100, base_assign_score + random.uniform(-5, 5))
        a2_grade = min(100, midterm_score + random.uniform(-8, 8) if midterm_score > 0 else final_score * 0.8 + random.uniform(-10, 10))

        # find assignment ids for this course from assignments list
        course_assignments = [a for a in assignments if a["course_id"] == course_numeric]
        if course_assignments:
            grades.append({"studentid": userid, "grade": round(a1_grade, 2), "assignmentid": course_assignments[0]["assignment_id"]})
            if len(course_assignments) > 1:
                grades.append({"studentid": userid, "grade": round(a2_grade, 2), "assignmentid": course_assignments[1]["assignment_id"]})

        # CLO grades
        # Map CLO1..CLO4 columns if present
        for i in range(1,5):
            col = f"CLO{i}_Score"
            if col in df.columns:
                raw = row.get(col, None)
                if pd.isna(raw):
                    continue
                grade_val = float(raw)
                # find competency id: it's complex because we created all competencies in order.
                # We'll find the competency ids for this course by scanning clos list
                comp_ids_for_course = [c["competency_id"] for c in clos if c["framework_id"] == (course_numeric)]
                # However above mapping used framework_id_counter increment; simpler: derive competency id by:
                # Since clos were appended sequentially 4 per course and in order, competency index for course is:
                # (course_numeric - 1) * 4 + (i), so:
                competency_id = (course_numeric - 1) * 4 + i
                clo_grades.append({
                    "course_id": course_numeric,
                    "user_id": userid,
                    "competency_id": competency_id,
                    "grade": round(grade_val, 2),
                    "note": f"Auto-imported CLO{i} score"
                })

    # Prepare final JSON structures (without internal 'userid' helper on users)
    users_json_list = []
    for u in users_list:
        # remove 'userid' only on exported user - but we will keep it in the JSON for referential purposes
        users_json_list.append({
            "userid": u["userid"],
            "username": u["username"],
            "firstname": u["firstname"],
            "lastname": u["lastname"],
            "email": u["email"],
            "password": u["password"],
            "auth": u.get("auth", "manual"),
            "role": u.get("role", "student")
        })

    courses_json_list = []
    for c in courses_list:
        courses_json_list.append({
            "courseid": c["courseid"],
            "fullname": c["fullname"],
            "shortname": c["shortname"],
            "categoryid": c["categoryid"],
            "summary": c["summary"]
        })

    # Write individual JSON files
    def write_json(target, payload):
        with open(target, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    write_json(OUTPUT_DIR / "users.json", {"users": users_json_list})
    write_json(OUTPUT_DIR / "courses.json", {"courses": courses_json_list})
    write_json(OUTPUT_DIR / "enrollments.json", {"enrollments": enrollments})
    write_json(OUTPUT_DIR / "clo_frameworks.json", {"clo_frameworks": clo_frameworks})
    write_json(OUTPUT_DIR / "clos.json", {"clos": clos})
    write_json(OUTPUT_DIR / "clo_assignments.json", {"clo_assignments": clo_assignments})
    write_json(OUTPUT_DIR / "assignments.json", {"assignments": assignments})
    write_json(OUTPUT_DIR / "grades.json", {"grades": grades})
    write_json(OUTPUT_DIR / "clo_grades.json", {"clo_grades": clo_grades})

    # Combined export similar to the big JSON example you provided
    combined = {
        "users": users_json_list,
        "courses": courses_json_list,
        "enrollments": enrollments,
        "clo_frameworks": clo_frameworks,
        "clos": clos,
        "clo_assignments": clo_assignments,
        "assignments": assignments,
        "grades": grades,
        "clo_grades": clo_grades
    }
    write_json(OUTPUT_DIR / "moodle_like_export.json", combined)

    print("Generated JSON files in:", OUTPUT_DIR.resolve())
    print("Files:")
    for fname in ["users.json","courses.json","enrollments.json","clo_frameworks.json","clos.json",
                  "clo_assignments.json","assignments.json","grades.json","clo_grades.json","moodle_like_export.json"]:
        print(" -", fname)


if __name__ == "__main__":
    main()