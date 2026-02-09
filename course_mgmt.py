import requests
import json
import os
from dotenv import load_dotenv

# TLS verification. Set MOODLE_TLS_VERIFY=false only for local development with self-signed certs.
_TLS_VERIFY = os.environ.get('MOODLE_TLS_VERIFY', 'true').lower() != 'false'
  
class MoodleCourseManager:  
    def __init__(self, moodle_url, token):  
        """  
        Initialize Moodle connection  
          
        Args:  
            moodle_url: Base URL of your Moodle instance  
            token: Web service token from Moodle admin  
        """  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
      
    def _call_api(self, function_name, params):  
        """Make API call to Moodle"""  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function_name,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        return response.json()

    def create_courses(self, courses):  
        """  
        Create courses in Moodle  
          
        Args:  
            courses: List of course dictionaries with keys:  
                    fullname, shortname, categoryid (1 for default)  
          
        Returns:  
            List of created course objects  
        """  
        params = {}  
        for i, course in enumerate(courses):  
            for key, value in course.items():  
                params[f'courses[{i}][{key}]'] = value  
          
        result = self._call_api('core_course_create_courses', params)  
        return result  
      
    def delete_courses(self, course_ids):  
        """  
        Delete courses from Moodle  
          
        Args:  
            course_ids: List of course IDs to delete  
        """  
        params = {}  
        for i, course_id in enumerate(course_ids):  
            params[f'courseids[{i}]'] = course_id  
          
        result = self._call_api('core_course_delete_courses', params)  
        return result  
      
    def get_courses(self, course_id=None):  
        """  
        Get all courses if course_id is not specified otherwise return course with matching course_id
          
        Returns:  
            List of course objects  
        """  
        
        params = {}
        
        if course_id:
            params = {
                'options[ids][0]': course_id
            }
            
        result = self._call_api('core_course_get_courses', params=params)  
        return result  
      
    def enrol_users(self, enrollments):  
        """  
        Enrol users in courses with specific roles  
          
        Args:  
            enrollments: List of dicts with 'roleid', 'userid', 'courseid'  
                        Common role IDs: 5=student, 4=teacher, 3=editingteacher  
          
        Returns:  
            Result of enrollment operation  
        """  
        params = {}  
        for i, enrollment in enumerate(enrollments):  
            params[f'enrolments[{i}][roleid]'] = enrollment['roleid']  
            params[f'enrolments[{i}][userid]'] = enrollment['userid']  
            params[f'enrolments[{i}][courseid]'] = enrollment['courseid']  
          
        result = self._call_api('enrol_manual_enrol_users', params)  
        return result  
      
    def get_enrolled_users(self, course_id):  
        """  
        Get all users enrolled in a course  
          
        Args:  
            course_id: Course ID  
          
        Returns:  
            List of enrolled user objects  
        """  
        params = {'courseid': course_id}  
        result = self._call_api('core_enrol_get_enrolled_users', params)  
        return result  
  
# Example usage  
if __name__ == "__main__":  
    # Initialize  
    load_dotenv()
    token = os.getenv('TestUploadData')
    moodle = MoodleCourseManager(  
        moodle_url='http://localhost',  
        token=token  
    )  
      
    # Create courses  
    # new_courses = [  
    #     {  
    #         'fullname': 'Introduction to Python',  
    #         'shortname': 'PYTHON101',  
    #         'categoryid': 1,  # Default category  
    #         'summary': 'Learn Python programming basics'  
    #     },  
    #     {  
    #         'fullname': 'Advanced Machine Learning',  
    #         'shortname': 'ML201',  
    #         'categoryid': 1,  
    #         'summary': 'Deep dive into ML algorithms'  
    #     }  
    # ]  
      
    # created_courses = moodle.create_courses(new_courses)  
    # print("Created courses:", created_courses)  
      
    # Get all courses  
    # all_courses = moodle.get_courses()  
    # print(f"Total courses: {len(all_courses)}")  
    # print(f"Course details: {all_courses}")
      
    # Enrol users (assuming you have user IDs and course IDs)  
    # enrollments = [  
    #     {'roleid': 5, 'userid': 3, 'courseid': 2},  # Student role  
    #     {'roleid': 3, 'userid': 4, 'courseid': 2},  # Editing teacher role  
    # ]  
    # moodle.enrol_users(enrollments)  
    # print("Users enrolled successfully")  
      
    # Get enrolled users for a course  
    # course_id = 5
    # enrolled = moodle.get_enrolled_users(course_id=course_id)  
    # course_name = moodle.get_courses(course_id=course_id)
    # print(f"Enrolled users in course {course_name[0]['fullname']}(course_id: {course_id}): {len(enrolled)}") 
    # print("Enrolled users:") 
    # for enr in enrolled:
    #     print(enr)
    # Delete courses (use IDs from created courses)  
    deleted_courses_res = moodle.delete_courses([10])
    print(deleted_courses_res)