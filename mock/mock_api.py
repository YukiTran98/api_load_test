import pandas as pd
import numpy as np 
from flask import Flask, jsonify, request


app = Flask(__name__)

@app.route('/mock/data', methods=['GET'])
def health_check():
    """
    Health check endpoint to ensure the API is running.
    """
    return jsonify({"status": "ok"}), 200

@app.route('/mock/model-score', methods=['POST'])
def model_score():
    return jsonify({"score": 0.95}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)