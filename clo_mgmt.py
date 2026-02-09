import requests
import json
from dotenv import load_dotenv
import os

# TLS verification. Set MOODLE_TLS_VERIFY=false only for local development with self-signed certs.
_TLS_VERIFY = os.environ.get('MOODLE_TLS_VERIFY', 'true').lower() != 'false'
  
class MoodleCompetencyManager:  
    def __init__(self, moodle_url, token):  
        """  
        Initialize the Moodle Competency Manager  
          
        Args:  
            moodle_url: Base URL of your Moodle instance (e.g., 'https://moodle.example.com')  
            token: Web service token for authentication  
        """  
        self.base_url = f"{moodle_url}/webservice/rest/server.php"  
        self.token = token  
      
    def _call_api(self, function_name, params=None):  
        """Make a web service call to Moodle"""  
        data = {  
            'wstoken': self.token,  
            'wsfunction': function_name,  
            'moodlewsrestformat': 'json'  
        }  
        if params:  
            data.update(params)  
          
        response = requests.post(self.base_url, data=data, verify=_TLS_VERIFY)
        response.raise_for_status()  
        return response.json()  
      
    def create_competency(self, framework_id, shortname, idnumber, description=""):  
        """  
        Create a new competency  
          
        Args:  
            framework_id: ID of the competency framework  
            shortname: Short name for the competency  
            idnumber: Unique identifier for the competency  
            description: Description of the competency  
              
        Returns:  
            Created competency object  
        """  
        params = {  
            'competency[competencyframeworkid]': framework_id,  
            'competency[shortname]': shortname,  
            'competency[idnumber]': idnumber,  
            'competency[description]': description  
        }  
        return self._call_api('core_competency_create_competency', params)  
      
    def add_competency_to_course(self, course_id, competency_id):  
        """  
        Add a competency to a course  
          
        Args:  
            course_id: ID of the course  
            competency_id: ID of the competency to add  
              
        Returns:  
            Course competency object  
        """  
        params = {  
            'courseid': course_id,  
            'competencyid': competency_id  
        }  
        return self._call_api('core_competency_add_competency_to_course', params)  
      
    def list_course_competencies(self, course_id):  
        """  
        Get all competencies for a course  
          
        Args:  
            course_id: ID of the course  
              
        Returns:  
            List of competencies associated with the course  
        """  
        params = {'id': course_id}  
        return self._call_api('core_competency_list_course_competencies', params)  
      
    def count_courses_using_competency(self, competency_id):  
        """  
        Count how many courses use a competency  
          
        Args:  
            competency_id: ID of the competency  
              
        Returns:  
            Number of courses using the competency  
        """  
        params = {'id': competency_id}  
        return self._call_api('core_competency_count_courses_using_competency', params)  
      
    def remove_competency_from_course(self, course_id, competency_id):  
        """  
        Remove a competency from a course  
          
        Args:  
            course_id: ID of the course  
            competency_id: ID of the competency to remove  
              
        Returns:  
            Success status  
        """  
        params = {  
            'courseid': course_id,  
            'competencyid': competency_id  
        }  
        return self._call_api('core_competency_remove_competency_from_course', params)  
      
    def delete_competency(self, competency_id):  
        """  
        Delete a competency  
          
        Args:  
            competency_id: ID of the competency to delete  
              
        Returns:  
            Success status  
        """  
        params = {'id': competency_id}  
        return self._call_api('core_competency_delete_competency', params)  
      
    def list_frameworks(self):  
        """List all competency frameworks"""  
        params = {  
            'sort': 'shortname',  
            'order': 'ASC',  
            'skip': 0,  
            'limit': 100,  
            'context[contextid]': 1,  # System context  
            'includes': 'self',  
            'onlyvisible': 0,  
            'query': ''  
        }  
        return self._call_api('core_competency_list_competency_frameworks', params)
      
    def create_blooms_taxonomy_competencies(self, framework_id, course_id):  
        """  
        Create Bloom's Taxonomy competencies and add them to a course  
          
        Args:  
            framework_id: ID of the competency framework  
            course_id: ID of the course to add competencies to  
              
        Returns:  
            List of created competency IDs  
        """  
        blooms_levels = [  
            ('Remember', 'BT1', 'Recall facts and basic concepts'),  
            ('Understand', 'BT2', 'Explain ideas or concepts'),  
            ('Apply', 'BT3', 'Use information in new situations'),  
            ('Analyze', 'BT4', 'Draw connections among ideas'),  
            ('Evaluate', 'BT5', 'Justify a stand or decision'),  
            ('Create', 'BT6', 'Produce new or original work')  
        ]  
          
        created_ids = []  
        for shortname, idnumber, description in blooms_levels:  
            # Create competency  
            competency = self.create_competency(  
                framework_id=framework_id,  
                shortname=shortname,  
                idnumber=idnumber,  
                description=description  
            )  
            competency_id = competency['id']  
            created_ids.append(competency_id)  
            print(f"Created competency: {shortname} (ID: {competency_id})")  
              
            # Add to course  
            self.add_competency_to_course(course_id, competency_id)  
            print(f"Added {shortname} to course {course_id}")  
          
        return created_ids 
    
    def list_courses_using_competency(self, competency_id):  
        """  
        Get list of courses using a competency  
        
        Args:  
            competency_id: ID of the competency  
            
        Returns:  
            List of course objects using this competency  
        """  
        params = {'id': competency_id}  
        return self._call_api('tool_lp_list_courses_using_competency', params)
      
    def cleanup_competencies(self, competency_ids):  
        """  
        Remove competencies from all courses and delete them  
          
        Args:  
            competency_ids: List of competency IDs to clean up  
        """  
        for comp_id in competency_ids:  
            # Check which courses use this competency  
            count = self.count_courses_using_competency(comp_id)  
            courses = self.list_courses_using_competency(comp_id)
            course_ids = [course['id'] for course in courses]
            print(f"Competency {comp_id} is used in {count} course(s)")  
            print(f"Courses using competency: {course_ids}")
            for course_id in course_ids:
                print(f"removing competency from course: {course_id}")
                removed = self.remove_competency_from_course(course_id=course_id, competency_id=comp_id)
              
            # Delete the competency  
            try:  
                result = self.delete_competency(comp_id)  
                print(f"Deleted competency {comp_id}: {result}")  
            except Exception as e:  
                print(f"Failed to delete competency {comp_id}: {e}")  
            
            print()
  
  
# Example usage  
if __name__ == "__main__":  
    # Configuration  
    load_dotenv()
    MOODLE_URL = "http://localhost"  
    TOKEN = os.getenv('TestUploadData')  
    FRAMEWORK_ID = 1  # Use an existing framework ID  
    COURSE_ID = 8    # Your test course ID  
      
    # Initialize manager  
    manager = MoodleCompetencyManager(MOODLE_URL, TOKEN)  
      
    # List available frameworks  
    # print("Available frameworks:")  
    # frameworks = manager.list_frameworks()  
    # print(frameworks)
    # print('\n\n\n')
    # for fw in frameworks:  
    #     print(f"  - {fw['shortname']} (ID: {fw['id']})")  
      
    # # Create Bloom's Taxonomy competencies and add to course  
    # print("\nCreating Bloom's Taxonomy competencies...")  
    # competency_ids = manager.create_blooms_taxonomy_competencies(FRAMEWORK_ID, COURSE_ID)  
    # print(competency_ids)
    
    # # Get all competencies for the course  
    # print(f"\nCompetencies in course {COURSE_ID}:")  
    # course_comps = manager.list_course_competencies(COURSE_ID)  
    # for comp in course_comps:  
    #     print(f"  - {comp['competency']['shortname']}: {comp['competency']['description']}")  
      
    # Cleanup
    competency_ids = [7, 8, 9, 10, 11, 12]
    print("\nCleaning up competencies...")  
    manager.cleanup_competencies(competency_ids)