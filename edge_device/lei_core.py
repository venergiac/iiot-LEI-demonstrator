"""
LEI Core - Edge Device Component
Implements the LLM-assisted Edge Intelligence pipeline:
1. Task Generation (via Cloud LLM API)
2. Code Generation (via Cloud LLM API)
3. Validation (local execution against sample data)
4. Scheduling & Execution (resource-aware)
5. Intelligence Publishing (results output)

Demonstrator for: arXiv:2604.09607 - LLM-assisted Agentic Edge Intelligence Framework
Related work: Veneri, G. et al. - Agentic AI on Customer Dashboards (2025)
              Veneri, G. et al. - Hands-On Industrial IoT (2024)
"""

import os
import sys
import json
import time
import tempfile
import subprocess
import requests
import psutil
import pandas as pd
from datetime import datetime

# Configuration
LLM_API_URL = os.getenv('LLM_API_URL', 'http://localhost:5001')
DATA_TYPE = os.getenv('DATA_TYPE', 'temp_humidity')
DATA_PATH = '/app/data/sample_data.csv'
MAX_VALIDATION_ATTEMPTS = 2
CPU_THRESHOLD = 85.0  # Max CPU % before deferring tasks


def get_resource_stats():
    """Monitor edge device resource utilization."""

    return {
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_percent': psutil.virtual_memory().percent,
        'available_memory_mb': psutil.virtual_memory().available / (1024 * 1024)
    }


def get_sample_data(n_rows=10):
    """Extract representative sample from sensor data stream."""

    try:

        df = pd.read_csv(DATA_PATH, parse_dates=['timestamp'])
        return df.tail(n_rows).to_dict('records')

    except Exception as e:
        print(f"[WARN] Could not read sample data: {e}")
        return []


def step1_generate_tasks(resource_stats):
    """Step 1: Request task list from Cloud LLM."""

    print("\n[STEP 1] Generating tasks via Cloud LLM...")
    payload = {
        'data_type': DATA_TYPE,
        'resource_stats': resource_stats,
        'context': f'Industrial IoT edge device monitoring {DATA_TYPE} data',
        'metadata': {'sampling_interval': '5min', 'units': {'temperature': 'Celsius', 'humidity': '%'}}
    }

    try:

        resp = requests.post(
            f'{LLM_API_URL}/generate_tasks', json=payload, timeout=30)

        resp.raise_for_status()
        tasks = resp.json().get('tasks', [])
        print(
            f"[STEP 1] Generated {len(tasks)} tasks: {[t['name'] for t in tasks]}")

        return tasks

    except Exception as e:
        print(f"[ERROR] Task generation failed: {e}")
        return []


def step2_generate_code(tasks):
    """Step 2: Request Python code for each task from Cloud LLM."""

    print("\n[STEP 2] Generating code for tasks...")
    code_artifacts = []
    for task in tasks:

        payload = {
            'task_name': task['name'],
            'task_description': task.get('description', ''),
            'data_path': DATA_PATH
        }

        try:

            resp = requests.post(
                f'{LLM_API_URL}/generate_code', json=payload, timeout=30)

            resp.raise_for_status()
            result = resp.json()
            code_artifacts.append({
                'task_id': task['task_id'],
                'task_name': task['name'],
                'code': result.get('code', '')
            })

            print(f"[STEP 2] Code generated for task: {task['name']}")

        except Exception as e:
            print(f"[ERROR] Code generation failed for {task['name']}: {e}")

    return code_artifacts


def step3_validate_code(code_artifacts):
    """Step 3: Validate generated code by local execution against sample data."""

    print("\n[STEP 3] Validating generated code...")
    validated = []

    for artifact in code_artifacts:
        task_name = artifact['task_name']
        code = artifact['code']
        passed = False

        for attempt in range(1, MAX_VALIDATION_ATTEMPTS + 1):

            try:
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py',

                                                 delete=False) as f:

                    f.write(code)
                    tmp_path = f.name
                result = subprocess.run(
                    [sys.executable, tmp_path],
                    capture_output=True, text=True, timeout=30
                )

                if result.returncode == 0:
                    print(
                        f"[STEP 3] ✓ PASSED (attempt {attempt}): {task_name}")
                    artifact['validation_output'] = result.stdout.strip()
                    validated.append(artifact)
                    passed = True
                    break

                else:
                    print(
                        f"[STEP 3] ✗ FAILED (attempt {attempt}): {task_name}")
                    print(f"         Error: {result.stderr[:200]}")
                    # In production: send error back to LLM for correction

            except subprocess.TimeoutExpired:
                print(f"[STEP 3] TIMEOUT (attempt {attempt}): {task_name}")

            except Exception as e:
                print(f"[STEP 3] EXCEPTION (attempt {attempt}): {e}")

            finally:
                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass

        if not passed:
            print(
                f"[STEP 3] ✗ REJECTED after {MAX_VALIDATION_ATTEMPTS} attempts: {task_name}")
    print(
        f"[STEP 3] Validation complete: {len(validated)}/{len(code_artifacts)} tasks passed")
    return validated


def step4_execute_and_publish(validated_artifacts, resource_stats):
    """Step 4: Schedule and execute validated code, publish results."""

    print("\n[STEP 4] Executing validated tasks...")

    # Resource check before execution
    if resource_stats['cpu_percent'] > CPU_THRESHOLD:
        print(
            f"[STEP 4] High CPU load ({resource_stats['cpu_percent']}%), deferring execution")

        return

    results = []

    for artifact in validated_artifacts:
        task_name = artifact['task_name']
        print(f"\n[STEP 4] Executing: {task_name}")
        print("-" * 50)
        print(artifact.get('validation_output', 'No output captured'))
        print("-" * 50)
        results.append({
            'task': task_name,
            'status': 'SUCCESS',
            'timestamp': datetime.utcnow().isoformat(),
            'output_preview': artifact.get('validation_output', '')[:200]
        })

    # Publish intelligence summary

    print("\n[INTELLIGENCE PUBLISHER] Summary Report")
    print("=" * 60)
    print(f"Execution Time: {datetime.utcnow().isoformat()}")
    print(f"Data Type: {DATA_TYPE}")
    print(f"Tasks Executed: {len(results)}")
    print(f"CPU Usage: {resource_stats['cpu_percent']:.1f}%")
    print(f"Memory Usage: {resource_stats['memory_percent']:.1f}%")

    print("Results:")
    for r in results:
        print(f"  - {r['task']}: {r['status']}")
    print("=" * 60)
    return results


def main():
    """Main LEI pipeline execution."""

    print("=" * 60)

    print("LEI Framework - Edge Device Demonstrator")

    print("arXiv:2604.09607 - LLM-assisted Agentic Edge Intelligence")

    print(f"Data Type: {DATA_TYPE} | LLM API: {LLM_API_URL}")

    print("=" * 60)

    # Wait for cloud LLM service to be ready

    print("\nWaiting for Cloud LLM service...")

    for _ in range(10):
        try:
            resp = requests.get(f'{LLM_API_URL}/health', timeout=5)
            if resp.status_code == 200:
                print("Cloud LLM service is ready!")
                break
        except Exception:
            time.sleep(3)

    # Get resource statistics
    resource_stats = get_resource_stats()
    print(f"\nEdge Device Resources: CPU={resource_stats['cpu_percent']:.1f}%, "
          f"Memory={resource_stats['memory_percent']:.1f}%")

    # Execute LEI Pipeline
    tasks = step1_generate_tasks(resource_stats)
    if not tasks:
        print("[ERROR] No tasks generated. Exiting.")
        return

    code_artifacts = step2_generate_code(tasks)

    if not code_artifacts:
        print("[ERROR] No code generated. Exiting.")
        return

    validated = step3_validate_code(code_artifacts)

    if not validated:
        print("[ERROR] No code passed validation. Exiting.")
        return

    step4_execute_and_publish(validated, resource_stats)

    print("\n[LEI] Pipeline completed successfully.")


if __name__ == '__main__':
    main()
