import time
import subprocess
import json

KUBECONFIG = '/path/to/kubeconfig'  # Update with your kubeconfig path

# Define resource thresholds
MEMORY_THRESHOLD = 100 * 1024 * 1024  # Example: 100 MiB
CPU_THRESHOLD = 100 * 1000 * 1000  # Example: 100 mCPU
SCALING_THRESHOLD = 80  # Percentage of resource usage to trigger scaling

# Function to check pod status
def check_pod_status(pod):
    try:
        result = subprocess.run(['kubectl', 'get', 'pod', pod, '-o', 'json', '--kubeconfig', KUBECONFIG], stdout=subprocess.PIPE)
        pod_info = json.loads(result.stdout)
        return pod_info['status']
    except Exception as e:
        print(f'Error checking pod status: {e}')
        return None

# Function to restart unhealthy pods
def restart_pod(pod):
    try:
        subprocess.run(['kubectl', 'delete', 'pod', pod, '--kubeconfig', KUBECONFIG])  # Kubernetes will restart it
        print(f'Restarted pod: {pod}')
    except Exception as e:
        print(f'Error restarting pod {pod}: {e}')

# Function to check resource limits
def check_resource_limits(pod):
    try:
        result = subprocess.run(['kubectl', 'get', 'pod', pod, '-o', 'json', '--kubeconfig', KUBECONFIG], stdout=subprocess.PIPE)
        pod_info = json.loads(result.stdout)
        containers = pod_info['spec']['containers']

        for container in containers:
            # Check memory usage
            resources = container.get('resources', {})
            limits = resources.get('limits', {})
            memory_limit = limits.get('memory')
            cpu_limit = limits.get('limits')

            if memory_limit and is_memory_exceeded(memory_limit):
                print(f'Pod {pod} exceeded memory limit. Restarting...')
                restart_pod(pod)
            if cpu_limit and is_cpu_exceeded(cpu_limit):
                print(f'Pod {pod} exceeded CPU limit. Restarting...')
                restart_pod(pod)
    except Exception as e:
        print(f'Error checking resource limits for pod {pod}: {e}')

# Placeholder to determine if memory is exceeded
def is_memory_exceeded(memory):
    # Convert memory from string (e.g., "200Mi") to integer for comparison
    memory_mi = convert_memory_to_mi(memory)
    return memory_mi > MEMORY_THRESHOLD

# Placeholder to determine if CPU is exceeded
def is_cpu_exceeded(cpu):
    # Convert CPU from string (e.g., "200m") to integer for comparison
    cpu_m = convert_cpu_to_m(cpu)
    return cpu_m > CPU_THRESHOLD

# Convert memory from string to MiB
def convert_memory_to_mi(memory_str):
    # Logic to convert the memory string to integer MiB
    return int(memory_str[:-2]) * 1024 if memory_str.endswith('Mi') else int(memory_str[:-1])  # Simplified

# Convert CPU from string to mCPU
def convert_cpu_to_m(cpu_str):
    return int(cpu_str[:-1])  # Simplified

# Function to trigger cluster scaling
def scale_cluster():
    try:
        print('Triggering cluster scaling...')
        # Add logic to scale the cluster (e.g., using a Kubernetes API or CLI command)
    except Exception as e:
        print(f'Error scaling cluster: {e}')

# Main monitoring loop
if __name__ == '__main__':
    while True:
        pods = ['pod1', 'pod2', 'pod3']  # Replace with your pod list
        for pod in pods:
            status = check_pod_status(pod)
            if status and status['phase'] != 'Running':
                print(f'Pod {pod} is unhealthy: {status}')
                restart_pod(pod)
            check_resource_limits(pod)
        time.sleep(60)  # Wait before checking again