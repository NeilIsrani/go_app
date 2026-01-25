import requests
import time
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta

def load_test(url, duration_seconds=30):
    response_times = []
    start_time = time.time()
    end_time = start_time + duration_seconds
    
    print(f"Starting load test for {duration_seconds} seconds...")
    
    while time.time() < end_time:
        try:
            start_request = time.time()
            response = requests.get(url, timeout=10)
            end_request = time.time()
            
            response_time = (end_request - start_request) * 1000  # Convert to milliseconds
            response_times.append(response_time)
            
            if response.status_code == 200:
                print(f"Request {len(response_times)}: {response_time:.2f}ms")
            else:
                print(f"Request {len(response_times)}: Failed with status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            
    return response_times

# Replace with your EC2 public IP
EC2_URL = "http://54.245.162.100:8080/albums"

# Run the test
response_times = load_test(EC2_URL)

# Plot the results
plt.figure(figsize=(12, 8))

# Histogram
plt.subplot(2, 1, 1)
plt.hist(response_times, bins=50, alpha=0.7, color='blue')
plt.xlabel('Response Time (ms)')
plt.ylabel('Frequency')
plt.title('Distribution of Response Times')

# Scatter plot over time
plt.subplot(2, 1, 2)
plt.scatter(range(len(response_times)), response_times, alpha=0.6)
plt.xlabel('Request Number')
plt.ylabel('Response Time (ms)')
plt.title('Response Times Over Time')

plt.tight_layout()
plt.show()

# Calculate statistics
stats = {
    'total_requests': len(response_times),
    'average': np.mean(response_times),
    'median': np.median(response_times),
    'min': np.min(response_times),
    'max': np.max(response_times),
    'std_dev': np.std(response_times),
    'p50': np.percentile(response_times, 50),
    'p75': np.percentile(response_times, 75),
    'p90': np.percentile(response_times, 90),
    'p95': np.percentile(response_times, 95),
    'p99': np.percentile(response_times, 99),
}

# Calculate gaps
median_to_p95_gap = stats['p95'] - stats['median']
median_to_p99_gap = stats['p99'] - stats['median']
p95_to_p99_gap = stats['p99'] - stats['p95']

# Print statistics
print(f"\n{'='*60}")
print(f"LOAD TEST STATISTICS")
print(f"{'='*60}")
print(f"Total requests: {stats['total_requests']}")
print(f"\nResponse Time Statistics (ms):")
print(f"  Minimum:        {stats['min']:.2f}ms")
print(f"  Maximum:        {stats['max']:.2f}ms")
print(f"  Average:        {stats['average']:.2f}ms")
print(f"  Median (50th):  {stats['median']:.2f}ms")
print(f"  Std Deviation:  {stats['std_dev']:.2f}ms")
print(f"\nPercentiles:")
print(f"  75th percentile: {stats['p75']:.2f}ms")
print(f"  90th percentile: {stats['p90']:.2f}ms")
print(f"  95th percentile: {stats['p95']:.2f}ms")
print(f"  99th percentile: {stats['p99']:.2f}ms")
print(f"\nVariability Analysis:")
print(f"  Median to 95th gap: {median_to_p95_gap:.2f}ms ({median_to_p95_gap/stats['median']*100:.1f}% increase)")
print(f"  Median to 99th gap: {median_to_p99_gap:.2f}ms ({median_to_p99_gap/stats['median']*100:.1f}% increase)")
print(f"  95th to 99th gap:   {p95_to_p99_gap:.2f}ms")
print(f"{'='*60}")

# Save statistics to file
stats_filename = 'load_test_stats.txt'
with open(stats_filename, 'w') as f:
    f.write("LOAD TEST STATISTICS\n")
    f.write("="*60 + "\n")
    f.write(f"Test URL: {EC2_URL}\n")
    f.write(f"Test Duration: 30 seconds\n")
    f.write(f"Total requests: {stats['total_requests']}\n\n")
    f.write("Response Time Statistics (ms):\n")
    for key, value in stats.items():
        if key != 'total_requests':
            f.write(f"  {key}: {value:.2f}ms\n")
    f.write(f"\nVariability Analysis:\n")
    f.write(f"  Median to 95th gap: {median_to_p95_gap:.2f}ms ({median_to_p95_gap/stats['median']*100:.1f}% increase)\n")
    f.write(f"  Median to 99th gap: {median_to_p99_gap:.2f}ms ({median_to_p99_gap/stats['median']*100:.1f}% increase)\n")
    f.write(f"  95th to 99th gap:   {p95_to_p99_gap:.2f}ms\n")

print(f"\nStatistics saved to: {stats_filename}")

# Save plot to file
plot_filename = 'load_test_results.png'
plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
print(f"Plot saved to: {plot_filename}")
plt.show()
