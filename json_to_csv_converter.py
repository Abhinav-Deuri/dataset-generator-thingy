"""
JSON to CSV Converter
Converts generated JSON dataset files into CSV format for analysis and re-import.

Usage:
    python json_to_csv_converter.py --input-dir ./json_data --output-dir ./csv_data
"""

import json
import csv
import argparse
from pathlib import Path
from typing import List, Dict
from datetime import datetime


class JSONtoCSVConverter:
    """Convert JSON dataset files to CSV format"""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        # Load all JSON files
        self.students = self._load_json('students.json')
        self.courses = self._load_json('courses.json')
        self.enrollments = self._load_json('enrollments.json')
        self.clo_frameworks = self._load_json('clo_frameworks.json')
        self.assignments = self._load_json('assignments.json')
        self.clo_assignments = self._load_json('clo_assignments.json')
        self.student_attempts = self._load_json('student_attempts.json')
        self.engagement_events = self._load_json('engagement_events.json')
    
    def _load_json(self, filename: str) -> List[Dict]:
        """Load JSON file"""
        filepath = self.input_dir / filename
        if not filepath.exists():
            print(f"Warning: {filename} not found")
            return []
        
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def _write_csv(self, filename: str, data: List[Dict], fieldnames: List[str]):
        """Write data to CSV file"""
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(data)
        
        print(f"✓ {filename:40s} ({len(data):6d} records)")
    
    def convert_students(self):
        """Convert students.json to CSV"""
        print("\n[1/8] Converting students...")
        fieldnames = [
            'student_id', 'first_name', 'last_name', 'full_name', 'email',
            'enrollment_date', 'base_ability', 'engagement_level', 'year', 'major'
        ]
        self._write_csv('students.csv', self.students, fieldnames)
    
    def convert_courses(self):
        """Convert courses.json to CSV"""
        print("[2/8] Converting courses...")
        fieldnames = [
            'course_id', 'course_code', 'course_name', 'semester', 'credits',
            'instructor', 'department', 'description', 'start_date', 'end_date', 'max_students'
        ]
        self._write_csv('courses.csv', self.courses, fieldnames)
    
    def convert_enrollments(self):
        """Convert enrollments.json to CSV"""
        print("[3/8] Converting enrollments...")
        fieldnames = [
            'enrollment_id', 'course_id', 'student_id', 'enrollment_date', 'status', 'enrollment_type'
        ]
        self._write_csv('enrollments.csv', self.enrollments, fieldnames)
    
    def convert_clo_frameworks(self):
        """Convert CLO frameworks to CSV"""
        print("[4/8] Converting CLO frameworks...")
        
        # Flatten CLO frameworks
        flattened = []
        for framework in self.clo_frameworks:
            for clo in framework.get('clos', []):
                flattened.append({
                    'course_id': framework['course_id'],
                    'course_name': framework['course_name'],
                    'clo_id': clo['clo_id'],
                    'description': clo['description'],
                    'bloom_level': clo['bloom_level'],
                    'weight': clo['weight'],
                    'formative_weight': clo['assessment_plan']['formative_weight'],
                    'summative_weight': clo['assessment_plan']['summative_weight']
                })
        
        fieldnames = [
            'course_id', 'course_name', 'clo_id', 'description', 'bloom_level',
            'weight', 'formative_weight', 'summative_weight'
        ]
        self._write_csv('clo_frameworks.csv', flattened, fieldnames)
    
    def convert_assignments(self):
        """Convert assignments to CSV"""
        print("[5/8] Converting assignments...")
        
        # Flatten assignments with questions
        flattened = []
        for assignment in self.assignments:
            for question in assignment.get('questions', []):
                flattened.append({
                    'quiz_id': assignment['quiz_id'],
                    'course_id': assignment['course_id'],
                    'title': assignment['title'],
                    'description': assignment['description'],
                    'time_limit_minutes': assignment['time_limit_minutes'],
                    'passing_score': assignment['passing_score'],
                    'available_from': assignment['available_from'],
                    'available_until': assignment['available_until'],
                    'question_id': question['question_id'],
                    'question_number': question['question_number'],
                    'question_text': question['text'],
                    'question_type': question['type'],
                    'points': question['points'],
                    'difficulty': question['difficulty']
                })
        
        fieldnames = [
            'quiz_id', 'course_id', 'title', 'description', 'time_limit_minutes',
            'passing_score', 'available_from', 'available_until', 'question_id',
            'question_number', 'question_text', 'question_type', 'points', 'difficulty'
        ]
        self._write_csv('assignments.csv', flattened, fieldnames)
    
    def convert_clo_assignments(self):
        """Convert CLO-question mappings to CSV"""
        print("[6/8] Converting CLO-question mappings...")
        fieldnames = [
            'question_id', 'quiz_id', 'course_id', 'clo_id', 'clo_description', 'bloom_level'
        ]
        self._write_csv('clo_assignments.csv', self.clo_assignments, fieldnames)
    
    def convert_student_attempts(self):
        """Convert student attempts to CSV"""
        print("[7/8] Converting student attempts...")
        fieldnames = [
            'attempt_id', 'student_id', 'quiz_id', 'question_id', 'is_correct',
            'points_earned', 'points_possible', 'time_spent_seconds', 'attempt_number', 'timestamp'
        ]
        self._write_csv('student_attempts.csv', self.student_attempts, fieldnames)
    
    def convert_engagement_events(self):
        """Convert engagement events to CSV"""
        print("[8/8] Converting engagement events...")
        fieldnames = [
            'event_id', 'student_id', 'course_id', 'event_type', 'timestamp',
            'duration_seconds', 'resource_id', 'session_id'
        ]
        self._write_csv('engagement_events.csv', self.engagement_events, fieldnames)
    
    def convert_master_dataset(self):
        """Create a master CSV with aggregated student performance data"""
        print("[BONUS] Creating master dataset CSV...")
        
        # Create lookup dictionaries
        students_dict = {s['student_id']: s for s in self.students}
        courses_dict = {c['course_id']: c for c in self.courses}
        enrollments_dict = {}
        for e in self.enrollments:
            key = (e['course_id'], e['student_id'])
            enrollments_dict[key] = e
        
        # Aggregate data per student per course
        master_data = []
        
        for enrollment in self.enrollments:
            if enrollment['status'] != 'active':
                continue
            
            student_id = enrollment['student_id']
            course_id = enrollment['course_id']
            
            student = students_dict.get(student_id)
            course = courses_dict.get(course_id)
            
            if not student or not course:
                continue
            
            # Get attempts for this student-course combo
            attempts = [
                a for a in self.student_attempts
                if a['student_id'] == student_id and a['quiz_id'] in [q['quiz_id'] for q in self.assignments if q['course_id'] == course_id]
            ]
            
            # Get engagement events
            events = [
                e for e in self.engagement_events
                if e['student_id'] == student_id and e['course_id'] == course_id
            ]
            
            # Calculate statistics
            total_attempts = len(attempts)
            correct_attempts = sum(1 for a in attempts if a['is_correct'])
            accuracy = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0
            
            total_points = sum(a['points_possible'] for a in attempts)
            earned_points = sum(a['points_earned'] for a in attempts)
            
            avg_time_spent = (sum(a['time_spent_seconds'] for a in attempts) / total_attempts) if total_attempts > 0 else 0
            
            total_engagement_time = sum(e['duration_seconds'] for e in events)
            engagement_count = len(events)
            
            master_data.append({
                'student_id': student_id,
                'first_name': student['first_name'],
                'last_name': student['last_name'],
                'email': student['email'],
                'base_ability': student['base_ability'],
                'engagement_level': student['engagement_level'],
                'year': student['year'],
                'major': student['major'],
                'course_id': course_id,
                'course_code': course['course_code'],
                'course_name': course['course_name'],
                'semester': course['semester'],
                'enrollment_date': enrollment['enrollment_date'],
                'enrollment_type': enrollment['enrollment_type'],
                'total_quiz_attempts': total_attempts,
                'correct_attempts': correct_attempts,
                'accuracy_percentage': round(accuracy, 2),
                'total_points_possible': total_points,
                'total_points_earned': earned_points,
                'average_time_per_question_seconds': round(avg_time_spent, 2),
                'total_engagement_time_seconds': total_engagement_time,
                'engagement_event_count': engagement_count,
                'course_start_date': course['start_date'],
                'course_end_date': course['end_date']
            })
        
        fieldnames = [
            'student_id', 'first_name', 'last_name', 'email', 'base_ability',
            'engagement_level', 'year', 'major', 'course_id', 'course_code',
            'course_name', 'semester', 'enrollment_date', 'enrollment_type',
            'total_quiz_attempts', 'correct_attempts', 'accuracy_percentage',
            'total_points_possible', 'total_points_earned', 'average_time_per_question_seconds',
            'total_engagement_time_seconds', 'engagement_event_count', 'course_start_date', 'course_end_date'
        ]
        self._write_csv('master_dataset.csv', master_data, fieldnames)
    
    def convert_all(self):
        """Convert all JSON files to CSV"""
        print(f"\n{'='*70}")
        print("JSON TO CSV CONVERTER")
        print(f"{'='*70}")
        print(f"Input directory:  {self.input_dir.resolve()}")
        print(f"Output directory: {self.output_dir.resolve()}")
        print(f"{'='*70}\n")
        
        self.convert_students()
        self.convert_courses()
        self.convert_enrollments()
        self.convert_clo_frameworks()
        self.convert_assignments()
        self.convert_clo_assignments()
        self.convert_student_attempts()
        self.convert_engagement_events()
        self.convert_master_dataset()
        
        print(f"\n{'='*70}")
        print("CONVERSION COMPLETE")
        print(f"{'='*70}")
        print(f"All CSV files saved to: {self.output_dir.resolve()}")
        print(f"{'='*70}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert JSON dataset to CSV format"
    )
    parser.add_argument(
        "--input-dir",
        type=str,
        default="json_data",
        help="Input directory with JSON files (default: json_data)"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="csv_data",
        help="Output directory for CSV files (default: csv_data)"
    )
    
    args = parser.parse_args()
    
    converter = JSONtoCSVConverter(
        input_dir=args.input_dir,
        output_dir=args.output_dir
    )
    converter.convert_all()
