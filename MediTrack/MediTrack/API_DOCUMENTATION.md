# MediTrack Bangladesh — API Documentation

REST API reference for **MediTrack Bangladesh**, built with **FastAPI**, **SQLAlchemy**, and **Pydantic**.

## Interactive API Docs

When the server is running (locally at `http://127.0.0.1:8000` or on Render):
- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`
- **OpenAPI JSON:** `/openapi.json`

---

## Authentication & Authorization

Protected endpoints require a valid JWT (`HS256`, 7-day expiry) supplied via either:
1. **HTTP-only cookie:** `access_token=Bearer <jwt>` (set automatically by `/api/auth/login` and `/api/auth/register`), or
2. **Header:** `Authorization: Bearer <jwt>`

Admin endpoints additionally require `role == "admin"`.

| Status | Meaning |
| :--- | :--- |
| `200` | Request succeeded |
| `302` | Browser redirect (e.g. `GET /api/auth/logout` → `/login`) |
| `400` | Validation or business rule error (e.g. duplicate email, unsupported file type, deleting last profile) |
| `401` | Missing or invalid JWT authentication |
| `403` | Authenticated user is not an admin |
| `404` | Resource not found or not owned by user |
| `413` | Uploaded file exceeds 10 MB limit |
| `422` | Request schema / parameter validation error |

---

## 1. Health

### `GET /api/health`
Public health check endpoint.
- **Auth:** None
- **Response (`200`):**
  ```json
  {
    "status": "ok",
    "service": "MediTrack Bangladesh",
    "date_bd": "2026-12-04"
  }
  ```

---

## 2. Authentication (`/api/auth`)

### `POST /api/auth/register`
Create a new user account, automatically create a default `Self` family member profile, and set the `access_token` cookie.
- **Auth:** None
- **Body (`application/json`):**
  ```json
  {
    "name": "Ariful Islam",
    "email": "ariful@example.com",
    "phone": "01711000000",
    "password": "password123"
  }
  ```
- **Response (`200`):** `UserResponse` (`id`, `name`, `email`, `phone`, `role`, `created_at`).

### `POST /api/auth/login`
Authenticate with email and password, set the `access_token` cookie, and return a bearer token.
- **Auth:** None
- **Body (`application/json`):**
  ```json
  {
    "email": "demo@meditrack.bd",
    "password": "password123"
  }
  ```
- **Response (`200`):**
  ```json
  {
    "status": "success",
    "access_token": "<jwt>",
    "token_type": "bearer",
    "user": { "id": 1, "name": "Ariful Islam", "email": "demo@meditrack.bd", "role": "user" }
  }
  ```

### `GET /api/auth/logout`
Clear the `access_token` cookie (`path="/"`, `httponly=True`, `samesite="lax"`) and redirect (`302`) to `/login` with `Cache-Control: no-store`.
- **Auth:** None

### `POST /api/auth/logout`
Clear the `access_token` cookie and return JSON confirmation for API clients.
- **Auth:** None
- **Response (`200`):** `{"status": "success", "message": "Successfully logged out."}`

### `GET /api/auth/me`
Return the currently authenticated user's profile (`UserResponse`).
- **Auth:** User

### `PUT /api/auth/me`
Update the authenticated user's `name`, `phone`, or password.
- **Auth:** User
- **Body (`application/json`, all fields optional):**
  ```json
  {
    "name": "Ariful Islam",
    "phone": "01711000000",
    "current_password": "password123",
    "new_password": "newpassword456"
  }
  ```
  *(Changing `new_password` (min 6 chars) requires a valid `current_password`.)*
- **Response (`200`):** Updated `UserResponse`.

---

## 3. Family Profiles (`/api/family`)

### `GET /api/family`
List all family member profiles owned by the authenticated user.
- **Auth:** User
- **Response (`200`):** `List[FamilyMemberResponse]`

### `POST /api/family`
Create a new dependent/family member profile.
- **Auth:** User
- **Body (`application/json`):**
  ```json
  {
    "name": "Abdul Karim (Father)",
    "relationship": "Father",
    "age": 64,
    "gender": "Male",
    "blood_group": "B+",
    "chronic_conditions": "Type-2 Diabetes, Hypertension",
    "allergies": "Penicillin",
    "emergency_contact": "01711223344"
  }
  ```
- **Response (`200`):** `FamilyMemberResponse`

### `GET /api/family/{member_id}`
Fetch a single family member profile owned by the user.
- **Auth:** User
- **Response (`200`):** `FamilyMemberResponse`

### `PUT /api/family/{member_id}`
Update a family member profile (same schema as `POST /api/family`).
- **Auth:** User
- **Response (`200`):** `FamilyMemberResponse`

### `DELETE /api/family/{member_id}`
Delete a family member profile and cascade-delete their medications, dose logs, appointments, and prescriptions. Rejects deleting the user's only remaining profile (`400`).
- **Auth:** User
- **Response (`200`):** `{"status": "success", "message": "Profile removed successfully."}`

---

## 4. Medications (`/api/medications`)

### `GET /api/medications/catalog/search`
Search the Bangladeshi pharmaceutical catalog by brand name, generic name, or manufacturer (max 10 results).
- **Auth:** None
- **Query Params:** `q` (required, min length 1)
- **Response (`200`):** List of catalog medicine objects (`id`, `brand_name`, `generic_name`, `dosage_form`, `strength`, `manufacturer`, `therapeutic_category`).

### `GET /api/medications`
List medications for the authenticated user.
- **Auth:** User
- **Query Params:** `member_id` (optional `int`), `is_active` (optional `bool`)
- **Response (`200`):** `List[MedicationResponse]`

### `POST /api/medications`
Add a medication schedule for a family member.
- **Auth:** User
- **Body (`application/json`):**
  ```json
  {
    "member_id": 1,
    "brand_name": "Napa Extra",
    "generic_name": "Paracetamol + Caffeine",
    "dosage_form": "Tablet",
    "strength": "500mg",
    "schedule_pattern": "1+0+1",
    "meal_timing": "খাওয়ার পরে (After Meal)",
    "morning_time": "08:00",
    "afternoon_time": "14:00",
    "night_time": "21:30",
    "bedtime_time": "23:00",
    "start_date": "2026-12-04",
    "end_date": null,
    "is_chronic": false,
    "doctor_name": "Prof. Dr. M. A. Hasan",
    "instructions": "Take with water"
  }
  ```
- **Supported `schedule_pattern` values:** `1+0+1`, `1+1+1`, `1+0+0`, `0+1+0`, `0+0+1`, `1+0+0+1`, `SOS`.
- **Response (`200`):** `MedicationResponse`

### `GET /api/medications/{med_id}`
Fetch a single medication owned by the user.
- **Auth:** User
- **Response (`200`):** `MedicationResponse`

### `PUT /api/medications/{med_id}`
Partially or fully update a medication (`MedicationUpdate`, all fields optional including `is_active`).
- **Auth:** User
- **Response (`200`):** `MedicationResponse`

### `PUT /api/medications/{med_id}/toggle-status`
Toggle `is_active` between `true` and `false`.
- **Auth:** User
- **Response (`200`):** `{"status": "success", "is_active": true}`

### `DELETE /api/medications/{med_id}`
Delete a medication and its associated dose logs.
- **Auth:** User
- **Response (`200`):** `{"status": "success", "message": "Medication removed successfully."}`

---

## 5. Tracking & Adherence (`/api/tracking`)

### `GET /api/tracking/timeline`
Return the daily medication schedule grouped by slot (`morning`, `afternoon`, `night`, `bedtime`, `as_needed`) and summary adherence stats for a given date (defaults to today in Bangladesh Standard Time `Asia/Dhaka`).
- **Auth:** User
- **Query Params:** `member_id` (optional `int`), `target_date` (optional `YYYY-MM-DD`)
- **Response (`200`):** `{ "date": "2026-12-04", "member_id": 1, "timeline": { ... }, "summary": { "total": 4, "taken": 2, "missed": 0, "pending": 2, "adherence_rate": 50.0 } }`

### `POST /api/tracking/log`
Create or update a dose log entry (`taken`, `missed`, `skipped`, `pending`) for a specific medication, date, and slot (`morning`, `afternoon`, `night`, `bedtime`, `as_needed`). Validates that `member_id` matches the medication's `member_id`.
- **Auth:** User
- **Body (`application/json`):**
  ```json
  {
    "medication_id": 1,
    "member_id": 1,
    "dose_date": "2026-12-04",
    "slot": "morning",
    "status": "taken",
    "notes": "Taken after breakfast"
  }
  ```
- **Response (`200`):** `{"status": "success", "log_id": 10, "dose_status": "taken"}`

### `GET /api/tracking/adherence`
Compute adherence percentage and daily taken/missed breakdown over a rolling window (`days` between `3` and `90`, default `7`).
- **Auth:** User
- **Query Params:** `member_id` (optional `int`), `days` (optional `int`, `3..90`)
- **Response (`200`):** `{ "period_days": 7, "adherence_percentage": 85.0, "total_taken": 17, "total_missed": 3, "daily_breakdown": [...] }`

### `GET /api/tracking/logs`
Query dose log history (up to 200 most recent records).
- **Auth:** User
- **Query Params:** `member_id`, `medication_id`, `start_date`, `end_date` (all optional)
- **Response (`200`):** List of dose log objects (`id`, `medication_id`, `member_id`, `dose_date`, `slot`, `status`, `taken_at`, `notes`).

### `DELETE /api/tracking/log/{log_id}`
Delete/undo a dose log entry owned by the user.
- **Auth:** User
- **Response (`200`):** `{"status": "success", "message": "Dose log removed."}`

---

## 6. Doctor Directory (`/api/doctors`)

### `GET /api/doctors`
Search and filter specialist doctors and evening chambers.
- **Auth:** None
- **Query Params:** `specialty`, `division`, `area`, `q` (all optional strings; `"All"` disables filter)
- **Response (`200`):** `List[DoctorResponse]`

### `GET /api/doctors/filters`
Return distinct `specialties`, `divisions`, and `areas` available in the directory.
- **Auth:** None
- **Response (`200`):** `{ "specialties": [...], "divisions": [...], "areas": [...] }`

### `GET /api/doctors/{doc_id}`
Fetch a single doctor profile by ID.
- **Auth:** None
- **Response (`200`):** `DoctorResponse`

---

## 7. Appointments & Chambers (`/api/appointments`)

### `GET /api/appointments`
List appointments for the authenticated user, ordered by `appointment_date` ascending.
- **Auth:** User
- **Query Params:** `member_id` (optional `int`), `status` (optional: `Upcoming`, `Completed`, `Cancelled`, `All`)
- **Response (`200`):** `List[AppointmentResponse]`

### `POST /api/appointments`
Book/save a chamber appointment & serial number.
- **Auth:** User
- **Body (`application/json`):**
  ```json
  {
    "member_id": 1,
    "doctor_id": 2,
    "doctor_name": "Prof. Dr. M. A. Hasan",
    "specialty": "Medicine",
    "chamber_name": "Popular Diagnostic Centre (Dhanmondi)",
    "chamber_address": "House 16, Road 2, Dhanmondi",
    "appointment_date": "2026-12-10",
    "appointment_time": "06:30 PM",
    "serial_number": "Serial #14",
    "serial_contact": "09613-787801",
    "doctor_advice": "Bring fasting blood sugar report",
    "follow_up_date": "2027-01-10"
  }
  ```
- **Response (`200`):** `AppointmentResponse`

### `GET /api/appointments/{apt_id}`
Fetch a single appointment owned by the user.
- **Auth:** User
- **Response (`200`):** `AppointmentResponse`

### `PUT /api/appointments/{apt_id}`
Update any appointment field (`AppointmentUpdate`, including `status`, `serial_number`, `doctor_advice`, `follow_up_date`).
- **Auth:** User
- **Response (`200`):** `AppointmentResponse`

### `PUT /api/appointments/{apt_id}/status`
Update only the appointment status.
- **Auth:** User
- **Query Param:** `status` (`Upcoming`, `Completed`, or `Cancelled`)
- **Response (`200`):** `{"status": "success", "new_status": "Completed"}`

### `DELETE /api/appointments/{apt_id}`
Delete an appointment.
- **Auth:** User
- **Response (`200`):** `{"status": "success", "message": "Appointment deleted."}`

---

## 8. Prescription Vault (`/api/prescriptions`)

### `GET /api/prescriptions`
List uploaded prescriptions and lab reports for the authenticated user.
- **Auth:** User
- **Query Param:** `member_id` (optional `int`)
- **Response (`200`):** List of prescription document objects (`id`, `title`, `doctor_name`, `hospital_clinic`, `document_date`, `file_path`, `file_type`, `diagnosis_summary`, `member_id`).

### `POST /api/prescriptions` & `POST /api/prescriptions/upload`
Upload a prescription image or PDF (`multipart/form-data`).
- **Auth:** User
- **Form Fields:**
  - `member_id` (required `int`)
  - `title` (required `str`, non-empty)
  - `doctor_name` (optional `str`)
  - `hospital_clinic` (optional `str`)
  - `document_date` (optional `YYYY-MM-DD`, defaults to today in Bangladesh time)
  - `diagnosis_summary` (optional `str`)
  - `file` (optional file; allowed extensions: `.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf`; max size: `10 MB`; omits to placeholder image if not supplied)
- **Response (`200`):** `{"status": "success", "id": 1, "title": "..."}`

### `GET /api/prescriptions/{doc_id}`
Fetch metadata for a single prescription document.
- **Auth:** User
- **Response (`200`):** Prescription document object.

### `PUT /api/prescriptions/{doc_id}`
Update prescription metadata (`title`, `doctor_name`, `hospital_clinic`, `document_date`, `diagnosis_summary`).
- **Auth:** User
- **Response (`200`):** Updated prescription document object.

### `DELETE /api/prescriptions/{doc_id}`
Delete a prescription record and remove its uploaded file from `uploads/` if present.
- **Auth:** User
- **Response (`200`):** `{"status": "success", "message": "Document deleted."}`

---

## 9. Admin Portal (`/api/admin`)

All `/api/admin/*` endpoints require an authenticated user with `role == "admin"`.

### `GET /api/admin/stats`
Return system-wide counts (`total_users`, `total_medications`, `active_medications`, `total_doses_logged`, `total_catalog_medicines`, `total_doctors`).

### `GET /api/admin/medicines`
List all medicines in `MedicineCatalog` sorted by `brand_name`.

### `POST /api/admin/medicines`
Add a medicine to `MedicineCatalog` (`brand_name`, `generic_name`, optional `dosage_form`, `strength`, `manufacturer`, `therapeutic_category`).

### `PUT /api/admin/medicines/{med_id}`
Update a catalog medicine (all fields optional).

### `DELETE /api/admin/medicines/{med_id}`
Delete a medicine from `MedicineCatalog`.

### `POST /api/admin/doctors`
Add a doctor and chamber entry to `Doctor`.

### `PUT /api/admin/doctors/{doc_id}`
Update a doctor directory entry (all fields optional).

### `DELETE /api/admin/doctors/{doc_id}`
Remove a doctor from the directory.

### `GET /api/admin/users`
List all registered users (`id`, `name`, `email`, `phone`, `role`, `created_at`).

### `PUT /api/admin/users/{user_id}/role`
Change a user's role (`{"role": "user" | "admin"}`). Prevents an admin from demoting themselves (`400`).

### `DELETE /api/admin/users/{user_id}`
Delete a user account. Prevents an admin from deleting themselves (`400`).
