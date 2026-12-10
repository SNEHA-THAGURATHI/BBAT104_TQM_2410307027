
# Application Flowchart
## Attendance Management System

```mermaid
flowchart TD
    A([Start]) --> B[Launch Application]
    B --> C[Display Dashboard]

    C --> D{Select an Option}

    D -->|Dashboard| E[View Attendance Statistics]
    D -->|Student Management| F[Add, Update, Delete or Search Students]
    D -->|Attendance Management| G[Select Student and Date]
    D -->|Settings| H[Choose Theme or Appearance Mode]

    E --> C
    F --> C
    H --> C

    G --> I[Select Attendance Status]
    I --> J[Save Attendance]
    J --> K{Already Marked?}

    K -->|Yes| L[Display Duplicate Warning]
    K -->|No| M[Save Record Successfully]

    L --> C
    M --> C

    C --> N{Exit Application?}
    N -->|No| D
    N -->|Yes| O([End])
```
