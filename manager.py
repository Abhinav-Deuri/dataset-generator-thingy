import os
import requests
import json
from typing import List, Dict, Optional

# TLS verification. Set MOODLE_TLS_VERIFY=false only for local development with self-signed certs.
_TLS_VERIFY = os.environ.get('MOODLE_TLS_VERIFY', 'true').lower() != 'false'


class MoodleUserManager:  
    def __init__(self, moodle_url: str, token: str):  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
      
    def _call_api(self, function: str, params: Dict) -> Dict:  
        """Generic API caller"""  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        return response.json()  
      
    def create_users(self, users: List[Dict]) -> Dict:  
        """Create multiple users"""  
        # Format users for API  
        formatted_users = []  
        for i, user in enumerate(users):  
            formatted_users.append({  
                f'users[{i}][username]': user['username'],  
                f'users[{i}][firstname]': user['firstname'],  
                f'users[{i}][lastname]': user['lastname'],  
                f'users[{i}][email]': user['email'],  
                f'users[{i}][password]': user['password'],  
                f'users[{i}][auth]': 'manual'  
            })  
          
        # Flatten the list of dicts  
        params = {}  
        for user_dict in formatted_users:  
            params.update(user_dict)  
          
        return self._call_api('core_user_create_users', params)  
      
    def batch_create_users(self, users: List[Dict], batch_size: int = 100) -> List[Dict]:
        """Create users in batches for better performance"""
        results = []
        total = len(users)
        for i in range(0, total, batch_size):
            batch = users[i:i+batch_size]
            end = min(i+batch_size, total)
            print(f"    Creating users {i+1}-{end}/{total}...")
            result = self.create_users(batch)
            results.extend(result if isinstance(result, list) else [result])
        return results
      
    def get_users(self, criteria: List[Dict]) -> Dict:  
        """Get users by criteria (username, email, etc)"""  
        params = {}  
        for i, criterion in enumerate(criteria):  
            params[f'criteria[{i}][key]'] = criterion['key']  
            params[f'criteria[{i}][value]'] = criterion['value']  
          
        return self._call_api('core_user_get_users', params)  
      
    def delete_users(self, user_ids: List[int]) -> Dict:  
        """Delete users by ID"""  
        params = {}  
        for i, user_id in enumerate(user_ids):  
            params[f'userids[{i}]'] = user_id  
          
        return self._call_api('core_user_delete_users', params)
    

class MoodleCourseManager:  
    def __init__(self, moodle_url: str, token: str):  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
      
    def _call_api(self, function: str, params: Dict) -> Dict:  
        """Generic API caller"""  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        return response.json()  
      
    def create_courses(self, courses: List[Dict]) -> Dict:  
        """Create multiple courses"""  
        params = {}  
        for i, course in enumerate(courses):  
            params[f'courses[{i}][fullname]'] = course['fullname']  
            params[f'courses[{i}][shortname]'] = course['shortname']  
            params[f'courses[{i}][categoryid]'] = course.get('categoryid', 1)  
            if 'summary' in course:  
                params[f'courses[{i}][summary]'] = course['summary']  
          
        return self._call_api('core_course_create_courses', params)  
      
    def batch_create_courses(self, courses: List[Dict], batch_size: int = 20) -> List[Dict]:
        """Create courses in batches for better performance"""
        results = []
        total = len(courses)
        for i in range(0, total, batch_size):
            batch = courses[i:i+batch_size]
            end = min(i+batch_size, total)
            print(f"    Creating courses {i+1}-{end}/{total}...")
            result = self.create_courses(batch)
            results.extend(result if isinstance(result, list) else [result])
        return results
      
    def get_courses(self, course_ids: Optional[List[int]] = None) -> Dict:  
        """Get courses by IDs or all courses"""  
        params = {}  
        if course_ids:  
            for i, course_id in enumerate(course_ids):  
                params[f'options[ids][{i}]'] = course_id  
          
        return self._call_api('core_course_get_courses', params)  
      
    def delete_courses(self, course_ids: List[int]) -> Dict:  
        """Delete courses by ID"""  
        params = {}  
        for i, course_id in enumerate(course_ids):  
            params[f'courseids[{i}]'] = course_id  
          
        return self._call_api('core_course_delete_courses', params)  
      
    def enrol_users(self, enrolments: List[Dict]) -> Dict:  
        """Enrol users in courses with specific roles"""  
        params = {}  
        for i, enrol in enumerate(enrolments):  
            params[f'enrolments[{i}][roleid]'] = enrol['roleid']  # 5=student, 3=teacher  
            params[f'enrolments[{i}][userid]'] = enrol['userid']  
            params[f'enrolments[{i}][courseid]'] = enrol['courseid']  
          
        return self._call_api('enrol_manual_enrol_users', params)
    
    def batch_enrol_users(self, enrolments: List[Dict], batch_size: int = 500) -> List[Dict]:
        """Enrol users in batches for better performance"""
        results = []
        total = len(enrolments)
        for i in range(0, total, batch_size):
            batch = enrolments[i:i+batch_size]
            end = min(i+batch_size, total)
            print(f"    Enrolling users {i+1}-{end}/{total}...")
            result = self.enrol_users(batch)
            results.extend(result if isinstance(result, list) else [result])
        return results
    

class MoodleActivityManager:  
    def __init__(self, moodle_url: str, token: str):  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.upload_url = f"{moodle_url}/webservice/upload.php"  
        self.token = token  
      
    def _call_api(self, function: str, params: Dict) -> Dict:  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        return response.json()  
      
    def upload_file(self, file_path: str, contextid: int = 1) -> Dict:  
        """Upload a file to Moodle"""  
        with open(file_path, 'rb') as f:  
            files = {'file': f}  
            data = {  
                'token': self.token,  
                'itemid': 0,  
                'filepath': '/',  
                'contextid': contextid  
            }  
            response = requests.post(self.upload_url, files=files, data=data, verify=_TLS_VERIFY)
            return response.json()  
      
    def create_assignment(self, course_id: int, name: str, intro: str) -> Dict:  
        """Create an assignment in a course"""  
        params = {  
            'assignments[0][courseid]': course_id,  
            'assignments[0][name]': name,  
            'assignments[0][intro]': intro,  
            'assignments[0][introformat]': 1,  
            'assignments[0][assignsubmission_file_enabled]': 1  
        }  
        return self._call_api('mod_assign_create_assignments', params)  
      
    def get_assignments(self, course_ids: List[int]) -> Dict:  
        """Get assignments from courses"""  
        params = {}  
        for i, course_id in enumerate(course_ids):  
            params[f'courseids[{i}]'] = course_id  
          
        return self._call_api('mod_assign_get_assignments', params)  
      
    def create_quiz(self, course_id: int, name: str, intro: str) -> Dict:  
        """Create a quiz (requires custom web service or use course_modules)"""  
        # Note: Direct quiz creation via web service is limited  
        # You may need to use mod_quiz functions or create via course modules  
        params = {  
            'courseid': course_id,  
            'modulename': 'quiz',  
            'name': name,  
            'intro': intro  
        }  
        # This is a simplified example - actual implementation may vary  
        return self._call_api('core_course_create_module', params)  
      
    def get_quizzes(self, course_ids: List[int]) -> Dict:  
        """Get quizzes from courses"""  
        params = {}  
        for i, course_id in enumerate(course_ids):  
            params[f'courseids[{i}]'] = course_id  
          
        return self._call_api('mod_quiz_get_quizzes_by_courses', params)  
  

class MoodleGradeManager:  
    def __init__(self, moodle_url: str, token: str):  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
      
    def _call_api(self, function: str, params: Dict) -> Dict:  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        return response.json()  
      
    def update_grades(self, grades: List[Dict]) -> Dict:  
        """Update grades for assignments"""  
        params = {}  
        for i, grade in enumerate(grades):  
            params[f'grades[{i}][studentid]'] = grade['studentid']  
            params[f'grades[{i}][grade]'] = grade['grade']  
            params[f'grades[{i}][assignmentid]'] = grade['assignmentid']  
          
        return self._call_api('mod_assign_save_grades', params)  
      
    def get_grades(self, course_id: int, user_ids: Optional[List[int]] = None) -> Dict:  
        """Get grades for a course"""  
        params = {'courseid': course_id}  
        if user_ids:  
            for i, user_id in enumerate(user_ids):  
                params[f'userids[{i}]'] = user_id  
          
        return self._call_api('gradereport_user_get_grade_items', params)  
  
class MoodleCLOManager:  
    def __init__(self, moodle_url: str, token: str):  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
      
    def _call_api(self, function: str, params: Dict) -> Dict:  
        """Generic API caller"""  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        return response.json()  
      
    # ===== Competency Framework Management =====  
      
    def create_competency_framework(self, shortname: str, idnumber: str,   
                                   description: str = '') -> Dict:  
        """Create a competency framework to organize CLOs"""  
        params = {  
            'shortname': shortname,  
            'idnumber': idnumber,  
            'description': description,  
            'descriptionformat': 1  
        }  
        return self._call_api('core_competency_create_competency_framework', params)  
      
    def list_competency_frameworks(self, sort: str = 'shortname',   
                                   order: str = 'ASC') -> Dict:  
        """List all competency frameworks"""  
        params = {  
            'sort': sort,  
            'order': order  
        }  
        return self._call_api('core_competency_list_competency_frameworks', params)  
      
    def delete_competency_framework(self, framework_id: int) -> Dict:  
        """Delete a competency framework"""  
        params = {'id': framework_id}  
        return self._call_api('core_competency_delete_competency_framework', params)  
      
    # ===== CLO (Competency) Management =====  
      
    def create_clo(self, competency_framework_id: int, shortname: str,   
                   idnumber: str, description: str = '') -> Dict:  
        """Create a CLO (competency) within a framework"""  
        params = {  
            'shortname': shortname,  
            'idnumber': idnumber,  
            'description': description,  
            'descriptionformat': 1,  
            'competencyframeworkid': competency_framework_id  
        }  
        return self._call_api('core_competency_create_competency', params)  
      
    def read_clo(self, competency_id: int) -> Dict:  
        """Read a specific CLO"""  
        params = {'id': competency_id}  
        return self._call_api('core_competency_read_competency', params)  
      
    def update_clo(self, competency_id: int, updates: Dict) -> Dict:  
        """Update a CLO"""  
        params = {'id': competency_id, **updates}  
        return self._call_api('core_competency_update_competency', params)  
      
    def delete_clo(self, competency_id: int) -> Dict:  
        """Delete a CLO"""  
        params = {'id': competency_id}  
        return self._call_api('core_competency_delete_competency', params)  
      
    def list_clos(self, filters: Dict) -> Dict:  
        """List CLOs with filters"""  
        params = {'filters': filters}  
        return self._call_api('core_competency_list_competencies', params)  
      
    # ===== Course-CLO Assignment =====  
      
    def add_clo_to_course(self, course_id: int, competency_id: int) -> Dict:  
        """Assign a CLO to a course"""  
        params = {  
            'courseid': course_id,  
            'competencyid': competency_id  
        }  
        return self._call_api('core_competency_add_competency_to_course', params)  
      
    def remove_clo_from_course(self, course_id: int, competency_id: int) -> Dict:  
        """Remove a CLO from a course"""  
        params = {  
            'courseid': course_id,  
            'competencyid': competency_id  
        }  
        return self._call_api('core_competency_remove_competency_from_course', params)  
      
    def list_course_clos(self, course_id: int) -> Dict:  
        """List all CLOs assigned to a course"""  
        params = {'courseid': course_id}  
        return self._call_api('core_competency_list_course_competencies', params)  
      
    def count_course_clos(self, course_id: int) -> Dict:  
        """Count CLOs in a course"""  
        params = {'courseid': course_id}  
        return self._call_api('core_competency_count_competencies_in_course', params)  
      
    # ===== Alternative: Grade Outcomes (Traditional CLO System) =====  
      
    def create_outcome(self, shortname: str, fullname: str,   
                      scale_id: int, course_id: Optional[int] = None) -> Dict:  
        """Create a grade outcome (alternative CLO representation)  
          
        Note: This uses the traditional outcomes system.  
        Set course_id=None for site-wide outcomes.  
        """  
        # Note: Direct outcome creation via web service may be limited  
        # You might need to use CSV import or direct DB access  
        # This is a placeholder for the concept  
        raise NotImplementedError(  
            "Direct outcome creation via web service is limited. "  
            "Use CSV import via grade/edit/outcome/import.php or "  
            "the competency system instead."  
        )  
      
    # ===== CLO-Based Grade Assessment =====  
      
    def grade_competency_in_course(self, course_id: int, user_id: int,   
                                   competency_id: int, grade: int,   
                                   note: str = '') -> Dict:  
        """Grade a student on a specific CLO in a course"""  
        params = {  
            'courseid': course_id,  
            'userid': user_id,  
            'competencyid': competency_id,  
            'grade': grade,  
            'note': note  
        }  
        return self._call_api('core_competency_grade_competency_in_course', params)  
      
    def get_competency_grades(self, course_id: int, user_id: int) -> Dict:  
        """Get all competency grades for a user in a course"""  
        params = {  
            'courseid': course_id,  
            'userid': user_id  
        }  
        return self._call_api('core_competency_list_course_competencies', params)  