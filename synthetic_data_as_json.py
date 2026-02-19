"""
Educational Dataset Generator
Generates realistic LMS datasets with students, courses, CLOs, quizzes, and engagement data.

Usage:
    python synthetic_data_as_json.py --num-courses 15 --students 600 --seed 42 --output-dir ./json_data
"""

import json
import random
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple
from faker import Faker
import math

# Initialize Faker
fake = Faker()

# ============================================================================
# CONFIGURATION & CONSTANTS
# ============================================================================

DEPARTMENTS = {
    "CS": "Computer Science",
    "IT": "Information Technology",
    "DS": "Data Science",
    "SE": "Software Engineering",
    "BA": "Business Analytics",
    "CY": "Cybersecurity"
}

COURSE_NAMES = [
    "Introduction to Python Programming",
    "Data Structures and Algorithms",
    "Web Development Fundamentals",
    "Database Management Systems",
    "Machine Learning Basics",
    "Computer Networks",
    "Software Engineering Principles",
    "Operating Systems",
    "Artificial Intelligence",
    "Cybersecurity Fundamentals",
    "Mobile App Development",
    "Cloud Computing",
    "Digital Marketing Analytics",
    "Statistics for Data Science",
    "Business Intelligence"
]

SEMESTERS = ["Fall 2024", "Spring 2025", "Summer 2024", "Fall 2023", "Spring 2024"]

MAJORS = [
    "Computer Science",
    "Information Technology",
    "Data Science",
    "Software Engineering",
    "Business Analytics",
    "Cybersecurity"
]

BLOOM_LEVELS = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]

ENGAGEMENT_LEVELS = ["low", "medium", "high"]

QUESTION_TYPES = ["multiple_choice", "true_false", "short_answer"]

EVENT_TYPES = [
    "video_watched",
    "resource_downloaded",
    "forum_post_created",
    "forum_post_viewed",
    "assignment_viewed",
    "quiz_attempted",
    "page_viewed",
    "file_uploaded",
    "chat_message_sent",
    "grade_viewed"
]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def generate_student_id(index: int) -> int:
    """Generate student ID starting from 10001"""
    return 10001 + index

def generate_course_id(index: int) -> int:
    """Generate course ID starting from 100"""
    return 100 + index

def generate_quiz_id(index: int) -> int:
    """Generate quiz ID starting from 500"""
    return 500 + index

def generate_question_id(index: int) -> int:
    """Generate globally unique question ID starting from 1"""
    return 1 + index

def generate_enrollment_id(index: int) -> int:
    """Generate enrollment ID starting from 2000"""
    return 2000 + index

def generate_attempt_id(index: int) -> int:
    """Generate attempt ID starting from 9000"""
    return 9000 + index

def generate_event_id(index: int) -> int:
    """Generate event ID starting from 50000"""
    return 50000 + index

def get_department_code(course_name: str) -> str:
    """Map course name to department code"""
    if "Python" in course_name or "Data Structures" in course_name or "Networks" in course_name or "Operating" in course_name or "Artificial" in course_name:
        return "CS"
    elif "Web" in course_name or "Mobile" in course_name or "Cloud" in course_name:
        return "IT"
    elif "Machine Learning" in course_name or "Statistics" in course_name or "Analytics" in course_name:
        return "DS"
    elif "Software Engineering" in course_name:
        return "SE"
    elif "Business" in course_name or "Intelligence" in course_name:
        return "BA"
    elif "Cybersecurity" in course_name:
        return "CY"
    return "CS"

def generate_course_code(dept_code: str, index: int) -> str:
    """Generate course code like CS101, IT202"""
    course_num = 100 + (index % 10) * 10 + (index // 10)
    return f"{dept_code}{course_num}"

def random_date_in_range(start: datetime, end: datetime) -> datetime:
    """Generate random datetime between start and end"""
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)

def random_time_in_business_hours(date: datetime) -> datetime:
    """Add random time between 7 AM and 11 PM"""
    hour = random.randint(7, 22)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    return date.replace(hour=hour, minute=minute, second=second)

def calculate_attempt_probability(base_ability: float, difficulty: str) -> float:
    """Calculate probability of correct answer based on ability and difficulty"""
    difficulty_value = {"easy": 0.3, "medium": 0.5, "hard": 0.7}
    base_prob = base_ability - difficulty_value.get(difficulty, 0.5) + 0.5
    noise = random.uniform(-0.15, 0.15)
    probability = max(0.1, min(0.95, base_prob + noise))
    return probability

def get_event_duration(event_type: str) -> int:
    """Get duration in seconds for event type"""
    durations = {
        "video_watched": random.randint(180, 1800),
        "resource_downloaded": random.randint(5, 30),
        "forum_post_created": random.randint(120, 600),
        "forum_post_viewed": random.randint(30, 300),
        "assignment_viewed": random.randint(60, 600),
        "quiz_attempted": random.randint(300, 3600),
        "page_viewed": random.randint(30, 300),
        "file_uploaded": random.randint(30, 180),
        "chat_message_sent": random.randint(10, 60),
        "grade_viewed": random.randint(10, 120)
    }
    return durations.get(event_type, 60)

def get_engagement_event_types(engagement_level: str) -> List[str]:
    """Get preferred event types based on engagement level"""
    if engagement_level == "high":
        return ["video_watched", "forum_post_created", "resource_downloaded", "quiz_attempted", "assignment_viewed"]
    elif engagement_level == "medium":
        return EVENT_TYPES
    else:  # low
        return ["page_viewed", "assignment_viewed", "grade_viewed", "resource_downloaded"]

def get_event_count(engagement_level: str) -> int:
    """Get number of engagement events based on engagement level"""
    if engagement_level == "low":
        return random.randint(20, 40)
    elif engagement_level == "medium":
        return random.randint(40, 70)
    else:  # high
        return random.randint(70, 100)

# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

def generate_students(num_students: int) -> List[Dict]:
    """Generate student records"""
    students = []
    for i in range(num_students):
        first_name = fake.first_name()
        last_name = fake.last_name()
        
        # Normal distribution for base_ability (mean=0.7, std=0.15)
        base_ability = max(0.0, min(1.0, random.gauss(0.7, 0.15)))
        
        # Engagement level distribution: 20% low, 50% medium, 30% high
        rand = random.random()
        if rand < 0.2:
            engagement_level = "low"
        elif rand < 0.7:
            engagement_level = "medium"
        else:
            engagement_level = "high"
        
        students.append({
            "student_id": generate_student_id(i),
            "first_name": first_name,
            "last_name": last_name,
            "full_name": f"{first_name} {last_name}",
            "email": f"{first_name.lower()}.{last_name.lower()}@university.edu",
            "enrollment_date": (datetime.now() - timedelta(days=random.randint(30, 365))).strftime("%Y-%m-%d"),
            "base_ability": round(base_ability, 3),
            "engagement_level": engagement_level,
            "year": random.randint(1, 4),
            "major": random.choice(MAJORS)
        })
    
    return students

def generate_courses(num_courses: int) -> List[Dict]:
    """Generate course records"""
    courses = []
    used_names = set()
    
    for i in range(num_courses):
        # Ensure unique course names
        course_name = random.choice(COURSE_NAMES)
        while course_name in used_names:
            course_name = random.choice(COURSE_NAMES)
        used_names.add(course_name)
        
        dept_code = get_department_code(course_name)
        course_code = generate_course_code(dept_code, i)
        
        semester = random.choice(SEMESTERS)
        # Parse semester to get year and season
        season, year = semester.split()
        year = int(year)
        
        # Generate start date based on semester
        if season == "Fall":
            start_date = datetime(year, 8, 15)
        elif season == "Spring":
            start_date = datetime(year, 1, 15)
        else:  # Summer
            start_date = datetime(year, 6, 1)
        
        end_date = start_date + timedelta(days=random.randint(90, 120))
        
        courses.append({
            "course_id": generate_course_id(i),
            "course_code": course_code,
            "course_name": course_name,
            "semester": semester,
            "credits": random.choice([3, 4]),
            "instructor": f"Dr. {fake.last_name()}",
            "department": DEPARTMENTS.get(dept_code, "Computer Science"),
            "description": f"This course covers the fundamentals of {course_name.lower()}.",
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "max_students": random.randint(40, 60)
        })
    
    return courses

def generate_clo_frameworks(courses: List[Dict]) -> Tuple[List[Dict], Dict]:
    """Generate CLO frameworks and CLOs"""
    frameworks = []
    clo_map = {}  # course_id -> list of CLOs
    
    for course in courses:
        course_id = course["course_id"]
        course_name = course["course_name"]
        
        # Generate 4-8 CLOs per course
        num_clos = random.randint(4, 8)
        clos = []
        
        # Distribute weights to sum to 1.0
        weights = [random.random() for _ in range(num_clos)]
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]
        
        for j in range(num_clos):
            clo_id = f"CLO-{j+1}"
            bloom_level = random.choice(BLOOM_LEVELS)
            
            clos.append({
                "clo_id": clo_id,
                "description": f"Students will be able to {bloom_level.lower()} key concepts in {course_name}.",
                "bloom_level": bloom_level,
                "weight": round(weights[j], 2),
                "assessment_plan": {
                    "formative_weight": 0.4,
                    "summative_weight": 0.6
                }
            })
        
        framework = {
            "course_id": course_id,
            "course_name": course_name,
            "clos": clos
        }
        frameworks.append(framework)
        clo_map[course_id] = clos
    
    return frameworks, clo_map

def generate_assignments(courses: List[Dict], clo_map: Dict) -> Tuple[List[Dict], Dict]:
    """Generate quiz/assignment records with questions"""
    assignments = []
    question_id_counter = 0
    question_map = {}  # question_id -> question details
    
    for course in courses:
        course_id = course["course_id"]
        start_date = datetime.strptime(course["start_date"], "%Y-%m-%d")
        end_date = datetime.strptime(course["end_date"], "%Y-%m-%d")
        
        # Generate 5-12 quizzes per course
        num_quizzes = random.randint(5, 12)
        
        for q in range(num_quizzes):
            quiz_id = generate_quiz_id(len(assignments) * 12 + q)
            
            # Quiz available dates within course duration
            available_from = random_date_in_range(start_date, end_date - timedelta(days=30))
            available_until = available_from + timedelta(days=random.randint(7, 30))
            
            # Generate 8-15 questions per quiz
            num_questions = random.randint(8, 15)
            questions = []
            
            for qn in range(num_questions):
                question_id = generate_question_id(question_id_counter)
                question_id_counter += 1
                
                difficulty = random.choices(
                    ["easy", "medium", "hard"],
                    weights=[0.4, 0.4, 0.2]
                )[0]
                
                question = {
                    "question_id": question_id,
                    "quiz_id": quiz_id,
                    "question_number": qn + 1,
                    "text": f"Question {qn + 1} about {course['course_name']}",
                    "type": random.choice(QUESTION_TYPES),
                    "points": random.choice([1, 2, 3, 5, 10]),
                    "difficulty": difficulty
                }
                questions.append(question)
                
                # Store question details for later use
                question_map[question_id] = {
                    "quiz_id": quiz_id,
                    "course_id": course_id,
                    "difficulty": difficulty,
                    "points": question["points"]
                }
            
            assignment = {
                "quiz_id": quiz_id,
                "course_id": course_id,
                "title": f"{course['course_code']} Quiz {q + 1}",
                "description": f"Quiz covering topics from {course['course_name']}",
                "time_limit_minutes": random.choice([30, 45, 60, 90]),
                "passing_score": random.choice([60, 65, 70, 75]),
                "available_from": available_from.strftime("%Y-%m-%d"),
                "available_until": available_until.strftime("%Y-%m-%d"),
                "questions": questions
            }
            assignments.append(assignment)
    
    return assignments, question_map

def generate_clo_assignments(assignments: List[Dict], clo_map: Dict) -> List[Dict]:
    """Generate CLO-question mappings"""
    clo_assignments = []
    
    for assignment in assignments:
        course_id = assignment["course_id"]
        course_clos = clo_map.get(course_id, [])
        
        for question in assignment["questions"]:
            question_id = question["question_id"]
            quiz_id = question["quiz_id"]
            
            # Map to random CLO from course
            if course_clos:
                clo = random.choice(course_clos)
                clo_assignments.append({
                    "question_id": question_id,
                    "quiz_id": quiz_id,
                    "course_id": course_id,
                    "clo_id": clo["clo_id"],
                    "clo_description": clo["description"],
                    "bloom_level": clo["bloom_level"]
                })
    
    return clo_assignments

def generate_enrollments(students: List[Dict], courses: List[Dict]) -> List[Dict]:
    """Generate enrollment records"""
    enrollments = []
    enrollment_id_counter = 0
    
    for course in courses:
        course_id = course["course_id"]
        max_students = course["max_students"]
        start_date = datetime.strptime(course["start_date"], "%Y-%m-%d")
        
        # Randomly select 30-50 students for this course
        num_enrolled = random.randint(min(30, len(students)), min(max_students, len(students)))
        enrolled_students = random.sample(students, num_enrolled)
        
        for student in enrolled_students:
            student_id = student["student_id"]
            
            # Enrollment date 7-30 days before course start
            enrollment_date = start_date - timedelta(days=random.randint(7, 30))
            
            # 90% active, 10% dropped
            status = "active" if random.random() < 0.9 else "dropped"
            
            # Enrollment type distribution: 85% regular, 10% audit, 5% honors
            rand = random.random()
            if rand < 0.85:
                enrollment_type = "regular"
            elif rand < 0.95:
                enrollment_type = "audit"
            else:
                enrollment_type = "honors"
            
            enrollments.append({
                "enrollment_id": generate_enrollment_id(enrollment_id_counter),
                "course_id": course_id,
                "student_id": student_id,
                "enrollment_date": enrollment_date.strftime("%Y-%m-%d"),
                "status": status,
                "enrollment_type": enrollment_type
            })
            enrollment_id_counter += 1
    
    return enrollments

def generate_student_attempts(
    enrollments: List[Dict],
    assignments: List[Dict],
    students_dict: Dict,
    question_map: Dict
) -> List[Dict]:
    """Generate student attempt records"""
    attempts = []
    attempt_id_counter = 0
    
    # Create lookup for active enrollments
    active_enrollments = {
        (e["course_id"], e["student_id"]): e
        for e in enrollments
        if e["status"] == "active"
    }
    
    for assignment in assignments:
        course_id = assignment["course_id"]
        quiz_id = assignment["quiz_id"]
        available_from = datetime.strptime(assignment["available_from"], "%Y-%m-%d")
        available_until = datetime.strptime(assignment["available_until"], "%Y-%m-%d")
        
        # Get all students enrolled in this course
        course_enrollments = [
            e for e in enrollments
            if e["course_id"] == course_id and e["status"] == "active"
        ]
        
        for enrollment in course_enrollments:
            student_id = enrollment["student_id"]
            student = students_dict.get(student_id)
            
            if not student:
                continue
            
            # Student attempts 70-100% of quiz questions
            num_questions = len(assignment["questions"])
            num_attempts = random.randint(
                int(num_questions * 0.7),
                num_questions
            )
            
            attempted_questions = random.sample(assignment["questions"], num_attempts)
            
            for question in attempted_questions:
                question_id = question["question_id"]
                difficulty = question["difficulty"]
                points = question["points"]
                
                # Calculate if correct
                probability = calculate_attempt_probability(student["base_ability"], difficulty)
                is_correct = random.random() < probability
                
                points_earned = points if is_correct else 0
                
                # Calculate time spent
                base_time = {"easy": 60, "medium": 120, "hard": 180}[difficulty]
                time_multiplier = 2.0 - student["base_ability"]
                time_spent = int(base_time * time_multiplier * random.uniform(0.7, 1.3))
                
                # Random timestamp within quiz availability
                timestamp = random_date_in_range(available_from, available_until)
                timestamp = random_time_in_business_hours(timestamp)
                
                attempts.append({
                    "attempt_id": generate_attempt_id(attempt_id_counter),
                    "student_id": student_id,
                    "quiz_id": quiz_id,
                    "question_id": question_id,
                    "is_correct": is_correct,
                    "points_earned": points_earned,
                    "points_possible": points,
                    "time_spent_seconds": time_spent,
                    "attempt_number": 1,
                    "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S")
                })
                attempt_id_counter += 1
    
    return attempts

def generate_engagement_events(
    enrollments: List[Dict],
    courses_dict: Dict,
    students_dict: Dict
) -> List[Dict]:
    """Generate engagement event records"""
    events = []
    event_id_counter = 0
    
    # Create lookup for active enrollments
    active_enrollments = [e for e in enrollments if e["status"] == "active"]
    
    for enrollment in active_enrollments:
        student_id = enrollment["student_id"]
        course_id = enrollment["course_id"]
        
        student = students_dict.get(student_id)
        course = courses_dict.get(course_id)
        
        if not student or not course:
            continue
        
        # Get number of events based on engagement level
        num_events = get_event_count(student["engagement_level"])
        
        # Get preferred event types
        preferred_types = get_engagement_event_types(student["engagement_level"])
        
        start_date = datetime.strptime(course["start_date"], "%Y-%m-%d")
        end_date = datetime.strptime(course["end_date"], "%Y-%m-%d")
        
        for _ in range(num_events):
            event_type = random.choice(preferred_types)
            duration = get_event_duration(event_type)
            
            timestamp = random_date_in_range(start_date, end_date)
            timestamp = random_time_in_business_hours(timestamp)
            
            events.append({
                "event_id": generate_event_id(event_id_counter),
                "student_id": student_id,
                "course_id": course_id,
                "event_type": event_type,
                "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "duration_seconds": duration,
                "resource_id": random.randint(1000, 9999),
                "session_id": f"session_{random.randint(10000, 99999)}"
            })
            event_id_counter += 1
    
    return events

# ============================================================================
# MAIN GENERATION FUNCTION
# ============================================================================

def generate_dataset(num_courses: int, num_students: int, seed: int, output_dir: str):
    """Generate complete dataset"""
    random.seed(seed)
    Faker.seed(seed)
    
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True, parents=True)
    
    print(f"\n{'='*70}")
    print("EDUCATIONAL DATASET GENERATOR")
    print(f"{'='*70}")
    print(f"Generating dataset with:")
    print(f"  - Courses: {num_courses}")
    print(f"  - Students: {num_students}")
    print(f"  - Seed: {seed}")
    print(f"  - Output: {output_path.resolve()}")
    print(f"{'='*70}\n")
    
    # Generate students
    print("[1/8] Generating students...")
    students = generate_students(num_students)
    students_dict = {s["student_id"]: s for s in students}
    print(f"      ✓ Generated {len(students)} students")
    
    # Generate courses
    print("[2/8] Generating courses...")
    courses = generate_courses(num_courses)
    courses_dict = {c["course_id"]: c for c in courses}
    print(f"      ✓ Generated {len(courses)} courses")
    
    # Generate CLO frameworks
    print("[3/8] Generating CLO frameworks...")
    frameworks, clo_map = generate_clo_frameworks(courses)
    total_clos = sum(len(f["clos"]) for f in frameworks)
    print(f"      ✓ Generated {len(frameworks)} frameworks with {total_clos} CLOs")
    
    # Generate assignments
    print("[4/8] Generating assignments and questions...")
    assignments, question_map = generate_assignments(courses, clo_map)
    total_questions = sum(len(a["questions"]) for a in assignments)
    print(f"      ✓ Generated {len(assignments)} assignments with {total_questions} questions")
    
    # Generate CLO-question mappings
    print("[5/8] Generating CLO-question mappings...")
    clo_assignments = generate_clo_assignments(assignments, clo_map)
    print(f"      ✓ Generated {len(clo_assignments)} mappings")
    
    # Generate enrollments
    print("[6/8] Generating enrollments...")
    enrollments = generate_enrollments(students, courses)
    print(f"      ✓ Generated {len(enrollments)} enrollments")
    
    # Generate student attempts
    print("[7/8] Generating student attempts...")
    attempts = generate_student_attempts(enrollments, assignments, students_dict, question_map)
    print(f"      ✓ Generated {len(attempts)} student attempts")
    
    # Generate engagement events
    print("[8/8] Generating engagement events...")
    events = generate_engagement_events(enrollments, courses_dict, students_dict)
    print(f"      ✓ Generated {len(events)} engagement events")
    
    # Write JSON files
    print(f"\n{'='*70}")
    print("Writing JSON files...")
    print(f"{'='*70}\n")
    
    files_written = {
        "students.json": students,
        "courses.json": courses,
        "clo_frameworks.json": frameworks,
        "assignments.json": assignments,
        "clo_assignments.json": clo_assignments,
        "enrollments.json": enrollments,
        "student_attempts.json": attempts,
        "engagement_events.json": events
    }
    
    for filename, data in files_written.items():
        filepath = output_path / filename
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✓ {filename:30s} ({len(data):6d} records)")
    
    # Print summary
    print(f"\n{'='*70}")
    print("DATASET SUMMARY")
    print(f"{'='*70}")
    print(f"Students:              {len(students)}")
    print(f"Courses:               {len(courses)}")
    print(f"CLO Frameworks:        {len(frameworks)}")
    print(f"Total CLOs:            {total_clos}")
    print(f"Assignments/Quizzes:   {len(assignments)}")
    print(f"Total Questions:       {total_questions}")
    print(f"CLO-Question Mappings: {len(clo_assignments)}")
    print(f"Enrollments:           {len(enrollments)}")
    print(f"Student Attempts:      {len(attempts)}")
    print(f"Engagement Events:     {len(events)}")
    print(f"Output Directory:      {output_path.resolve()}")
    print(f"{'='*70}\n")

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate realistic educational LMS dataset"
    )
    parser.add_argument(
        "--num-courses",
        type=int,
        default=15,
        help="Number of courses to generate (default: 15)"
    )
    parser.add_argument(
        "--students",
        type=int,
        default=600,
        help="Number of students to generate (default: 600)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="json_data",
        help="Output directory for JSON files (default: json_data)"
    )
    
    args = parser.parse_args()
    
    generate_dataset(
        num_courses=args.num_courses,
        num_students=args.students,
        seed=args.seed,
        output_dir=args.output_dir
    )
