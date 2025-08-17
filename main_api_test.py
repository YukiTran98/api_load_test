import pandas 
from locust import HttpUser, task, between, LoadTestShape
import os
import sys 
import yaml 
import json 
import time 
import random

env = os.environ.get("ENVIRONMENT")
test_mode = os.environ.get("test_mode")

# Read model_config 
with open("./configs/model_config.yaml", "r") as f:
    model_config = yaml.safe_load(f)

def load_api_config():
    with open("./configs/api_config.yaml", "r") as f:
        api_config = yaml.safe_load(f)
    return api_config

def get_random_model(product_id, model_config):
    possible_config = [entry for entry in model_config if product_id in entry["product_id"]]
    if not possible_config:
        raise ValueError(f"No model configuration found for product_id: {product_id}")
    
    # Random 1 config
    random_config = random.choice(possible_config)

    # Get model type 
    random_model_type = random.choice(random_config["model_type"])
    random_partner_id = random.choice(random_config["partner_code"])

    return random_model_type, random_partner_id

class MainApiTest(HttpUser):
    wait_time = between(1, 3)
    host = load_api_config()[env]['host']
    max_retries = 2

    def on_start(self):
        self.api_name = load_api_config()[env]['combine_api_name']
        self.retry_cache = {}

    def get_random_input(self):
        # Lấy danh sách loan_app_id 
        product_id = random.choices(['1234', '2345'])[0]

        model_type, partner_code = get_random_model(product_id, model_config)

        return product_id, model_type, partner_code 

    def load_cic_test(self):
        with open("./configs/test_mode.json", 'r') as f:
            test_config = json.load(f)
        return test_config 
    
    def generate_payload(self):
        loan_app_id = random.randint(100000, 999999)
        product_id, model_type, partner_code = self.get_random_input()
        
        payload = {
            "loan_app_id": loan_app_id,
            "product_id": product_id,
            "model_type": model_type,
            "partner_code": partner_code,
            "is_test": True
        }

        self.retry_cache[loan_app_id] = (payload, 0)
        return payload
    
    def send_request_with_retry(self, payload):
        loan_id = payload["loan_app_id"]
        retries = self.retry_cache[loan_id][1]
        
        while retries < self.max_retries:
            with self.client.post(f"/{self.api_name}/model-score", json=payload, catch_response=True) as response:
                if response.status_code == 200:
                    response.success()
                    del self.retry_cache[loan_id]
                    break
                else:
                    retries +=1
                    print(f"{loan_id} retry attempt {retries}")
                    self.retry_cache[loan_id]= (payload, retries)
                    if retries >= self.max_retries:
                        response.failure(f"Failed after {retries} attempts: {response.text}")

    @task
    def score_model(self):
        # Retry any cached failure first
        if self.retry_cache:
            loan_id, (payload, retry_count) = next(iter(self.retry_cache.items()))
        else:
            payload = self.generate_payload()

        self.send_request_with_retry(payload)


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
                
            return None 

    