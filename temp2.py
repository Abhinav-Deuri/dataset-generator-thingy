"""
moodle_bulk_loader.py
Refactored for modular operations with persistent users.json store.

Features:
- Creates course
- Creates users (from students.csv) and saves them into users.json
- Enrols users from users.json into course
- Uploads test scores from scores.csv into a grade item using core_grade_update_grades

Requirements:
pip install requests
Run on Windows / local dev server network-accessible.
"""

import csv
import requests
import json
import os
from typing import List, Dict

MOODLE_URL = "http://localhost/"
REST_TOKEN = "57b24932ffb3de6ab734febbda3f827b"
REST_ENDPOINT = f"{MOODLE_URL.rstrip('/')}/webservice/rest/server.php"
FORMAT = "json"

USERS_FILE = "users.json"


# ------------------------
# Helpers for Moodle calls
# ------------------------
def call_moodle(function: str, data: Dict):
    params = {
        "wstoken": REST_TOKEN,
        "wsfunction": function,
        "moodlewsrestformat": FORMAT
    }
    r = requests.post(REST_ENDPOINT, params=params, data=data)
    r.raise_for_status()
    j = r.json()
    if isinstance(j, dict) and j.get("exception"):
        raise Exception(f"Moodle error: {j}")
    return j


# ------------------------
# Local user storage helpers
# ------------------------
def load_users() -> List[Dict]:
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users: List[Dict]):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def append_users(new_users: List[Dict]):
    users = load_users()
    users.extend(new_users)
    save_users(users)


# ------------------------
# Moodle operations
# ------------------------
def create_course(fullname, shortname, categoryid=1, summary="Created by script"):
    data = {
        "courses[0][fullname]": fullname,
        "courses[0][shortname]": shortname,
        "courses[0][categoryid]": str(categoryid),
        "courses[0][summary]": summary,
    }
    return call_moodle("core_course_create_courses", data)


def create_users_from_csv(csvfile: str) -> List[Dict]:
    # prepare payload for Moodle
    payload = {}
    with open(csvfile, newline="", encoding="utf-8") as fh:
        reader = list(csv.DictReader(fh))
        for i, row in enumerate(reader):
            for k, v in (
                ("username", row.get("username") or row.get("email")),
                ("password", row.get("password", "TempPass123!")),
                ("firstname", row.get("fname", "Test")),
                ("lastname", row.get("lname", "Student")),
                ("email", row.get("email") or (row.get("username") + "@example.invalid")),
                ("auth", "manual"),
            ):
                payload[f"users[{i}][{k}]"] = v
    
    print("Payload being sent:", payload)
    res = call_moodle("core_user_create_users", payload)

    # enrich with original CSV data (username/email) + Moodle id
    enriched_users = []
    for r, row in zip(res, reader):
        enriched_users.append({
            "id": r["id"],
            "username": row.get("username") or row.get("email"),
            "email": row.get("email") or (row.get("username") + "@example.invalid"),
            "firstname": row.get("fname", "Test"),
            "lastname": row.get("lname", "Student"),
        })
    return enriched_users


def enrol_users_in_course(courseid: int, users: List[Dict], roleid=5):
    payload = {}
    for i, u in enumerate(users):
        payload[f"enrolments[{i}][roleid]"] = roleid
        payload[f"enrolments[{i}][userid]"] = u["id"]
        payload[f"enrolments[{i}][courseid]"] = courseid
    return call_moodle("enrol_manual_enrol_users", payload)


def upload_scores(scores_csv: str, courseid: int, gradeitemid: int, maxgrade=100.0):
    # Load mapping from local users.json
    users = load_users()
    username_to_userid = {u["username"]: u["id"] for u in users}

    payload = {}
    with open(scores_csv, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        line = 0
        for row in reader:
            username = row.get("username") or row.get("email")
            if username not in username_to_userid:
                print(f"WARNING: username {username} not found in local users.json - skipping")
                continue
            userid = username_to_userid[username]
            payload[f"gradeitems[0][itemid]"] = str(gradeitemid)
            payload[f"gradeitems[0][grades][{line}][userid]"] = str(userid)
            payload[f"gradeitems[0][grades][{line}][finalgrade]"] = str(row.get("score"))
            line += 1

    if line == 0:
        raise Exception("No valid rows to upload.")
    return call_moodle("core_grade_update_grades", payload)


# ------------------------
# CLI entrypoint
# ------------------------
def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True,
                        choices=["add_course", "add_students", "enroll_students", "add_grade"])
    parser.add_argument("--students", default="")
    parser.add_argument("--scores", default="")
    parser.add_argument("--course-fullname", default="")
    parser.add_argument("--course-shortname", default="")
    parser.add_argument("--categoryid", type=int, default=1)
    parser.add_argument("--courseid", type=int, default=0)
    parser.add_argument("--gradeitemid", type=int, default=0)
    args = parser.parse_args()

    if args.mode == "add_course":
        if args.course_fullname and args.course_shortname:
            print("Creating course...")
            course_res = create_course(args.course_fullname, args.course_shortname, args.categoryid)
            courseid = course_res[0]["id"]
            print("Course created with course id:", courseid)
        else:
            print("Failed: course fullname and shortname required")

    elif args.mode == "add_students":
        if args.students:
            print("Creating users from", args.students)
            users_res = create_users_from_csv(args.students)
            append_users(users_res)
            print("Created users and updated users.json")
        else:
            print("Failed: --students CSV required")

    elif args.mode == "enroll_students":
        if args.courseid:
            users = load_users()
            if not users:
                print("No users found in users.json, run --mode add_students first")
                return
            print(f"Enrolling {len(users)} users into course {args.courseid}")
            enrol_res = enrol_users_in_course(args.courseid, users)
            print("Enrol result:", enrol_res)
        else:
            print("Failed: --courseid required")

    elif args.mode == "add_grade":
        if args.scores and args.courseid and args.gradeitemid:
            print("Uploading grades...")
            grades_res = upload_scores(args.scores, args.courseid, args.gradeitemid)
            print("Grades upload response:", grades_res)
        else:
            print("Failed: --scores, --courseid, and --gradeitemid required")


if __name__ == "__main__":
    main()
