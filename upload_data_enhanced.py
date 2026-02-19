"""
upload_data_enhanced.py - Enhanced Moodle data uploader with batching

Uploads generated JSON datasets to Moodle using batch operations for better performance.

Usage:
    python upload_data_enhanced.py --moodle-url http://localhost/moodle --token YOUR_TOKEN
    python upload_data_enhanced.py --json-dir ./large_dataset --moodle-url http://localhost/moodle --token YOUR_TOKEN
"""

import json
import argparse
from pathlib import Path
from manager import MoodleUserManager, MoodleCourseManager, MoodleGradeManager, MoodleActivityManager, MoodleCLOManager


class MoodleDataUploader:
    """Upload Moodle datasets with batching and progress reporting"""
    
    def __init__(self, moodle_url, token, json_dir='json_data'):
        self.moodle_url = moodle_url
        self.token = token
        self.json_dir = Path(json_dir)
        
        # Initialize managers
        self.user_manager = MoodleUserManager(moodle_url, token)
        self.course_manager = MoodleCourseManager(moodle_url, token)
        self.grade_manager = MoodleGradeManager(moodle_url, token)
        self.activity_manager = MoodleActivityManager(moodle_url, token)
        self.clo_manager = MoodleCLOManager(moodle_url, token)
        
        # Statistics
        self.stats = {
            'users_created': 0,
            'courses_created': 0,
            'enrollments_created': 0,
            'clos_created': 0,
            'assignments_created': 0,
            'grades_created': 0,
            'errors': []
        }
    
    def load_json(self, filename):
        """Load JSON file"""
        file_path = self.json_dir / filename
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            error_msg = f"Error loading {filename}: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
            return None
    
    def upload_users(self):
        """Upload users with batching"""
        print(f"\n[*] Uploading Users...")
        data = self.load_json('users.json')
        if not data:
            return
        
        users = data.get('users', [])
        if not users:
            print("  ✗ No users found in users.json")
            return
        
        try:
            result = self.user_manager.batch_create_users(users, batch_size=100)
            self.stats['users_created'] = len(users)
            print(f"  ✓ Created {len(users)} users")
        except Exception as e:
            error_msg = f"Error creating users: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_courses(self):
        """Upload courses with batching"""
        print(f"\n[*] Uploading Courses...")
        data = self.load_json('courses.json')
        if not data:
            return
        
        courses = data.get('courses', [])
        if not courses:
            print("  ✗ No courses found in courses.json")
            return
        
        try:
            result = self.course_manager.batch_create_courses(courses, batch_size=20)
            self.stats['courses_created'] = len(courses)
            print(f"  ✓ Created {len(courses)} courses")
        except Exception as e:
            error_msg = f"Error creating courses: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_enrollments(self):
        """Upload enrollments with batching"""
        print(f"\n[*] Uploading Enrollments...")
        data = self.load_json('enrollments.json')
        if not data:
            return
        
        enrollments = data.get('enrollments', [])
        if not enrollments:
            print("  ✗ No enrollments found in enrollments.json")
            return
        
        try:
            result = self.course_manager.batch_enrol_users(enrollments, batch_size=500)
            self.stats['enrollments_created'] = len(enrollments)
            print(f"  ✓ Enrolled {len(enrollments)} users")
        except Exception as e:
            error_msg = f"Error enrolling users: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_clo_frameworks(self):
        """Upload CLO frameworks"""
        print(f"\n[*] Uploading CLO Frameworks...")
        data = self.load_json('clo_frameworks.json')
        if not data:
            return
        
        frameworks = data.get('clo_frameworks', [])
        if not frameworks:
            print("  ✗ No CLO frameworks found")
            return
        
        try:
            for framework in frameworks:
                result = self.clo_manager.create_competency_framework(
                    shortname=framework['shortname'],
                    idnumber=framework['idnumber'],
                    description=framework.get('description', '')
                )
            print(f"  ✓ Created {len(frameworks)} CLO frameworks")
        except Exception as e:
            error_msg = f"Error creating CLO frameworks: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_clos(self):
        """Upload CLOs"""
        print(f"\n[*] Uploading CLOs...")
        data = self.load_json('clos.json')
        if not data:
            return
        
        clos = data.get('clos', [])
        if not clos:
            print("  ✗ No CLOs found")
            return
        
        try:
            for clo in clos:
                result = self.clo_manager.create_clo(
                    competency_framework_id=clo['framework_id'],
                    shortname=clo['shortname'],
                    idnumber=clo['idnumber'],
                    description=clo.get('description', '')
                )
            self.stats['clos_created'] = len(clos)
            print(f"  ✓ Created {len(clos)} CLOs")
        except Exception as e:
            error_msg = f"Error creating CLOs: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_assignments(self):
        """Upload assignments"""
        print(f"\n[*] Uploading Assignments...")
        data = self.load_json('assignments.json')
        if not data:
            return
        
        assignments = data.get('assignments', [])
        if not assignments:
            print("  ✗ No assignments found")
            return
        
        try:
            for assignment in assignments:
                result = self.activity_manager.create_assignment(
                    course_id=assignment['course_id'],
                    name=assignment['name'],
                    intro=assignment.get('intro', '')
                )
            self.stats['assignments_created'] = len(assignments)
            print(f"  ✓ Created {len(assignments)} assignments")
        except Exception as e:
            error_msg = f"Error creating assignments: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_grades(self):
        """Upload grades with batching"""
        print(f"\n[*] Uploading Grades...")
        data = self.load_json('grades.json')
        if not data:
            return
        
        grades = data.get('grades', [])
        if not grades:
            print("  ✗ No grades found")
            return
        
        try:
            # Process in batches
            batch_size = 100
            for i in range(0, len(grades), batch_size):
                batch = grades[i:i+batch_size]
                end = min(i+batch_size, len(grades))
                print(f"    Uploading grades {i+1}-{end}/{len(grades)}...")
                result = self.grade_manager.update_grades(batch)
            
            self.stats['grades_created'] = len(grades)
            print(f"  ✓ Uploaded {len(grades)} grades")
        except Exception as e:
            error_msg = f"Error uploading grades: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_clo_grades(self):
        """Upload CLO grades"""
        print(f"\n[*] Uploading CLO Grades...")
        data = self.load_json('clo_grades.json')
        if not data:
            return
        
        clo_grades = data.get('clo_grades', [])
        if not clo_grades:
            print("  ✗ No CLO grades found")
            return
        
        try:
            for clo_grade in clo_grades:
                result = self.clo_manager.grade_competency_in_course(
                    course_id=clo_grade['course_id'],
                    user_id=clo_grade['user_id'],
                    competency_id=clo_grade['competency_id'],
                    grade=clo_grade['grade'],
                    note=clo_grade.get('note', '')
                )
            print(f"  ✓ Uploaded {len(clo_grades)} CLO grades")
        except Exception as e:
            error_msg = f"Error uploading CLO grades: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
    
    def upload_all(self):
        """Upload entire dataset"""
        print("\n" + "="*70)
        print("MOODLE DATA UPLOADER")
        print("="*70)
        print(f"[*] Configuration:")
        print(f"    Moodle URL: {self.moodle_url}")
        print(f"    JSON Directory: {self.json_dir}")
        
        # Upload in order
        self.upload_users()
        self.upload_courses()
        self.upload_enrollments()
        self.upload_clo_frameworks()
        self.upload_clos()
        self.upload_assignments()
        self.upload_grades()
        self.upload_clo_grades()
        
        # Summary
        print(f"\n" + "="*70)
        print("UPLOAD SUMMARY")
        print("="*70)
        print(f"Users created:       {self.stats['users_created']}")
        print(f"Courses created:     {self.stats['courses_created']}")
        print(f"Enrollments created: {self.stats['enrollments_created']}")
        print(f"CLOs created:        {self.stats['clos_created']}")
        print(f"Assignments created: {self.stats['assignments_created']}")
        print(f"Grades uploaded:     {self.stats['grades_created']}")
        
        if self.stats['errors']:
            print(f"\nErrors encountered: {len(self.stats['errors'])}")
            for error in self.stats['errors']:
                print(f"  - {error}")
        else:
            print("\n✓ Upload completed successfully!")
        
        print("="*70 + "\n")


def main():
    parser = argparse.ArgumentParser(description='Upload Moodle dataset with batching')
    parser.add_argument('--moodle-url', type=str, required=True, help='Moodle URL (e.g., http://localhost/moodle)')
    parser.add_argument('--token', type=str, required=True, help='Moodle API token')
    parser.add_argument('--json-dir', type=str, default='json_data', help='JSON data directory (default: json_data)')
    args = parser.parse_args()
    
    uploader = MoodleDataUploader(args.moodle_url, args.token, args.json_dir)
    uploader.upload_all()


if __name__ == '__main__':
    main()
