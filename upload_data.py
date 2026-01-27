# from manager import MoodleGradeManager, MoodleActivityManager, MoodleCourseManager, MoodleUserManager, MoodleCLOManager


# # Usage - Grade Manager
# grade_manager = MoodleGradeManager('http://localhost/moodle', 'your_token_here')  
  
# # Upload grades  
# grades = [  
#     {'studentid': 3, 'grade': 85.5, 'assignmentid': 1},  
#     {'studentid': 4, 'grade': 92.0, 'assignmentid': 1}  
# ]  
# result = grade_manager.update_grades(grades)  
# print(f"Updated grades: {result}")  
  
# # Get grades  
# grades = grade_manager.get_grades(course_id=2, user_ids=[3, 4])  
# print(f"Grades: {grades}")


# # Usage - Activity Manager
# activity_manager = MoodleActivityManager('http://localhost/moodle', 'your_token_here')  
  
# # Upload a file (PDF/image)  
# file_result = activity_manager.upload_file('/path/to/test.pdf', contextid=1)  
# print(f"Uploaded file: {file_result}")  
  
# # Create assignment  
# assignment = activity_manager.create_assignment(  
#     course_id=2,  
#     name='Assignment 1',  
#     intro='Complete this assignment'  
# )  
# print(f"Created assignment: {assignment}")  
  
# # Get assignments  
# assignments = activity_manager.get_assignments([2, 3])  
# print(f"Assignments: {assignments}")  
  
# # Get quizzes  
# quizzes = activity_manager.get_quizzes([2])  
# print(f"Quizzes: {quizzes}")
  

# # Usage - Course Manager
# course_manager = MoodleCourseManager('http://localhost/moodle', 'your_token_here')  
  
# # Create courses  
# courses = [  
#     {  
#         'fullname': 'Introduction to Computer Science',  
#         'shortname': 'CS101',  
#         'categoryid': 1,  
#         'summary': 'Basic CS course'  
#     }  
# ]  
# result = course_manager.create_courses(courses)  
# print(f"Created courses: {result}")  
  
# # Read courses  
# courses = course_manager.get_courses([1, 2, 3])  
# print(f"Courses: {courses}")  
  
# # Enrol users  
# enrolments = [  
#     {'roleid': 5, 'userid': 3, 'courseid': 2}  # Enrol user 3 as student in course 2  
# ]  
# course_manager.enrol_users(enrolments)  
  
# # Delete courses  
# # course_manager.delete_courses([course_id])

  
# # Usage - User Manager
# manager = MoodleUserManager('http://localhost/moodle', 'your_token_here')  
  
# # Create users  
# users_to_create = [  
#     {  
#         'username': 'student1',  
#         'firstname': 'John',  
#         'lastname': 'Doe',  
#         'email': 'john@example.com',  
#         'password': 'Password123!'  
#     }  
# ]  
# result = manager.create_users(users_to_create)  
# print(f"Created users: {result}")  
  
# # Read users  
# users = manager.get_users([{'key': 'username', 'value': 'student1'}])  
# print(f"Found users: {users}")  
  
# # Delete users  
# # manager.delete_users([user_id])



# # ===== Usage Examples =====  
  
# clo_manager = MoodleCLOManager('http://localhost/moodle', 'your_token_here')  
  
# # 1. Create a competency framework for your CLOs  
# framework = clo_manager.create_competency_framework(  
#     shortname='CS101_CLOs',  
#     idnumber='CS101_FW',  
#     description='CLO framework for CS101 course'  
# )  
# framework_id = framework['id']  
# print(f"Created framework: {framework}")  
  
# # 2. Create individual CLOs  
# clo1 = clo_manager.create_clo(  
#     competency_framework_id=framework_id,  
#     shortname='CLO1',  
#     idnumber='CS101_CLO1',  
#     description='Understand basic programming concepts'  
# )  
# clo1_id = clo1['id']  
  
# clo2 = clo_manager.create_clo(  
#     competency_framework_id=framework_id,  
#     shortname='CLO2',  
#     idnumber='CS101_CLO2',  
#     description='Apply data structures in problem solving'  
# )  
# clo2_id = clo2['id']  
  
# print(f"Created CLO1: {clo1}")  
# print(f"Created CLO2: {clo2}")  
  
# # 3. Assign CLOs to a course  
# course_id = 2  # Your course ID  
# clo_manager.add_clo_to_course(course_id, clo1_id)  
# clo_manager.add_clo_to_course(course_id, clo2_id)  
# print(f"Assigned CLOs to course {course_id}")  
  
# # 4. List all CLOs in a course  
# course_clos = clo_manager.list_course_clos(course_id)  
# print(f"CLOs in course: {course_clos}")  
  
# # 5. Grade students on CLOs  
# student_id = 3  
# clo_manager.grade_competency_in_course(  
#     course_id=course_id,  
#     user_id=student_id,  
#     competency_id=clo1_id,  
#     grade=96,  # CLO1 score  
#     note='Excellent understanding of basic concepts'  
# )  
  
# clo_manager.grade_competency_in_course(  
#     course_id=course_id,  
#     user_id=student_id,  
#     competency_id=clo2_id,  
#     grade=70,  # CLO2 score  
#     note='Good application of data structures'  
# )  
# print(f"Graded student {student_id} on CLOs")  
  
# # 6. Retrieve CLO grades for a student  
# student_grades = clo_manager.get_competency_grades(course_id, student_id)  
# print(f"Student CLO grades: {student_grades}")  
  
# # 7. Read a specific CLO  
# clo_details = clo_manager.read_clo(clo1_id)  
# print(f"CLO1 details: {clo_details}")  
  
# # 8. Update a CLO  
# clo_manager.update_clo(clo1_id, {  
#     'description': 'Updated: Understand and apply basic programming concepts'  
# })  
  
# # 9. Delete operations (use with caution)  
# # clo_manager.remove_clo_from_course(course_id, clo1_id)  
# # clo_manager.delete_clo(clo1_id)  
# # clo_manager.delete_competency_framework(framework_id)




import requests
import json
from typing import List, Dict, Optional
from datetime import datetime
import os
from pathlib import Path
from manager import MoodleUserManager, MoodleCourseManager, MoodleCLOManager, MoodleGradeManager, MoodleActivityManager


class MoodleOrchestrator:
    """
    Unified orchestrator for all Moodle operations with JSON-based I/O and logging
    """
    
    def __init__(self, moodle_url: str, token: str, log_dir: str = './moodle_logs'):
        self.moodle_url = moodle_url
        self.token = token
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Initialize all managers
        self.user_manager = MoodleUserManager(moodle_url, token)
        self.course_manager = MoodleCourseManager(moodle_url, token)
        self.clo_manager = MoodleCLOManager(moodle_url, token)
        self.grade_manager = MoodleGradeManager(moodle_url, token)
        self.activity_manager = MoodleActivityManager(moodle_url, token)
        
        # Storage for created entities
        self.users_db = {'users': []}
        self.courses_db = {'courses': []}
        
        # Session log
        self.session_log = {
            'session_id': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'start_time': datetime.now().isoformat(),
            'operations': []
        }
    
    def _log_operation(self, operation: str, status: str, details: Dict):
        """Log an operation to the session log"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'status': status,
            'details': details
        }
        self.session_log['operations'].append(log_entry)
    
    def _save_session_log(self):
        """Save session log to JSON file"""
        log_file = self.log_dir / f"session_{self.session_log['session_id']}.json"
        with open(log_file, 'w') as f:
            json.dump(self.session_log, f, indent=2)
        print(f"Session log saved to: {log_file}")
    
    def _save_users_db(self):
        """Save users database to JSON file"""
        users_file = self.log_dir / 'users_database.json'
        with open(users_file, 'w') as f:
            json.dump(self.users_db, f, indent=2)
        print(f"Users database saved to: {users_file}")
    
    def _save_courses_db(self):
        """Save courses database to JSON file"""
        courses_file = self.log_dir / 'courses_database.json'
        with open(courses_file, 'w') as f:
            json.dump(self.courses_db, f, indent=2)
        print(f"Courses database saved to: {courses_file}")
    
    def process_json_file(self, json_file_path: str):
        """
        Process a JSON file containing all operations
        
        Expected JSON structure:
        {
            "users": [...],
            "courses": [...],
            "enrollments": [...],
            "clo_frameworks": [...],
            "clos": [...],
            "clo_assignments": [...],
            "assignments": [...],
            "grades": [...],
            "clo_grades": [...]
        }
        """
        print(f"Processing JSON file: {json_file_path}")
        
        with open(json_file_path, 'r') as f:
            data = json.load(f)
        
        # Process users
        if 'users' in data:
            self._process_users(data['users'])
        
        # Process courses
        if 'courses' in data:
            self._process_courses(data['courses'])
        
        # Process enrollments
        if 'enrollments' in data:
            self._process_enrollments(data['enrollments'])
        
        # Process CLO frameworks
        if 'clo_frameworks' in data:
            self._process_clo_frameworks(data['clo_frameworks'])
        
        # Process CLOs
        if 'clos' in data:
            self._process_clos(data['clos'])
        
        # Process CLO-course assignments
        if 'clo_assignments' in data:
            self._process_clo_assignments(data['clo_assignments'])
        
        # Process assignments/activities
        if 'assignments' in data:
            self._process_assignments(data['assignments'])
        
        # Process grades
        if 'grades' in data:
            self._process_grades(data['grades'])
        
        # Process CLO grades
        if 'clo_grades' in data:
            self._process_clo_grades(data['clo_grades'])
        
        # Save all databases and logs
        self._save_users_db()
        self._save_courses_db()
        self._save_session_log()
        
        print("\n=== Processing Complete ===")
        print(f"Total operations: {len(self.session_log['operations'])}")
        print(f"Users created: {len(self.users_db['users'])}")
        print(f"Courses created: {len(self.courses_db['courses'])}")
    
    def _process_users(self, users: List[Dict]):
        """Process user creation"""
        print(f"\nCreating {len(users)} users...")
        
        try:
            result = self.user_manager.create_users(users)
            
            # Store user credentials
            if isinstance(result, list):
                for i, user_result in enumerate(result):
                    self.users_db['users'].append({
                        'id': user_result.get('id'),
                        'username': users[i]['username'],
                        'password': users[i]['password'],
                        'firstname': users[i]['firstname'],
                        'lastname': users[i]['lastname'],
                        'email': users[i]['email']
                    })
            
            self._log_operation('create_users', 'success', {
                'count': len(users),
                'result': result
            })
            print(f"\nCreated {len(users)} users successfully")
            
        except Exception as e:
            self._log_operation('create_users', 'error', {
                'count': len(users),
                'error': str(e)
            })
            print(f"\nError creating users: {e}")
    
    def _process_courses(self, courses: List[Dict]):
        """Process course creation"""
        print(f"\nCreating {len(courses)} courses...")
        
        try:
            result = self.course_manager.create_courses(courses)
            
            # Store course details
            if isinstance(result, list):
                for i, course_result in enumerate(result):
                    self.courses_db['courses'].append({
                        'id': course_result.get('id'),
                        'fullname': courses[i]['fullname'],
                        'shortname': courses[i]['shortname'],
                        'categoryid': courses[i].get('categoryid', 1)
                    })
            
            self._log_operation('create_courses', 'success', {
                'count': len(courses),
                'result': result
            })
            print(f"\nCreated {len(courses)} courses successfully")
            
        except Exception as e:
            self._log_operation('create_courses', 'error', {
                'count': len(courses),
                'error': str(e)
            })
            print(f"\nError creating courses: {e}")
    
    def _process_enrollments(self, enrollments: List[Dict]):
        """Process user enrollments"""
        print(f"\nProcessing {len(enrollments)} enrollments...")
        
        try:
            result = self.course_manager.enrol_users(enrollments)
            
            self._log_operation('enrol_users', 'success', {
                'count': len(enrollments),
                'result': result
            })
            print(f"\nEnrolled {len(enrollments)} users successfully")
            
        except Exception as e:
            self._log_operation('enrol_users', 'error', {
                'count': len(enrollments),
                'error': str(e)
            })
            print(f"\nError enrolling users: {e}")
    
    def _process_clo_frameworks(self, frameworks: List[Dict]):
        """Process CLO framework creation"""
        print(f"\nCreating {len(frameworks)} CLO frameworks...")
        
        for framework in frameworks:
            try:
                result = self.clo_manager.create_competency_framework(
                    shortname=framework['shortname'],
                    idnumber=framework['idnumber'],
                    description=framework.get('description', '')
                )
                
                self._log_operation('create_clo_framework', 'success', {
                    'framework': framework,
                    'result': result
                })
                print(f"\nCreated framework: {framework['shortname']}")
                
            except Exception as e:
                self._log_operation('create_clo_framework', 'error', {
                    'framework': framework,
                    'error': str(e)
                })
                print(f"\nError creating framework {framework['shortname']}: {e}")
    
    def _process_clos(self, clos: List[Dict]):
        """Process CLO creation"""
        print(f"\nCreating {len(clos)} CLOs...")
        
        for clo in clos:
            try:
                result = self.clo_manager.create_clo(
                    competency_framework_id=clo['framework_id'],
                    shortname=clo['shortname'],
                    idnumber=clo['idnumber'],
                    description=clo.get('description', '')
                )
                
                self._log_operation('create_clo', 'success', {
                    'clo': clo,
                    'result': result
                })
                print(f"\nCreated CLO: {clo['shortname']}")
                
            except Exception as e:
                self._log_operation('create_clo', 'error', {
                    'clo': clo,
                    'error': str(e)
                })
                print(f"\nError creating CLO {clo['shortname']}: {e}")
    
    def _process_clo_assignments(self, assignments: List[Dict]):
        """Process CLO-course assignments"""
        print(f"\nAssigning {len(assignments)} CLOs to courses...")
        
        for assignment in assignments:
            try:
                result = self.clo_manager.add_clo_to_course(
                    course_id=assignment['course_id'],
                    competency_id=assignment['competency_id']
                )
                
                self._log_operation('assign_clo_to_course', 'success', {
                    'assignment': assignment,
                    'result': result
                })
                print(f"\nAssigned CLO {assignment['competency_id']} to course {assignment['course_id']}")
                
            except Exception as e:
                self._log_operation('assign_clo_to_course', 'error', {
                    'assignment': assignment,
                    'error': str(e)
                })
                print(f"\nError assigning CLO: {e}")
    
    def _process_assignments(self, assignments: List[Dict]):
        """Process assignment/activity creation"""
        print(f"\nCreating {len(assignments)} assignments...")
        
        for assignment in assignments:
            try:
                result = self.activity_manager.create_assignment(
                    course_id=assignment['course_id'],
                    name=assignment['name'],
                    intro=assignment.get('intro', '')
                )
                
                self._log_operation('create_assignment', 'success', {
                    'assignment': assignment,
                    'result': result
                })
                print(f"\nCreated assignment: {assignment['name']}")
                
            except Exception as e:
                self._log_operation('create_assignment', 'error', {
                    'assignment': assignment,
                    'error': str(e)
                })
                print(f"\nError creating assignment {assignment['name']}: {e}")
    
    def _process_grades(self, grades: List[Dict]):
        """Process grade uploads"""
        print(f"\nUploading {len(grades)} grades...")
        
        try:
            result = self.grade_manager.update_grades(grades)
            
            self._log_operation('update_grades', 'success', {
                'count': len(grades),
                'result': result
            })
            print(f"\nUploaded {len(grades)} grades successfully")
            
        except Exception as e:
            self._log_operation('update_grades', 'error', {
                'count': len(grades),
                'error': str(e)
            })
            print(f"\nError uploading grades: {e}")
    
    def _process_clo_grades(self, clo_grades: List[Dict]):
        """Process CLO-based grade uploads"""
        print(f"\nUploading {len(clo_grades)} CLO grades...")
        
        for grade in clo_grades:
            try:
                result = self.clo_manager.grade_competency_in_course(
                    course_id=grade['course_id'],
                    user_id=grade['user_id'],
                    competency_id=grade['competency_id'],
                    grade=grade['grade'],
                    note=grade.get('note', '')
                )
                
                self._log_operation('grade_clo', 'success', {
                    'grade': grade,
                    'result': result
                })
                
            except Exception as e:
                self._log_operation('grade_clo', 'error', {
                    'grade': grade,
                    'error': str(e)
                })
                print(f"\nError grading CLO: {e}")
        
        print(f"\nProcessed {len(clo_grades)} CLO grades")


if __name__ == "__main__":
    MOODLE_URL = "http://localhost/"
    MOODLE_TOKEN = "57b24932ffb3de6ab734febbda3f827b"
    LOGS_DIR = r"logs/"
    
    if not os.path.exists(LOGS_DIR):
        os.makedirs(LOGS_DIR)

    orchestrator = MoodleOrchestrator(moodle_url=MOODLE_URL, token=MOODLE_TOKEN, log_dir=LOGS_DIR)
    
    users_json = r"D:\SIU_MajorResearchProject\week13\json_data\users.json"
    
    courses_json = r"D:\SIU_MajorResearchProject\week13\json_data\courses.json"
    enrollments_json = r"D:\SIU_MajorResearchProject\week13\json_data\enrollments.json"
    clos_json = r"D:\SIU_MajorResearchProject\week13\json_data\clos.json"
    clo_frameworks_json = r"D:\SIU_MajorResearchProject\week13\json_data\clo_frameworks.json"
    clo_assignment_json = r"D:\SIU_MajorResearchProject\week13\json_data\clo_assignments.json"
    
    grades_json = r"D:\SIU_MajorResearchProject\week13\json_data\grades.json"
    
    # create new users
    try:
        orchestrator.process_json_file(json_file_path=enrollments_json)
        print("\n Users enrolled in courses successfully")
    except Exception as e:
        print(f"\nError: {e}")
    