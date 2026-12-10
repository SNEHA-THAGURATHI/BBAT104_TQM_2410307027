
import matplotlib.pyplot as plt

# Sample defect data
# Replace these values with actual testing results later.
defects = {
    "Invalid Input": 10,
    "GUI Issues": 8,
    "Search Errors": 5,
    "Database Errors": 4,
    "Application Crashes": 2,
    "Duplicate Records": 1
}

# Sort defects from highest to lowest frequency
sorted_defects = dict(
    sorted(defects.items(), key=lambda item: item[1], reverse=True)
)

categories = list(sorted_defects.keys())
frequencies = list(sorted_defects.values())

# Calculate cumulative percentage
total = sum(frequencies)
cumulative = []
running_total = 0

for frequency in frequencies:
    running_total += frequency
    cumulative.append((running_total / total) * 100)

# Create Pareto chart
fig, ax1 = plt.subplots(figsize=(11, 6))

# Bar chart
ax1.bar(categories, frequencies)
ax1.set_xlabel("Defect Categories")
ax1.set_ylabel("Frequency")
ax1.set_title("Pareto Chart - Attendance Management System")
plt.xticks(rotation=25, ha="right")

# Cumulative percentage line
ax2 = ax1.twinx()
ax2.plot(
    categories,
    cumulative,
    marker="o",
    linestyle="-"
)
ax2.set_ylabel("Cumulative Percentage")
ax2.set_ylim(0, 110)

# 80% reference line
ax2.axhline(y=80, linestyle="--")

plt.tight_layout()

# Save chart
plt.savefig("pareto_chart.png", dpi=300)

print("Pareto Chart created successfully!")
print("Chart saved as pareto_chart.png")

plt.show()
