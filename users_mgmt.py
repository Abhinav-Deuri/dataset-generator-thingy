import requests
import json
import sys
import os
from dotenv import load_dotenv

# TLS verification. Set MOODLE_TLS_VERIFY=false only for local development with self-signed certs.
_TLS_VERIFY = os.environ.get('MOODLE_TLS_VERIFY', 'true').lower() != 'false'
  
class MoodleUserManager:  
    def __init__(self, moodle_url, token):  
        """  
        Initialize Moodle connection  
          
        Args:  
            moodle_url: Base URL of your Moodle instance (e.g., 'https://your-moodle.com')  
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
      
    def create_users(self, users):  
        """  
        Create users in Moodle  
          
        Args:  
            users: List of user dictionaries with keys:  
                   username, firstname, lastname, email, password (optional)  
          
        Returns:  
            List of created user IDs  
        """  
        params = {}  
        for i, user in enumerate(users):  
            for key, value in user.items():  
                params[f'users[{i}][{key}]'] = value  
          
        result = self._call_api('core_user_create_users', params)  
        return result  
      
    def delete_users(self, user_ids):  
        """  
        Delete users from Moodle  
          
        Args:
            user_ids: List of user IDs to delete  
        """  
        params = {}  
        for i, user_id in enumerate(user_ids):  
            params[f'userids[{i}]'] = user_id  
          
        result = self._call_api('core_user_delete_users', params)  
        return result  
      
    def get_users(self, criteria=None):  
        """  
        Get users matching criteria  
          
        Args:  
            criteria: List of dicts with 'key' and 'value' (e.g., [{'key': 'email', 'value': 'user@example.com'}])  
                     If None, returns all users (requires appropriate permissions)  
          
        Returns:  
            List of user objects  
        """  
        params = {}
        if criteria:  
            for i, criterion in enumerate(criteria):  
                params[f'criteria[{i}][key]'] = criterion['key']  
                params[f'criteria[{i}][value]'] = criterion['value']  
        else:
            params['criteria'] = []
        
        print(params)
        result = self._call_api('core_user_get_users', params)  
        return result  
  
# Example usage  
if __name__ == "__main__":  
    # Initialize  
    load_dotenv()
    token = os.getenv("TestUploadData")
    print(token)
    moodle = MoodleUserManager(  
        moodle_url='http://localhost/',
        token=token
    )  
      
    # Create users  
    # new_users = [  
    #     {  
    #         'username': 'student1',  
    #         'firstname': 'John',  
    #         'lastname': 'Doe',  
    #         'email': 'john.doe@example.com',  
    #         'password': 'Password123!',  
    #         'auth': 'manual'  
    #     },  
    #     {  
    #         'username': 'teacher1',  
    #         'firstname': 'Jane',  
    #         'lastname': 'Smith',  
    #         'email': 'jane.smith@example.com',  
    #         'password': 'Password123!',  
    #         'auth': 'manual'  
    #     }  
    # ]  
      
    # created = moodle.create_users(new_users)  
    # print("Created users:", created)  
      
      
    # Delete users (use IDs from created users)  
    deleted_users = moodle.delete_users([846])
    print("Deleted users: ", deleted_users)
    
    # Get users
    users = moodle.get_users(criteria=[{'key': 'id', 'value': 846}])  
    print("Found users:", users)  
