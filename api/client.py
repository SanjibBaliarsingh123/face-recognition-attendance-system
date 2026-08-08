import requests


class APIClient:

    def __init__(self):

        self.base_url = "http://localhost:8000"


    def register_embedding(self, employee_id, embedding):

        url = f"{self.base_url}/register"

        payload = {
            "employee_id": employee_id,
            "embedding": embedding
        }

        response = requests.post(url, json=payload)

        return response.json()


    def get_employee_embedding(self, employee_id):

        url = f"{self.base_url}/employee/{employee_id}"

        response = requests.get(url)

        return response.json()