import requests  
import json  
from typing import List, Dict, Optional  
from datetime import datetime  
from pathlib import Path  
  
  
class MoodleDataRetriever:  
    """  
    Retrieves user and course data from Moodle via web services  
    """  
      
    def __init__(self, moodle_url: str, token: str, output_dir: str = './moodle_data'):  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
        self.output_dir = Path(output_dir)  
        self.output_dir.mkdir(exist_ok=True)  
          
        # Storage for retrieved data  
        self.retrieved_data = {  
            'retrieval_timestamp': datetime.now().isoformat(),  
            'users': [],  
            'courses': [],  
            'enrollments': []  
        }  
      
    def _call_api(self, function: str, params: Dict) -> Dict:  
        """Generic API caller"""  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function,  
            'moodlewsrestformat': 'json',  
            **params  
        }  
        response = requests.post(self.base_url, data=data)  
        return response.json()  
      
    # ===== User Retrieval =====  
      
    def get_all_users(self) -> List[Dict]:  
        """Retrieve all users from Moodle"""  
        print("Fetching all users...")  
          
        # Use wildcard search to get all users  
        params = {  
            'criteria[0][key]': 'firstname',  
            'criteria[0][value]': '%'  
        }  
          
        result = self._call_api('core_user_get_users', params)  
          
        if 'users' in result:  
            self.retrieved_data['users'] = result['users']  
            print(f"✓ Retrieved {len(result['users'])} users")  
            return result['users']  
          
        return []  
      
    def get_users_by_criteria(self, criteria: List[Dict]) -> List[Dict]:  
        """  
        Get users by specific criteria  
          
        Args:  
            criteria: List of dicts with 'key' and 'value'  
                     e.g., [{'key': 'username', 'value': 'student1'}]  
        """  
        print(f"Fetching users with {len(criteria)} criteria...")  
          
        params = {}  
        for i, criterion in enumerate(criteria):  
            params[f'criteria[{i}][key]'] = criterion['key']  
            params[f'criteria[{i}][value]'] = criterion['value']  
          
        result = self._call_api('core_user_get_users', params)  
          
        if 'users' in result:  
            print(f"✓ Found {len(result['users'])} matching users")  
            return result['users']  
          
        return []  
      
    def get_users_by_field(self, field: str, values: List[str]) -> List[Dict]:  
        """  
        Get users by a specific field (id, username, email, idnumber)  
          
        Args:  
            field: Field name ('id', 'username', 'email', 'idnumber')  
            values: List of values to search for  
        """  
        print(f"Fetching users by {field}...")  
          
        params = {'field': field}  
        for i, value in enumerate(values):  
            params[f'values[{i}]'] = value  
          
        result = self._call_api('core_user_get_users_by_field', params)  
          
        if isinstance(result, list):  
            print(f"✓ Retrieved {len(result)} users")  
            return result  
          
        return []  
      
    # ===== Course Retrieval =====  
      
    def get_all_courses(self) -> List[Dict]:  
        """Retrieve all courses from Moodle"""  
        print("Fetching all courses...")  
          
        result = self._call_api('core_course_get_courses', {})  
          
        if isinstance(result, list):  
            self.retrieved_data['courses'] = result  
            print(f"✓ Retrieved {len(result)} courses")  
            return result  
          
        return []  
      
    def get_courses_by_field(self, field: str, value: str) -> List[Dict]:  
        """  
        Get courses by specific field  
          
        Args:  
            field: Field name ('id', 'shortname', 'idnumber', 'category')  
            value: Value to search for  
        """  
        print(f"Fetching courses by {field}={value}...")  
          
        params = {  
            'field': field,  
            'value': value  
        }  
          
        result = self._call_api('core_course_get_courses_by_field', params)  
          
        if 'courses' in result:  
            print(f"✓ Found {len(result['courses'])} matching courses")  
            return result['courses']  
          
        return []  
      
    # ===== Enrollment Retrieval =====  
      
    def get_enrolled_users(self, course_id: int) -> List[Dict]:  
        """Get all users enrolled in a specific course"""  
        print(f"Fetching enrollments for course {course_id}...")  
          
        params = {'courseid': course_id}  
        result = self._call_api('core_enrol_get_enrolled_users', params)  
          
        if isinstance(result, list):  
            # Store enrollments with course context  
            for user in result:  
                enrollment = {  
                    'userid': user['id'],  
                    'courseid': course_id,  
                    'username': user.get('username'),  
                    'fullname': user.get('fullname'),  
                    'roles': user.get('roles', [])  
                }  
                self.retrieved_data['enrollments'].append(enrollment)  
              
            print(f"✓ Retrieved {len(result)} enrolled users")  
            return result  
          
        return []  
      
    def get_user_courses(self, user_id: int) -> List[Dict]:  
        """Get all courses a user is enrolled in"""  
        print(f"Fetching courses for user {user_id}...")  
          
        params = {'userid': user_id}  
        result = self._call_api('core_enrol_get_users_courses', params)  
          
        if isinstance(result, list):  
            print(f"✓ User enrolled in {len(result)} courses")  
            return result  
          
        return []  
      
    # ===== Comprehensive Retrieval =====  
      
    def retrieve_all_data(self, course_ids: Optional[List[int]] = None):  
        """  
        Retrieve all user and course data  
          
        Args:  
            course_ids: Optional list of specific course IDs to retrieve.  
                       If None, retrieves all courses.  
        """  
        print("\n=== Starting Data Retrieval ===\n")  
          
        # 1. Get all users  
        self.get_all_users()  
          
        # 2. Get all courses  
        courses = self.get_all_courses()  
          
        # 3. Get enrollments for each course  
        if course_ids is None:  
            course_ids = [c['id'] for c in courses if 'id' in c]  
          
        for course_id in course_ids:  
            try:  
                self.get_enrolled_users(course_id)  
            except Exception as e:  
                print(f"Warning: Could not retrieve enrollments for course {course_id}: {e}")  
          
        print("\n=== Data Retrieval Complete ===")  
        self._print_summary()  
      
    def _print_summary(self):  
        """Print summary of retrieved data"""  
        print(f"\nSummary:")  
        print(f"  Users: {len(self.retrieved_data['users'])}")  
        print(f"  Courses: {len(self.retrieved_data['courses'])}")  
        print(f"  Enrollments: {len(self.retrieved_data['enrollments'])}")  
      
    # ===== Export Functions =====  
      
    def save_to_json(self, filename: str = 'moodle_data_export.json'):  
        """Save all retrieved data to a single JSON file"""  
        output_file = self.output_dir / filename  
          
        with open(output_file, 'w') as f:  
            json.dump(self.retrieved_data, f, indent=2)  
          
        print(f"\n✓ Data exported to: {output_file}")  
        return output_file  
      
    def save_to_csv(self):  
        """Save retrieved data to separate CSV files"""  
        import csv  
          
        # Save users  
        if self.retrieved_data['users']:  
            users_file = self.output_dir / 'users.csv'  
            with open(users_file, 'w', newline='', encoding='utf-8') as f:  
                fieldnames = ['id', 'username', 'firstname', 'lastname', 'email', 'idnumber']  
                writer = csv.DictWriter(f, fieldnames=fieldnames)  
                writer.writeheader()  
                  
                for user in self.retrieved_data['users']:  
                    writer.writerow({  
                        'id': user.get('id', ''),  
                        'username': user.get('username', ''),  
                        'firstname': user.get('firstname', ''),  
                        'lastname': user.get('lastname', ''),  
                        'email': user.get('email', ''),  
                        'idnumber': user.get('idnumber', '')  
                    })  
            print(f"✓ Users exported to: {users_file}")  
          
        # Save courses  
        if self.retrieved_data['courses']:  
            courses_file = self.output_dir / 'courses.csv'  
            with open(courses_file, 'w', newline='', encoding='utf-8') as f:  
                fieldnames = ['id', 'fullname', 'shortname', 'categoryid', 'visible']  
                writer = csv.DictWriter(f, fieldnames=fieldnames)  
                writer.writeheader()  
                  
                for course in self.retrieved_data['courses']:  
                    writer.writerow({  
                        'id': course.get('id', ''),  
                        'fullname': course.get('fullname', ''),  
                        'shortname': course.get('shortname', ''),  
                        'categoryid': course.get('categoryid', ''),  
                        'visible': course.get('visible', '')  
                    })  
            print(f"✓ Courses exported to: {courses_file}")  
          
        # Save enrollments  
        if self.retrieved_data['enrollments']:  
            enrollments_file = self.output_dir / 'enrollments.csv'  
            with open(enrollments_file, 'w', newline='', encoding='utf-8') as f:  
                fieldnames = ['userid', 'courseid', 'username', 'fullname', 'roles']  
                writer = csv.DictWriter(f, fieldnames=fieldnames)  
                writer.writeheader()  
                  
                for enrollment in self.retrieved_data['enrollments']:  
                    roles_str = ', '.join([r.get('shortname', '') for r in enrollment.get('roles', [])])  
                    writer.writerow({  
                        'userid': enrollment.get('userid', ''),  
                        'courseid': enrollment.get('courseid', ''),  
                        'username': enrollment.get('username', ''),  
                        'fullname': enrollment.get('fullname', ''),  
                        'roles': roles_str  
                    })  
            print(f"✓ Enrollments exported to: {enrollments_file}")  
  
  
# ===== Usage Examples =====  
  
if __name__ == '__main__':  
    # Initialize retriever  
    retriever = MoodleDataRetriever(  
        moodle_url='http://localhost/',  
        token='57b24932ffb3de6ab734febbda3f827b',  
        output_dir='./moodle_exports'  
    )  
      
    # Example 1: Retrieve all data  
    retriever.retrieve_all_data()  
    retriever.save_to_json('complete_export.json')  
    retriever.save_to_csv()  
      
    # Example 2: Get specific users  
    users = retriever.get_users_by_criteria([  
        {'key': 'username', 'value': 'student1'}  
    ])  
    print(f"Found users: {users}")  
      
    # Example 3: Get specific courses  
    courses = retriever.get_courses_by_field('shortname', '')  
    print(f"Found courses: {courses}")  
      
    # Example 4: Get enrollments for a specific course  
    enrollments = retriever.get_enrolled_users(course_id=1)  
    print(f"Enrollments: {enrollments}")  
      
    # Example 5: Get all courses for a specific user  
    user_courses = retriever.get_user_courses(user_id=3)  
    print(f"User courses: {user_courses}")