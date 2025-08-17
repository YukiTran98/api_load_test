#!/bin/bash

# export test_mode=default
test_mode_list=("spike" "soak" "stress")

read -p "Nhập test_mode: " input_mode
USE_CUSTOM_SHAPE=false
test_mode="default"

for mode in "${test_mode_list[@]}"; do
	if [[ "$input_mode" == "$mode" ]]; then
		USE_CUSTOM_SHAPE=true
		test_mode="$input_mode"
	fi
done

# Add run time
run_time=$(date +"%Y%m%d_%H%M%S")

echo "Input test_mode=$test_mode"
echo "Run time=$run_time"

# read -p "Nhập USE_CUSTOM_SHAPE: " USE_CUSTOM_SHAPE
export test_mode=$test_mode
export USE_CUSTOM_SHAPE=$USE_CUSTOM_SHAPE
export ENVIRONMENT=dev

# Run locust
mkdir -p reports/${test_mode}
locust -f main_api_test.py --headless --html reports/${test_mode}/${test_mode}_report_${run_time}.html
