
# FMEA Analysis
## Attendance Management System

### 1. Objective
To identify possible failures in the Attendance Management System
and take preventive actions to improve software quality.

### 2. RPN Formula
RPN = Severity x Occurrence x Detection

Severity (S): Seriousness of failure.
Occurrence (O): Frequency of failure.
Detection (D): Difficulty of detecting failure.

Each factor is rated from 1 to 10.

### 3. FMEA Table

| Failure Mode | S | O | D | RPN |
|---|---:|---:|---:|---:|
| Accidental data loss | 9 | 3 | 8 | 216 |
| Accidental student deletion | 8 | 3 | 7 | 168 |
| Incorrect attendance status | 8 | 4 | 5 | 160 |
| Application crashes while saving | 8 | 3 | 6 | 144 |
| Search gives incorrect results | 5 | 4 | 5 | 100 |
| Invalid student information | 6 | 4 | 3 | 72 |
| Duplicate attendance entry | 7 | 4 | 2 | 56 |

### 4. Recommended Actions

1. Implement regular database backups.
2. Add confirmation before deleting records.
3. Validate attendance status.
4. Add exception handling.
5. Test all search filters.
6. Validate student information.
7. Prevent duplicate attendance entries using database constraints.

### 5. Conclusion
FMEA helps identify possible failures before they affect
the system. Preventive actions improve reliability,
accuracy and overall software quality.
