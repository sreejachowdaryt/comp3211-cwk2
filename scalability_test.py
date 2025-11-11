import requests, time, matplotlib.pyplot as plt
import numpy as np

BASE_URL = "https://cwk2-sreeja-fyf7egb2aacrbxae.swedencentral-01.azurewebsites.net/api/simulated_data_task_1"

sensor_counts = [5, 10, 20, 40, 80, 160]
avg_times = []

for n in sensor_counts:
    times = []
    for i in range(3):  # repeat 3 times per configuration
        url = f"{BASE_URL}?num_sensors={n}"
        start = time.time()
        r = requests.get(url)
        end = time.time()
        if r.status_code == 200:
            times.append(end - start)
    avg_time = np.mean(times)
    avg_times.append(avg_time)
    print(f"{n} sensors: average time {avg_time:.2f}s over 3 runs")

plt.plot(sensor_counts, avg_times, marker='o')
plt.title("Azure Function Scalability Test (Averaged over 3 runs)")
plt.xlabel("Number of Sensors")
plt.ylabel("Average Execution Time (seconds)")
plt.grid(True)
plt.show()
