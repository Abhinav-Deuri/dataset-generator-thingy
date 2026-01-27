"""
moodle_bulk_loader.py
- Creates course
- Creates users (from students.csv)
- Enrols users into course
- Uploads test scores from scores.csv into a grade item using core_grade_update_grades

Requirements:
pip install requests
Run on Windows / local dev server network-accessible.
"""

import csv
import requests
import urllib.parse
import sys
import pandas as pd
from typing import List, Dict
import json

MOODLE_URL = "http://localhost/"
REST_TOKEN = "57b24932ffb3de6ab734febbda3f827b"
REST_ENDPOINT = f"{MOODLE_URL.rstrip('/')}/webservice/rest/server.php"
FORMAT = "json"

def call_moodle(function: str, data: Dict):
    params = {
        "wstoken": REST_TOKEN,
        "wsfunction": function,
        "moodlewsrestformat": FORMAT
    }
    # Moodle expects form-encoded data by default
    r = requests.post(REST_ENDPOINT, params=params, data=data)
    r.raise_for_status()
    j = r.json()
    # Moodle sometimes returns an error object
    if isinstance(j, dict) and j.get('exception'):
        raise Exception(f"Moodle error: {j}")
    return j

def create_course(fullname, shortname, categoryid=1, summary="Created by script"):
    data = {
        "courses[0][fullname]": fullname,
        "courses[0][shortname]": shortname,
        "courses[0][categoryid]": str(categoryid),
        "courses[0][summary]": summary,
    }
    return call_moodle("core_course_create_courses", data)

def create_users_from_csv(csvfile: str) -> List[Dict]:
    users = []
    with open(csvfile, newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        for i, row in enumerate(reader):
            # ensure minimal fields present
            username = row.get("username") or row.get("email")
            email = row.get("email") or f"{username}@example.invalid"
            user = {
                "username": username,
                "password": row.get("password","TempPass123!"),
                "firstname": row.get("fname","Test"),
                "lastname": row.get("lname","Student"),
                "email": email,
            }
            for k,v in user.items():
                users.append((i,k,v))
    # transform into moodle payload
    payload = {}
    # We need to group by user index; easier to re-read file
    with open(csvfile, newline='', encoding='utf-8') as fh:
        reader = list(csv.DictReader(fh))
        for i,row in enumerate(reader):
            for k,v in (("username", row.get("username") or row.get("email")),
                        ("password", row.get("password","TempPass123!")),
                        ("firstname", row.get("fname","Test")),
                        ("lastname", row.get("lname","Student")),
                        ("email", row.get("email") or (row.get("username") + "@example.invalid"))):
                payload[f"users[{i}][{k}]"] = v
    res = call_moodle("core_user_create_users", payload)
    
    # with open("users.json", 'w') as f:
    #     json.dump(res,)
    return res

def enrol_users_in_course(courseid: int, created_users: List[Dict], roleid=5):
    # roleid 5 = student by default
    payload = {}
    for i,u in enumerate(created_users):
        payload[f"enrolments[{i}][roleid]"] = roleid
        payload[f"enrolments[{i}][userid]"] = u["id"]
        payload[f"enrolments[{i}][courseid]"] = courseid
    # enrol_manual_enrol_users returns empty on success
    return call_moodle("enrol_manual_enrol_users", payload)

def upload_scores(scores_csv: str, courseid: int, gradeitemid: int, maxgrade=100.0):
    """
    Uses core_grade_update_grades to update a grade item for multiple users.

    Expected scores_csv columns: username,score
    You must ensure gradeitemid exists in mdl_grade_items for the course.
    """
    username_to_userid = {}
    # fetch users in course: get enrolled users via core_enrol_get_enrolled_users
    # this returns all users with their id and username
    enrolled = call_moodle("core_enrol_get_enrolled_users", {"courseid": courseid})
    for u in enrolled:
        username_to_userid[u["username"]] = u["id"]

    # Build payload for core_grade_update_grades
    # The webservice expects something like:
    # gradeitems[0][itemid] = <gradeitemid>
    # gradeitems[0][grades][0][userid] = <userid>
    # gradeitems[0][grades][0][finalgrade] = <value>
    payload = {}
    with open(scores_csv, newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        line = 0
        for row in reader:
            username = row.get("username") or row.get("email")
            if username not in username_to_userid:
                print(f"WARNING: username {username} not in enrolled users - skipping")
                continue
            userid = username_to_userid[username]
            payload[f"gradeitems[0][itemid]"] = str(gradeitemid)
            payload[f"gradeitems[0][grades][{line}][userid]"] = str(userid)
            payload[f"gradeitems[0][grades][{line}][finalgrade]"] = str(row.get("score"))
            # optional: provide feedback and feedbackformat
            # payload[f"gradeitems[0][grades][{line}][feedback]"] = "Good job"
            # payload[f"gradeitems[0][grades][{line}][feedbackformat]"] = 1
            line += 1

    if line == 0:
        raise Exception("No valid rows to upload.")
    return call_moodle("core_grade_update_grades", payload)

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="-1", help="Add mode\nAvailable modes are: (add_course, add_students, enroll_students_in_course, add_grade)")
    parser.add_argument("--students", default="students.csv")
    parser.add_argument("--scores", default="")
    parser.add_argument("--course-fullname", default="")
    parser.add_argument("--course-shortname", default="")
    parser.add_argument("--categoryid", type=int, default=1)
    # parser.add_argument("--gradeitemid", type=int, help="grade_item.id in mdl_grade_items for the test column")
    parser.add_argument("--courseid", type=int, default=1)
    args = parser.parse_args()

    print("MOODLE_URL", MOODLE_URL)
    print("REST TOKEN", REST_TOKEN)
    print("REST_ENDPOINT", REST_ENDPOINT)
    print("FORMAT", FORMAT)
    
    print()
    
    if args.mode == -1:
        print("Failed: mode is required.")
        return
    
    # 1. create course
    if args.mode == "add_course":
        if args.course_fullname and args.course_shortname and args.categoryid:
            print("Creating course...")
            course_res = create_course(args.course_fullname, args.course_shortname, args.categoryid)
            courseid = course_res[0]['id']
            print("Course created with course id:", courseid)
        else:
            print("Failed:\nCourse full-name, short-name and course id are required.")

    # 2. create users
    if args.mode == "add_students":
        if args.students:
            print("Creating users from", args.students)
            users_res = create_users_from_csv(args.students)
            print("Created users:", users_res)
        else:
            print("Failed:\nA csv file containing student data is required.")
        
    # 3. enrol users
    if args.mode == "enroll_students_in_course":
        if args.courseid and args.students:
            print("Enrolling users...")
            userids = pd.read_csv(args.students)["id"]
            enrol_res = enrol_users_in_course(args.courseid, args.students)
            print("Enrol result:", enrol_res)
        else:
            print("Failed:\nA csv file containing student data and the course id are required.")
    

    # 4. upload scores
    # print("Uploading scores from", args.scores)
    # grades_res = upload_scores(args.scores, courseid, args.gradeitemid)
    # print("Grades upload response:", grades_res)

if __name__ == "__main__":
    main()