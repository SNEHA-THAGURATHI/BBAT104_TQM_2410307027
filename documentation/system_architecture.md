
# System Architecture Diagram
## Attendance Management System

### Architecture Flowchart

```mermaid
flowchart TD
    A[User] --> B[CustomTkinter GUI]

    B --> C[Dashboard]
    B --> D[Student Management]
    B --> E[Attendance Management]
    B --> F[Settings]

    C --> G[Database Operations]
    D --> G
    E --> G

    F --> H[Theme Manager]
    H --> B

    G --> I[(SQLite Database)]

    I --> J[Students Table]
    I --> K[Attendance Table]

    L[Quality Analysis Tools] --> M[Pareto Chart]
