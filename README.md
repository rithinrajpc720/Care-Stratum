# 🏥 CareStratum

**Advanced hospital management platform — secure, comprehensive, AI-powered.**

CareStratum is a full-stack Django web application that integrates multi-department patient workflows, electronic health records (EHR), digital prescriptions, and automated billing into a single centralised clinical platform.

Built for IGNOU BCA Final Year Project.

---

## ✨ Features

- **Role-based portals:** Admin, Doctor, and Patient — each with a tailored dashboard and full CRUD workflows.
- **Doctor approval pipeline:** Doctors register → admin reviews → approve/reject with email notification.
- **Appointment lifecycle:** patient books → scheduled → in-consultation → completed (forward only). Cancelled slots are freed automatically.
- **EHR & Digital Prescriptions:** Structured records linked to completed appointments. Print-ready A4 layouts.
- **Automated Billing & Payments:** Bills are auto-generated when a doctor marks an appointment "completed". Patients pay through a simulated gateway and receive receipts.
- **Reviews & Ratings:** One review per completed appointment. Doctor's average rating updates in real time via Django signals.
- **Complaints & Feedback:** Patients submit complaints (admin replies); emoji-based feedback for satisfaction tracking.
- **AI Health Assistant:** Gemini-1.5-Flash chatbot scoped to the platform — explains medical terminology in simple words and guides users through features. Never diagnoses.
- **Password Reset Flow:** Email + OTP verification + new password (10-minute expiry).
- **Dark / Light Mode:** Toggle in navbar, persists across sessions, all charts and tables update.
- **Print Styles:** Clean A4 print layouts for EHR, prescriptions, and receipts.

---

## 🧰 Tech Stack

| Layer       | Technology                                      |
|-------------|-------------------------------------------------|
| Backend     | Python 3.11+, Django 4.2+, SQLite3              |
| Frontend    | HTML5, CSS3, JavaScript ES6+                    |
| UI Toolkit  | Bootstrap 5, Bootstrap Icons                    |
| Charts      | Chart.js                                        |
| Calendar    | FullCalendar.js                                 |
| Tables      | DataTables                                      |
| Animations  | GSAP, AOS, NProgress                            |
| Fonts       | Plus Jakarta Sans + Inter (Google Fonts)        |
| AI          | Google Gemini API (`google-generativeai`)       |
| Auth        | Custom session-based, role-aware                |

No Django REST Framework — pure Django views, forms, and templates.

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone https://github.com/<your-username>/Care-Stratum.git
cd Care-Stratum
python -m venv venv
source venv/bin/activate            # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# edit .env to add your GEMINI_API_KEY (optional — chatbot runs in demo mode otherwise)
```

### 3. Migrate & seed

```bash
python manage.py migrate
python manage.py loaddata fixtures/initial_data.json   # 8 departments
python manage.py seed_demo                              # creates demo users + sample workflow
```

### 4. Run

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** — you're live.

---

## 🔐 Default Credentials

| Role     | Username   | Password    | Notes                         |
|----------|------------|-------------|-------------------------------|
| Admin    | `admin`    | `admin123`  |                               |
| Doctor   | `drvikram` | `doctor123` | Pre-approved Cardiologist     |
| Doctor   | `drmeera`  | `doctor123` | **Pending** — test approvals  |
| Patient  | `anjali`   | `patient123`| Has past completed appointment|
| Patient  | `rahul`    | `patient123`| Has scheduled appointment     |

---

## 🤖 Gemini API Setup (optional but recommended)

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey) and create a free API key.
2. Open `.env` and set:
   ```
   GEMINI_API_KEY=your-key-here
   ```
3. Restart the server. The AI Assistant page will now use Gemini.

If `GEMINI_API_KEY` is empty, the chatbot still loads — it returns a demo notice instead of an AI reply.

---

## 📧 Email (for password reset OTPs)

By default, OTP emails are printed to the console (`EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`). To send real emails via Gmail SMTP:

1. Enable 2-step verification on your Google account.
2. Generate an [App Password](https://myaccount.google.com/apppasswords).
3. Edit `.env`:
   ```
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST_USER=you@gmail.com
   EMAIL_HOST_PASSWORD=your-16-char-app-password
   ```

---

## 📁 Project Structure

```
carestratum/                     # Django project (settings, root URLs)
accounts/                        # Login, OTP, decorators, auth views
admin_panel/                     # Admin views & department CRUD
doctors/                         # Doctor profile, schedule, EHR, Rx, billing
patients/                        # Patient dashboard, find doctors, payments
appointments/                    # Schedule + Appointment models
ehr/                             # Electronic Health Records
prescriptions/                   # Prescription + drugs
billing/                         # Bill + items
payments/                        # Payment ledger
reviews/                         # Reviews + signal-driven rating
complaints/                      # Patient complaints + admin reply
feedback/                        # Patient feedback + emoji rating
chatbot/                         # Gemini AI integration
templates/                       # All 38 HTML pages
static/css/style.css             # Complete clinical design system
static/js/main.js                # Toasts, theme, OTP, password strength, etc.
fixtures/initial_data.json       # 8 departments
```

---

## 📃 License

This project is built as a final-year academic project for the IGNOU BCA programme.
