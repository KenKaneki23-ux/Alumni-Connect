# 🎓 Alumni Connect

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.0%2B-green)
![MongoDB](https://img.shields.io/badge/Database-MongoDB-47A248)
![Status](https://img.shields.io/badge/Status-Prototype-orange)

**Alumni Connect** is a centralized platform designed to bridge the gap between university students, alumni, and administrators. It facilitates professional mentorship, job placement, event organization, and network growth within a secure, university-verified ecosystem.

---

## 📑 Table of Contents
- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [System Architecture & Logic](#-system-architecture--logic)
- [Database Schema](#-database-schema)
- [Folder Structure](#-folder-structure)
- [Installation & Setup](#-installation--setup)

---

## 🚀 Project Overview

The application resolves the disconnection between graduated alumni and current students. 
*   **Students** get guidance and job referrals.
*   **Alumni** get a way to give back to their alma mater and recruit fresh talent.
*   **Admins** maintain the integrity of the network through verification protocols.

---

## ✨ Key Features

### 👨‍🎓 Student Module
*   **Dashboard:** View application status (Interviewing/Pending) and upcoming events.
*   **Job Portal:** Apply for jobs/internships posted specifically by Alumni.
*   **Mentorship:** Browse Alumni profiles. *Logic: Connect first -> Message later.*
*   **Profile Strength:** Visual progress bar for profile completion.

### 🧑‍💼 Alumni Module
*   **Mentorship Hub:** Accept or Decline incoming mentorship requests from students.
*   **Job Board:** Post new job openings and track applicant counts.
*   **Event Hosting:** Create professional webinars or reunions.
*   **Network:** Suggested connections based on graduation year.

### 🛡️ Admin Module
*   **Verification Queue:** Review pending Alumni signups (Check proofs like Degree/ID).
*   **User Management:** Edit, Ban, or Delete any user (Student/Alumni/Faculty).
*   **Global Stats:** View total users, active verifications, and platform health.

---

## 🛠 Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, JS | Pure CSS (No Bootstrap) for a custom, lightweight design. |
| **Templating** | Jinja2 | Used for Template Inheritance (Dynamic Navbars/Footers). |
| **Backend** | Python (Flask) | Micro-framework for routing and controller logic. |
| **Database** | MongoDB | NoSQL database for flexible data modeling. |
| **ODM** | MongoEngine | Object-Document Mapper for Python. |
| **Auth** | Flask-Login | Session management and cookie handling. |

---

## 🧠 System Architecture & Logic

This project uses a **Server-Side Rendering (SSR)** approach.

### 1. The Dynamic Navbar Logic
Instead of repeating code, we use a single `base.html` layout. The server determines the user's role during the request and injects the correct navigation bar.

*   **Logic:**
    ```python
    # Pseudo-code in Base Template
    if user.role == 'admin': include 'nav_admin.html'
    elif user.role == 'alumni': include 'nav_alumni.html'
    else: include 'nav_student.html'
    ```

### 2. Role-Based Access Control (RBAC)
We utilize Python decorators to protect routes. Even if a user knows the URL `alumni-connect/verify`, they cannot access it without the `admin` role.

*   `@login_required`: Ensures the user is authenticated.
*   `@admin_required`: Checks if `current_user.role == 'admin'`.
*   `@alumni_required`: Checks if `current_user.role == 'alumni'`.

### 3. The Verification Flow
1.  **Signup:** An Alumni signs up. Their database field `is_verified` is set to `False` by default.
2.  **Restriction:** Unverified Alumni cannot post jobs or appear in the Student search results.
3.  **Action:** The Admin sees this user in the **Verification Queue**.
4.  **Resolution:** Admin clicks "Approve" -> `is_verified` becomes `True` -> Features unlock.

---

## 🗄 Database Schema

We use **MongoDB** to allow flexible profile data (e.g., Alumni have "Company" fields, Students have "Enrollment IDs").

**Core Collections:**

1.  **`Users`**: Stores all roles. Polymorphic structure.
    *   Fields: `email`, `password_hash`, `role`, `is_verified`, `profile_embedded_doc`.
2.  **`Jobs`**:
    *   Fields: `title`, `company`, `posted_by_ref`, `applicants_list_ref`.
3.  **`Events`**:
    *   Fields: `title`, `date`, `host_ref`, `attendees_list`.
4.  **`Connections`**:
    *   Fields: `mentor_id`, `student_id`, `status` (pending/accepted).

---

## 📂 Folder Structure

```text
/alumni_connect
│
├── /app
│   ├── __init__.py          # App Factory & DB Setup
│   ├── models.py            # MongoDB Schemas
│   ├── decorators.py        # Custom Role Checkers
│   │
│   ├── /static              # CSS, Images, JS
│   │   ├── css/style.css    # Global Variables
│   │   ├── css/auth.css     # Login Styling
│   │   └── ...
│   │
│   ├── /templates           # HTML Files
│   │   ├── base.html        # Master Layout
│   │   ├── auth/            # Login/Signup Pages
│   │   ├── dashboards/      # Admin, Student, Alumni Dashboards
│   │   └── modules/         # Events, Jobs, Mentorship Pages
│   │
│   ├── /routes              # Backend Logic
│   │   ├── auth_routes.py
│   │   ├── admin_routes.py
│   │   └── user_routes.py
│
├── config.py                # Environment Config
└── run.py                   # Server Entry Point