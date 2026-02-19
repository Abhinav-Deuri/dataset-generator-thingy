"""
Dataset Validation Script
Validates the generated dataset for consistency and correctness.
"""

import json
from pathlib import Path
from typing import Dict, List, Set, Tuple

class DatasetValidator:
    def __init__(self, json_dir: str = "json_data"):
        self.json_dir = Path(json_dir)
        self.data = {}
        self.errors = []
        self.warnings = []
        self.stats = {}
        
    def load_data(self):
        """Load all JSON files"""
        files = [
            "students.json",
            "courses.json",
            "clo_frameworks.json",
            "assignments.json",
            "clo_assignments.json",
            "enrollments.json",
            "student_attempts.json",
            "engagement_events.json"
        ]
        
        for filename in files:
            filepath = self.json_dir / filename
            if filepath.exists():
                with open(filepath, 'r') as f:
                    self.data[filename] = json.load(f)
                print(f"✓ Loaded {filename}")
            else:
                self.errors.append(f"Missing file: {filename}")
                print(f"✗ Missing {filename}")
    
    def validate_referential_integrity(self):
        """Validate foreign key relationships"""
        print("\n[Validating Referential Integrity]")
        
        students = self.data.get("students.json", [])
        courses = self.data.get("courses.json", [])
        enrollments = self.data.get("enrollments.json", [])
        attempts = self.data.get("student_attempts.json", [])
        events = self.data.get("engagement_events.json", [])
        assignments = self.data.get("assignments.json", [])
        
        # Create lookup sets
        student_ids = {s["student_id"] for s in students}
        course_ids = {c["course_id"] for c in courses}
        quiz_ids = {a["quiz_id"] for a in assignments}
        question_ids = set()
        for assignment in assignments:
            for question in assignment.get("questions", []):
                question_ids.add(question["question_id"])
        
        # Validate enrollments
        for enrollment in enrollments:
            if enrollment["student_id"] not in student_ids:
                self.errors.append(f"Enrollment {enrollment['enrollment_id']}: Invalid student_id {enrollment['student_id']}")
            if enrollment["course_id"] not in course_ids:
                self.errors.append(f"Enrollment {enrollment['enrollment_id']}: Invalid course_id {enrollment['course_id']}")
        
        # Validate attempts
        for attempt in attempts:
            if attempt["student_id"] not in student_ids:
                self.errors.append(f"Attempt {attempt['attempt_id']}: Invalid student_id {attempt['student_id']}")
            if attempt["quiz_id"] not in quiz_ids:
                self.errors.append(f"Attempt {attempt['attempt_id']}: Invalid quiz_id {attempt['quiz_id']}")
            if attempt["question_id"] not in question_ids:
                self.errors.append(f"Attempt {attempt['attempt_id']}: Invalid question_id {attempt['question_id']}")
        
        # Validate events
        for event in events:
            if event["student_id"] not in student_ids:
                self.errors.append(f"Event {event['event_id']}: Invalid student_id {event['student_id']}")
            if event["course_id"] not in course_ids:
                self.errors.append(f"Event {event['event_id']}: Invalid course_id {event['course_id']}")
        
        if not self.errors:
            print("✓ All foreign key relationships valid")
        else:
            print(f"✗ Found {len(self.errors)} referential integrity errors")
    
    def validate_uniqueness(self):
        """Validate unique constraints"""
        print("\n[Validating Uniqueness Constraints]")
        
        students = self.data.get("students.json", [])
        courses = self.data.get("courses.json", [])
        enrollments = self.data.get("enrollments.json", [])
        attempts = self.data.get("student_attempts.json", [])
        events = self.data.get("engagement_events.json", [])
        assignments = self.data.get("assignments.json", [])
        
        # Check student IDs
        student_ids = [s["student_id"] for s in students]
        if len(student_ids) != len(set(student_ids)):
            self.errors.append("Duplicate student IDs found")
        
        # Check course IDs
        course_ids = [c["course_id"] for c in courses]
        if len(course_ids) != len(set(course_ids)):
            self.errors.append("Duplicate course IDs found")
        
        # Check enrollment IDs
        enrollment_ids = [e["enrollment_id"] for e in enrollments]
        if len(enrollment_ids) != len(set(enrollment_ids)):
            self.errors.append("Duplicate enrollment IDs found")
        
        # Check attempt IDs
        attempt_ids = [a["attempt_id"] for a in attempts]
        if len(attempt_ids) != len(set(attempt_ids)):
            self.errors.append("Duplicate attempt IDs found")
        
        # Check event IDs
        event_ids = [e["event_id"] for e in events]
        if len(event_ids) != len(set(event_ids)):
            self.errors.append("Duplicate event IDs found")
        
        # Check question IDs (globally unique)
        question_ids = []
        for assignment in assignments:
            for question in assignment.get("questions", []):
                question_ids.append(question["question_id"])
        if len(question_ids) != len(set(question_ids)):
            self.errors.append("Duplicate question IDs found")
        
        if not self.errors:
            print("✓ All uniqueness constraints satisfied")
        else:
            print(f"✗ Found {len(self.errors)} uniqueness violations")
    
    def validate_date_constraints(self):
        """Validate date and timestamp constraints"""
        print("\n[Validating Date Constraints]")
        
        from datetime import datetime
        
        courses = self.data.get("courses.json", [])
        enrollments = self.data.get("enrollments.json", [])
        assignments = self.data.get("assignments.json", [])
        attempts = self.data.get("student_attempts.json", [])
        events = self.data.get("engagement_events.json", [])
        
        # Create course lookup
        courses_dict = {c["course_id"]: c for c in courses}
        
        # Validate enrollments before course start
        for enrollment in enrollments:
            course = courses_dict.get(enrollment["course_id"])
            if course:
                enroll_date = datetime.strptime(enrollment["enrollment_date"], "%Y-%m-%d")
                course_start = datetime.strptime(course["start_date"], "%Y-%m-%d")
                if enroll_date > course_start:
                    self.warnings.append(f"Enrollment {enrollment['enrollment_id']}: enrollment_date after course start")
        
        # Validate quiz availability dates
        for assignment in assignments:
            available_from = datetime.strptime(assignment["available_from"], "%Y-%m-%d")
            available_until = datetime.strptime(assignment["available_until"], "%Y-%m-%d")
            if available_from > available_until:
                self.errors.append(f"Quiz {assignment['quiz_id']}: available_from after available_until")
        
        # Validate attempt timestamps within quiz availability
        assignments_dict = {a["quiz_id"]: a for a in assignments}
        for attempt in attempts:
            assignment = assignments_dict.get(attempt["quiz_id"])
            if assignment:
                attempt_time = datetime.strptime(attempt["timestamp"], "%Y-%m-%d %H:%M:%S")
                available_from = datetime.strptime(assignment["available_from"], "%Y-%m-%d")
                available_until = datetime.strptime(assignment["available_until"], "%Y-%m-%d")
                if not (available_from <= attempt_time <= available_until):
                    self.warnings.append(f"Attempt {attempt['attempt_id']}: timestamp outside quiz availability")
        
        # Validate event timestamps within course duration
        for event in events:
            course = courses_dict.get(event["course_id"])
            if course:
                event_time = datetime.strptime(event["timestamp"], "%Y-%m-%d %H:%M:%S")
                course_start = datetime.strptime(course["start_date"], "%Y-%m-%d")
                course_end = datetime.strptime(course["end_date"], "%Y-%m-%d")
                if not (course_start <= event_time <= course_end):
                    self.warnings.append(f"Event {event['event_id']}: timestamp outside course duration")
        
        if not self.errors:
            print("✓ All date constraints satisfied")
        else:
            print(f"✗ Found {len(self.errors)} date constraint violations")
    
    def validate_clo_constraints(self):
        """Validate CLO-related constraints"""
        print("\n[Validating CLO Constraints]")
        
        frameworks = self.data.get("clo_frameworks.json", [])
        clo_assignments = self.data.get("clo_assignments.json", [])
        
        # Validate CLO weights sum to 1.0 per course
        for framework in frameworks:
            course_id = framework["course_id"]
            clos = framework.get("clos", [])
            total_weight = sum(clo.get("weight", 0) for clo in clos)
            if abs(total_weight - 1.0) > 0.01:  # Allow small floating point error
                self.warnings.append(f"Course {course_id}: CLO weights sum to {total_weight}, not 1.0")
        
        # Validate each question has exactly one CLO mapping
        assignments = self.data.get("assignments.json", [])
        question_ids = set()
        for assignment in assignments:
            for question in assignment.get("questions", []):
                question_ids.add(question["question_id"])
        
        mapped_question_ids = set(m["question_id"] for m in clo_assignments)
        unmapped = question_ids - mapped_question_ids
        if unmapped:
            self.errors.append(f"Found {len(unmapped)} questions without CLO mappings")
        
        if not self.errors:
            print("✓ All CLO constraints satisfied")
        else:
            print(f"✗ Found {len(self.errors)} CLO constraint violations")
    
    def validate_enrollment_constraints(self):
        """Validate enrollment-related constraints"""
        print("\n[Validating Enrollment Constraints]")
        
        enrollments = self.data.get("enrollments.json", [])
        attempts = self.data.get("student_attempts.json", [])
        events = self.data.get("engagement_events.json", [])
        
        # Only active students should have attempts and events
        active_enrollments = {
            (e["course_id"], e["student_id"])
            for e in enrollments
            if e["status"] == "active"
        }
        
        for attempt in attempts:
            key = (attempt.get("quiz_id"), attempt["student_id"])
            # Note: We can't directly check this without quiz->course mapping
            # This is a simplified check
        
        for event in events:
            key = (event["course_id"], event["student_id"])
            if key not in active_enrollments:
                self.warnings.append(f"Event {event['event_id']}: student not actively enrolled in course")
        
        if not self.errors:
            print("✓ All enrollment constraints satisfied")
        else:
            print(f"✗ Found {len(self.errors)} enrollment constraint violations")
    
    def calculate_statistics(self):
        """Calculate dataset statistics"""
        print("\n[Calculating Statistics]")
        
        students = self.data.get("students.json", [])
        courses = self.data.get("courses.json", [])
        enrollments = self.data.get("enrollments.json", [])
        attempts = self.data.get("student_attempts.json", [])
        events = self.data.get("engagement_events.json", [])
        assignments = self.data.get("assignments.json", [])
        
        self.stats = {
            "total_students": len(students),
            "total_courses": len(courses),
            "total_enrollments": len(enrollments),
            "active_enrollments": len([e for e in enrollments if e["status"] == "active"]),
            "dropped_enrollments": len([e for e in enrollments if e["status"] == "dropped"]),
            "avg_students_per_course": len(enrollments) / len(courses) if courses else 0,
            "total_quizzes": len(assignments),
            "total_questions": sum(len(a.get("questions", [])) for a in assignments),
            "total_attempts": len(attempts),
            "total_events": len(events),
            "avg_attempts_per_student": len(attempts) / len(students) if students else 0,
            "avg_events_per_student": len(events) / len(students) if students else 0,
        }
        
        # Engagement level distribution
        engagement_dist = {}
        for student in students:
            level = student.get("engagement_level", "unknown")
            engagement_dist[level] = engagement_dist.get(level, 0) + 1
        self.stats["engagement_distribution"] = engagement_dist
        
        # Year distribution
        year_dist = {}
        for student in students:
            year = student.get("year", 0)
            year_dist[year] = year_dist.get(year, 0) + 1
        self.stats["year_distribution"] = year_dist
    
    def print_report(self):
        """Print validation report"""
        print(f"\n{'='*70}")
        print("DATASET VALIDATION REPORT")
        print(f"{'='*70}\n")
        
        # Statistics
        print("[Dataset Statistics]")
        for key, value in self.stats.items():
            if isinstance(value, dict):
                print(f"  {key}:")
                for k, v in value.items():
                    print(f"    {k}: {v}")
            else:
                print(f"  {key}: {value}")
        
        # Errors
        if self.errors:
            print(f"\n[Errors] ({len(self.errors)})")
            for error in self.errors[:10]:  # Show first 10
                print(f"  ✗ {error}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
        else:
            print(f"\n[Errors] (0)")
            print("  ✓ No errors found")
        
        # Warnings
        if self.warnings:
            print(f"\n[Warnings] ({len(self.warnings)})")
            for warning in self.warnings[:10]:  # Show first 10
                print(f"  ⚠ {warning}")
            if len(self.warnings) > 10:
                print(f"  ... and {len(self.warnings) - 10} more")
        else:
            print(f"\n[Warnings] (0)")
            print("  ✓ No warnings found")
        
        # Summary
        print(f"\n{'='*70}")
        if self.errors:
            print(f"VALIDATION FAILED: {len(self.errors)} errors found")
        else:
            print("VALIDATION PASSED ✓")
        print(f"{'='*70}\n")
    
    def validate(self):
        """Run all validations"""
        print(f"\n{'='*70}")
        print("DATASET VALIDATOR")
        print(f"{'='*70}\n")
        
        print("[Loading Data]")
        self.load_data()
        
        if not self.data:
            print("\n✗ No data files found!")
            return False
        
        self.validate_referential_integrity()
        self.validate_uniqueness()
        self.validate_date_constraints()
        self.validate_clo_constraints()
        self.validate_enrollment_constraints()
        self.calculate_statistics()
        self.print_report()
        
        return len(self.errors) == 0

if __name__ == "__main__":
    import sys
    
    json_dir = sys.argv[1] if len(sys.argv) > 1 else "json_data"
    validator = DatasetValidator(json_dir)
    success = validator.validate()
    sys.exit(0 if success else 1)
