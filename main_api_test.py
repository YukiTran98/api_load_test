import pandas 
from locust import HttpUser, task, between, LoadTestShape
import os
import sys 
import yaml 
import json 

import
env = os.environ.get("ENV", "dev")
test_mode = os.environ.get("TEST_MODE", "default")


class MainApiTest(HttpUser):
    wait_time = between(1, 3)


    def on_start(self):
        self.api_name = 

    def get_random_input(self):
        pass


    @task
    def get_score(self):
        response = self.client.get("/api/model-score")
        if response.status_code == 200:
            data = response.json()
            df = pandas.DataFrame(data)
            print(df.head())
        else:
            print(f"Failed to retrieve data: {response.status_code}")


if os.environ.get("USE_CUSTOM_SHAPE", "false")=="true":
    class CustomLoadTest(LoadTestShape):

        def __init__(self):
            super().__init__()
            self.test_mode = test_mode 
            self.start_time = time.time()

            with open("./config/test_config.yaml", "r") as f:
                self.stages = json.load(f)

        def tick(self):
            run_time = self.get_run_time()

            if self.test_mode not in self.stages:
                return None 
            stage = self.stages[self.test_mode]
            
            elapsed = 0

            for stage in self.stages[self.test_mode]:
                elapsed += stage["duration"]
                if run_time < elapsed:
                    return (stage["users"], stage["spawn_rate"])

    