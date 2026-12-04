# 🏥 MediTrack Bangladesh (মেডিট্র্যাক বাংলাদেশ)
### A Web-Based Medication and Treatment Tracking System for Bangladeshi Patients and Caregivers
**দ্বৈত ভাষা সমর্থন (বাংলা ও ইংরেজি) | Bilingual Support (Bengali & English)**

---

## 🇧🇩 Bangladeshi Context Highlights (বাংলাদেশের প্রেক্ষাপট)

MediTrack is specially tailored for the unique healthcare ecosystem and prescription practices in Bangladesh:

1. **🌐 Bilingual Support (বাংলা ও ইংরেজি):**
   - Instant language switcher in the navigation bar (`🌐 BN / ENG`).
   - Seamlessly translates navigation menus, dashboard statistics, slot schedules, doctor search fields, and buttons between Bengali and English.
2. **💊 Localized Prescription Dosage Habits:**
   - Supports standard Bangladeshi prescription notations: **$1+0+1$** (সকালে ১টি ও রাতে ১টি), **$1+1+1$**, **$1+0+0$**, **$0+1+0$**, **$0+0+1$**, **$1+0+0+1$**, এবং **SOS** (*প্রয়োজনে*).
   - Food relation tracking: *খাওয়ার পরে (After Meal)*, *খাওয়ার ২০ মিনিট আগে (Before Meal)*, *খালি পেটে (Empty Stomach)*, এবং *রাতে শোবার আগে (At Bedtime)*.
3. **🌙 Ramadan Fasting Schedule Mode (রমজান মোড):**
   - One-click toggle adapts daily medication schedules between *Sehri* and *Iftar* hours with a safety notice for chronic disease patients.
4. **🏢 Pre-Seeded Bangladeshi Pharmaceutical Catalog:**
   - Over 16+ popular Bangladeshi brand medicines (Square, Beximco, Incepta, Renata, Healthcare, etc.) including **Napa Extra**, **Seclo 20**, **Sergel 20**, **Monas 10**, **Bizoran 5/20**, **Gluconor 500**, **Maxpro**, and **Alatrol 10** with live search autocomplete.
5. **👨‍⚕️ Private Evening Chamber & Serial Booking Directory:**
   - Tailored to the dual-practice healthcare model in Bangladesh (hospital faculty post + evening private diagnostic chambers like Popular, Ibn Sina, Labaid, Square, Chevron).
   - Tracks doctor qualifications (MBBS, FCPS, MD), BMDC registration numbers, chamber room numbers, visiting hours, and serial booking hotlines.
6. **👨‍👩‍👧 Caregiver & Family Member Profiles:**
   - Designed for adult working children managing chronic medications (Hypertension, Type-2 Diabetes) for aging parents (*বাবা, মা*).
7. **📁 Digital Prescription File Vault (প্রেসক্রিপশন ফাইল সংরক্ষণাগার):**
   - Keeps physical prescription slips and lab test reports safe from being lost, damaged, or misplaced. Includes a one-click printable summary to take directly to doctor consultations.
8. **🔔 Pleasant Medical Alert Chime:**
   - Synthesized using the modern Web Audio API for interactive audio feedback when doses are confirmed.

---

## 🚀 Quick Start (কীভাবে চালাবেন)

### 1. Prerequisites
- Python 3.10+ installed on your computer.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
python run.py
```
Or with uvicorn:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Access the Platform
- **Web Application:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🔑 Demo Login Credentials (টেস্ট করার জন্য ইউজার তথ্য)

The system automatically initializes and seeds demo data on first startup:

| Account Type | Email | Password | Role / Purpose |
| :--- | :--- | :--- | :--- |
| **General User / Caregiver** | `demo@meditrack.bd` | `password123` | Pre-configured with 3 profiles: Self (Ariful Islam), Father (Abdul Karim - Diabetes/Hypertension), Mother (Sufia Begum) |
| **System Administrator** | `admin@meditrack.bd` | `admin123` | System stats, manage pharmaceutical catalog, add specialist doctors |

*(Quick demo buttons are also embedded on the login page for one-click testing).*

---

## 🛠️ Technology Stack (প্রযুক্তি কাঠামো)

- **Backend:** FastAPI (Python 3.13), Uvicorn ASGI server
- **Database:** SQLite with SQLAlchemy ORM (auto-migrated and pre-seeded)
- **Authentication:** JWT (JSON Web Tokens) with secure HTTP-only cookies and bcrypt hashing
- **Frontend:** Jinja2 Templates, Tailwind CSS CDN, Custom Responsive Healthcare Theme
- **Data Visualization:** Chart.js for 7-day adherence trend analytics
- **Audio & UI Feedback:** Web Audio API medical chime, SweetAlert / Custom toast notifications
- **Language Support:** Client-side bilingual translation engine (বাংলা & English)

---

## 📂 Project Structure

```
MediCare/
├── app/
│   ├── config.py              # Configuration & constants
│   ├── database.py            # SQLAlchemy database engine & session
│   ├── models.py              # Database models (User, Family, Meds, DoseLog, Doctor, Chamber)
│   ├── schemas.py             # Pydantic validation schemas
│   ├── auth.py                # Password hashing (bcrypt) & JWT token handlers
│   ├── seed_data.py           # Authentic Bangladeshi seed data (pharma, doctors, demo user)
│   ├── main.py                # FastAPI app & page route controllers
│   ├── routers/
│   │   ├── auth.py            # Login, registration, token verification
│   │   ├── family.py          # Caregiver family member management
│   │   ├── medications.py     # Medicine scheduling & catalog search
│   │   ├── tracking.py        # Dose logs, timeline, adherence calculation
│   │   ├── doctors.py         # Bangladeshi doctor & chamber directory
│   │   ├── appointments.py    # Chamber serials & appointment tracker
│   │   ├── prescriptions.py   # Digital prescription upload & storage
│   │   └── admin.py           # Admin portal & system analytics
│   ├── static/
│   │   ├── css/custom.css     # Bengali typography & healthcare design styling
│   │   ├── js/app.js          # Bilingual translation engine, audio chime, profile persistence
│   │   └── images/            # Mock prescription slips & placeholders
│   └── templates/
│       ├── base.html          # Base layout with bilingual switcher & responsive navbar
│       ├── index.html         # Landing hero & features showcase
│       ├── login.html         # Login with one-click demo credentials
│       ├── register.html      # User registration form
│       ├── dashboard.html     # Real-time timeline, 1+0+1 tracking, serial alert, Chart.js
│       ├── medications.html   # Medicine management with live autocomplete
│       ├── doctors.html       # Chamber directory with division/area/specialty filters
│       ├── appointments.html  # Serial number & consultation tracker
│       ├── prescriptions.html # Digital prescription vault with preview & print summary
│       ├── family.html        # Family dependent profiles (Self, Baba, Ma)
│       └── admin.html         # Admin dashboard with statistics & catalog controls
├── uploads/                   # Uploaded user prescription images
├── test_endpoints.py          # Automated test suite for all routes & templates
├── run.py                     # Entry point to launch the web server
├── requirements.txt           # Project dependencies
├── API_DOCUMENTATION.md       # Full REST API reference
└── README.md                  # Project documentation
```

---

## 📚 API Documentation

Full endpoint documentation (authentication, request/response schemas, query parameters, and status codes) is available in [API_DOCUMENTATION.md](./API_DOCUMENTATION.md).

When the server is running, interactive docs are also served at:
- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`
