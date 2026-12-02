# ER diagram (paste into https://mermaid.live to export an image for the report)

```mermaid
erDiagram
    USER ||--o{ TREK : "manages (staff)"
    USER ||--o{ BOOKING : "makes"
    TREK ||--o{ BOOKING : "has"
    USER {
        int id PK
        string name
        string email UK
        string phone
        string password_hash
        string role "admin|staff|user"
        string status "Active|Inactive|Blacklisted"
    }
    TREK {
        int id PK
        string name
        string location
        string difficulty
        int duration
        int slots
        int available_slots
        string status "Pending|Approved|Open|Closed|Completed"
        date start_date
        date end_date
        int staff_id FK
    }
    BOOKING {
        int id PK
        int user_id FK
        int trek_id FK
        date date
        string status "Booked|Cancelled|Completed"
    }
```
Relationships: one staff User manages many Treks; one User has many Bookings; one Trek has many Bookings.
