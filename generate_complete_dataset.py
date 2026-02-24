"""
Complete Synthetic LMS Dataset Generator
Generates JSON files + CSV input file for ML pipeline using Faker + Pandas

Features:
- 200 students across 5 courses
- Realistic names/emails via Faker
- Complete engagement events
- CLO framework with competency tracking
- Input CSV for ML pipeline
- All 10 JSON files for system integration

Usage:
    python generate_complete_dataset.py
    python generate_complete_dataset.py --num-students 500 --num-courses 10
"""

import json
import random
import argparse
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from faker import Faker

fake = Faker()

# ─── Config ──────────────────────────────────────────────────────────────────
NUM_STUDENTS = 200
NUM_COURSES = 5
NUM_CLOS_PER_COURSE = 4
OUTPUT_DIR = "./json_data/"

# ─────────────────────────────────────────────────────────────────────────────
# ── 1. USERS ──────────────────────────────────────────────────────────────────
def generate_users(n):
    """Generate user records with Faker"""
    users = []
    for i in range(n):
        first = fake.first_name()
        last = fake.last_name()
        users.append({
            "userid": i + 1,
            "username": f"{first.lower()}.{last.lower()}{random.randint(1, 99)}",
            "firstname": first,
            "lastname": last,
            "email": fake.email(),
            "password": fake.password(length=12),
            "auth": "manual",
            "role": "student"
        })
    return users

# ── 2. COURSES ────────────────────────────────────────────────────────────────
COURSE_NAMES = [
    ("Introduction to Programming", "CS101"),
    ("Data Structures", "CS201"),
    ("Database Systems", "CS301"),
    ("Software Engineering", "CS401"),
    ("Machine Learning Fundamentals", "CS501"),
]

def generate_courses():
    """Generate course records"""
    courses = []
    for i, (name, short) in enumerate(COURSE_NAMES):
        courses.append({
            "courseid": i + 1,
            "fullname": name,
            "shortname": short,
            "categoryid": random.randint(1, 3),
            "summary": fake.paragraph(nb_sentences=3)
        })
    return courses

# ── 3. ENROLLMENTS ────────────────────────────────────────────────────────────
def generate_enrollments(users, courses):
    """Generate enrollment records"""
    enrollments = []
    for user in users:
        # Each student enrolls in 2–4 courses
        enrolled = random.sample(courses, k=random.randint(2, 4))
        for course in enrolled:
            enrollments.append({
                "roleid": 5,  # 5 = student in Moodle
                "userid": user["userid"],
                "courseid": course["courseid"]
            })
    return enrollments

# ── 4. CLO FRAMEWORKS ─────────────────────────────────────────────────────────
def generate_clo_frameworks(courses):
    """Generate CLO frameworks"""
    frameworks = []
    for course in courses:
        frameworks.append({
            "framework_id": course["courseid"],
            "shortname": f"CLO-{course['shortname']}",
            "idnumber": f"FW{course['courseid']:03d}",
            "description": f"Learning outcome framework for {course['fullname']}"
        })
    return frameworks

# ── 5. CLOs ───────────────────────────────────────────────────────────────────
CLO_TEMPLATES = [
    ("Understand core concepts", "Apply foundational knowledge"),
    ("Analyze and evaluate", "Demonstrate critical thinking"),
    ("Design and implement", "Build practical solutions"),
    ("Collaborate and communicate", "Work effectively in teams"),
]

def generate_clos(frameworks):
    """Generate CLO definitions"""
    clos = []
    competency_id = 1
    for fw in frameworks:
        for j in range(NUM_CLOS_PER_COURSE):
            short, desc = CLO_TEMPLATES[j]
            clos.append({
                "framework_id": fw["framework_id"],
                "competency_id": competency_id,
                "shortname": f"CLO{j+1}",
                "idnumber": f"CLO{competency_id:04d}",
                "description": f"{short}: {desc}"
            })
            competency_id += 1
    return clos

# ── 6. ASSIGNMENTS ────────────────────────────────────────────────────────────
def generate_assignments(courses):
    """Generate assignments"""
    assignments = []
    assignment_id = 1
    for course in courses:
        for _ in range(4):  # 4 assignments per course
            assignments.append({
                "assignment_id": assignment_id,
                "course_id": course["courseid"],
                "name": f"{fake.bs().title()} Assignment",
                "intro": fake.paragraph(nb_sentences=2),
                "introformat": 1,
                "assignsubmission_file_enabled": random.choice([0, 1])
            })
            assignment_id += 1
    return assignments

# ── 7. CLO ASSIGNMENTS ────────────────────────────────────────────────────────
def generate_clo_assignments(assignments, clos):
    """Generate CLO-assignment mappings"""
    clo_assignments = []
    for assignment in assignments:
        # Pick 1–2 CLOs from the same course
        course_clos = [c for c in clos if c["framework_id"] == assignment["course_id"]]
        linked = random.sample(course_clos, k=min(2, len(course_clos)))
        for clo in linked:
            clo_assignments.append({
                "course_id": assignment["course_id"],
                "assignment_id": assignment["assignment_id"],
                "competency_id": clo["competency_id"]
            })
    return clo_assignments

# ── 8. GRADES ─────────────────────────────────────────────────────────────────
def generate_grades(enrollments, assignments):
    """Generate assignment grades"""
    grades = []
    for enrollment in enrollments:
        course_assignments = [a for a in assignments if a["course_id"] == enrollment["courseid"]]
        for assignment in course_assignments:
            grades.append({
                "studentid": enrollment["userid"],
                "assignmentid": assignment["assignment_id"],
                "grade": round(random.uniform(40, 100), 2)
            })
    return grades

# ── 9. CLO GRADES ─────────────────────────────────────────────────────────────
def generate_clo_grades(enrollments, clos):
    """Generate CLO competency grades"""
    clo_grades = []
    for enrollment in enrollments:
        course_clos = [c for c in clos if c["framework_id"] == enrollment["courseid"]]
        for clo in course_clos:
            grade = round(random.uniform(40, 100), 2)
            clo_grades.append({
                "course_id": enrollment["courseid"],
                "user_id": enrollment["userid"],
                "competency_id": clo["competency_id"],
                "grade": grade,
                "note": fake.sentence() if random.random() > 0.7 else ""
            })
    return clo_grades

# ── 10. INPUT CSV (for ML pipeline) ───────────────────────────────────────────
def generate_input_csv(enrollments, users, clo_grades, login_summary=None):
    """Generate input CSV with all student performance metrics.

    login_summary: list of dicts from generate_login_summary(); used to populate
    Login_Count and Login_Frequency_Per_Week from real generated data.
    Falls back to random values if not provided.
    """
    # Build a quick lookup: user_id -> login summary row
    login_lookup = {}
    if login_summary:
        login_lookup = {row["user_id"]: row for row in login_summary}

    rows = []
    for enrollment in enrollments:
        user = next(u for u in users if u["userid"] == enrollment["userid"])
        course_id = enrollment["courseid"]

        # Pull CLO scores for this student+course
        student_clo_grades = [
            g for g in clo_grades
            if g["user_id"] == enrollment["userid"] and g["course_id"] == course_id
        ]

        clo_scores = {f"CLO{i+1}_Score": 0 for i in range(NUM_CLOS_PER_COURSE)}
        for i, g in enumerate(student_clo_grades[:NUM_CLOS_PER_COURSE]):
            clo_scores[f"CLO{i+1}_Score"] = g["grade"]

        # Use real login data if available
        uid = enrollment["userid"]
        if uid in login_lookup:
            login_count = login_lookup[uid]["total_logins"]
            login_freq = login_lookup[uid]["avg_logins_per_week"]
        else:
            login_count = random.randint(5, 30)
            login_freq = round(random.uniform(1, 14), 1)

        row = {
            "Student_ID": f"S{uid:04d}",
            "Course_ID": f"C{course_id:03d}",
            "Attendance_Percentage": round(random.uniform(60, 100), 1),
            "Assignment_Score": round(random.uniform(50, 100), 1),
            "Quiz_Score": round(random.uniform(50, 100), 1),
            "Midterm_Score": round(random.uniform(40, 100), 1),
            "Final_Exam_Score": round(random.uniform(40, 100), 1),
            "Forum_Participation": random.randint(0, 50),
            "Video_Engagement_Hours": round(random.uniform(0, 20), 2),
            "Content_Access_Count": random.randint(5, 100),
            "Login_Count": login_count,
            "Login_Frequency_Per_Week": login_freq,
            **clo_scores
        }
        rows.append(row)

    return pd.DataFrame(rows)

# ── 11. ENGAGEMENT EVENTS ─────────────────────────────────────────────────────
EVENT_TYPES = [
    "video_watched", "forum_post", "content_accessed",
    "quiz_attempted", "assignment_submitted"
]

def generate_engagement_events(enrollments, assignments, n_events=2000):
    """Generate non-login engagement events"""
    events = []
    for _ in range(n_events):
        enrollment = random.choice(enrollments)
        course_assignments = [a for a in assignments if a["course_id"] == enrollment["courseid"]]
        module_id = random.choice(course_assignments)["assignment_id"] if course_assignments else 0

        events.append({
            "event_type": random.choice(EVENT_TYPES),
            "timestamp": fake.date_time_between(start_date="-6M", end_date="now").isoformat(),
            "user_id": enrollment["userid"],
            "course_id": enrollment["courseid"],
            "module_id": module_id,
            "context": {
                "duration_seconds": random.randint(30, 3600) if random.random() > 0.5 else None,
                "completion": random.choice([True, False]),
                "ip_address": fake.ipv4()
            }
        })

    events.sort(key=lambda x: x["timestamp"])
    return events

# ── 12. LOGIN EVENTS ──────────────────────────────────────────────────────────
def generate_login_events(users, min_logins=5, max_logins=30):
    """Generate dedicated login events per user.

    Login is a system-level action (not tied to a specific course or module),
    so course_id and module_id are set to None.
    """
    login_events = []
    for user in users:
        n_logins = random.randint(min_logins, max_logins)
        for _ in range(n_logins):
            login_events.append({
                "event_type": "login",
                "timestamp": fake.date_time_between(start_date="-6M", end_date="now").isoformat(),
                "user_id": user["userid"],
                "course_id": None,
                "module_id": None,
                "context": {
                    "ip_address": fake.ipv4(),
                    "user_agent": fake.user_agent(),
                    "success": True
                }
            })

    login_events.sort(key=lambda x: x["timestamp"])
    return login_events

# ── 13. LOGIN SUMMARY ─────────────────────────────────────────────────────────
SEMESTER_WEEKS = 24  # ~6 months

def generate_login_summary(login_events, users):
    """Summarize login counts, first/last login, and weekly frequency per user."""
    from collections import defaultdict
    user_logins = defaultdict(list)
    for event in login_events:
        user_logins[event["user_id"]].append(event["timestamp"])

    summary = []
    for user in users:
        logins = sorted(user_logins.get(user["userid"], []))
        total = len(logins)
        summary.append({
            "user_id": user["userid"],
            "username": user["username"],
            "total_logins": total,
            "avg_logins_per_week": round(total / SEMESTER_WEEKS, 2),
            "first_login": logins[0] if logins else None,
            "last_login": logins[-1] if logins else None,
        })
    return summary

# ── SAVE FUNCTIONS ────────────────────────────────────────────────────────────
def save_json(data, filename):
    """Save data to JSON file"""
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(f"{OUTPUT_DIR}{filename}", "w") as f:
        json.dump(data, f, indent=2)
    print(f"  ✓ {filename:40s} ({len(data):6d} records)")

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main(num_students=NUM_STUDENTS, num_courses=NUM_COURSES, num_events=2000):
    """Generate complete dataset"""
    print(f"\n{'='*70}")
    print("COMPLETE SYNTHETIC LMS DATASET GENERATOR")
    print(f"{'='*70}")
    print(f"Students:  {num_students}")
    print(f"Courses:   {num_courses}")
    print(f"Events:    {num_events}")
    print(f"Output:    {OUTPUT_DIR}")
    print(f"{'='*70}\n")
    
    print("Generating data...\n")
    
    users = generate_users(num_students)
    courses = generate_courses()[:num_courses]
    enrollments = generate_enrollments(users, courses)
    frameworks = generate_clo_frameworks(courses)
    clos = generate_clos(frameworks)
    assignments = generate_assignments(courses)
    clo_assigns = generate_clo_assignments(assignments, clos)
    grades = generate_grades(enrollments, assignments)
    clo_grades = generate_clo_grades(enrollments, clos)
    events = generate_engagement_events(enrollments, assignments, n_events=num_events)
    login_events = generate_login_events(users)
    login_summary = generate_login_summary(login_events, users)
    csv_df = generate_input_csv(enrollments, users, clo_grades, login_summary=login_summary)

    print("Saving JSON files...\n")

    save_json(users, "users.json")
    save_json(courses, "courses.json")
    save_json(enrollments, "enrollments.json")
    save_json(frameworks, "clo_frameworks.json")
    save_json(clos, "clos.json")
    save_json(assignments, "assignments.json")
    save_json(clo_assigns, "clo_assignments.json")
    save_json(grades, "grades.json")
    save_json(clo_grades, "clo_grades.json")
    save_json(events, "engagement_events.json")
    save_json(login_events, "login_events.json")
    save_json(login_summary, "login_counts.json")

    print("\nSaving CSV file...\n")
    csv_df.to_csv(f"{OUTPUT_DIR}input_students.csv", index=False)
    print(f"  ✓ input_students.csv{' ':30s} ({len(csv_df):6d} rows)")

    print(f"\n{'='*70}")
    print("GENERATION COMPLETE")
    print(f"{'='*70}")
    print(f"✓ 12 JSON files generated (incl. login_events.json, login_counts.json)")
    print(f"✓ 1 CSV file generated (input_students.csv)")
    print(f"✓ All files saved to: {OUTPUT_DIR}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate complete synthetic LMS dataset"
    )
    parser.add_argument(
        "--num-students",
        type=int,
        default=NUM_STUDENTS,
        help=f"Number of students (default: {NUM_STUDENTS})"
    )
    parser.add_argument(
        "--num-courses",
        type=int,
        default=NUM_COURSES,
        help=f"Number of courses (default: {NUM_COURSES})"
    )
    parser.add_argument(
        "--num-events",
        type=int,
        default=2000,
        help="Number of engagement events (default: 2000)"
    )
    
    args = parser.parse_args()
    
    # Set random seeds for reproducibility
    random.seed(42)
    np.random.seed(42)
    Faker.seed(42)
    
    main(
        num_students=args.num_students,
        num_courses=args.num_courses,
        num_events=args.num_events
    )
