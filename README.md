# Knowledge Factory

Controlled-access internship management platform.

- **Backend:** Python FastAPI + SQLAlchemy + PostgreSQL
- **Frontend:** React (Vite) + Tailwind CSS
- **Auth:** JWT, bcrypt, no public signup
- **Roles:** Admin, Technical Lead, Intern (RBAC enforced server- and client-side)

---

## How user creation works (no signup, by design)

```
seed script ──► Admin (the only seeded account)
                  │
                  ▼  creates
                Technical Lead ──► receives activation email
                  │                sets password on first login
                  ▼  creates (single or CSV bulk)
                Interns (status=INACTIVE)
                  │
                  ▼  TL activates (single/bulk)
                Interns (status=PENDING_PASSWORD)
                  │
                  ▼  email link → set password
                Interns (status=ACTIVE)
```

There is **no `/signup` endpoint anywhere**. Login validates: email exists → status is ACTIVE → bcrypt password matches.

---

## Project layout

```
knowledge-factory/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI app + route registration
│   │   ├── core/
│   │   │   ├── config.py                # Settings (env)
│   │   │   ├── security.py              # JWT + bcrypt + password rules
│   │   │   └── deps.py                  # require_admin / require_tl / require_intern
│   │   ├── db/session.py                # SQLAlchemy engine + session
│   │   ├── models/models.py             # All ORM tables
│   │   ├── schemas/schemas.py           # Pydantic request/response models
│   │   ├── services/
│   │   │   ├── notifier.py              # Email service (logs in dev)
│   │   │   └── scoring.py               # Weekly + placement score formulas
│   │   └── api/
│   │       ├── auth.py                  # login / logout / set-password / forgot
│   │       ├── users.py                 # TL/Intern creation, CSV upload, activate
│   │       ├── batches.py               # batches + assign-tl
│   │       ├── plans.py                 # weekly plans + tasks
│   │       ├── intern_flow.py           # submissions, attendance, evaluations
│   │       └── dashboards.py            # admin/tl/intern/placement
│   ├── scripts/seed_admin.py            # bootstrap the single admin
│   ├── schema.sql                       # reference schema
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.jsx, App.jsx, index.css
│   │   ├── lib/api.js                   # Axios + JWT interceptor
│   │   ├── hooks/AuthContext.jsx        # auth state + login/logout
│   │   ├── components/ProtectedRoute.jsx
│   │   ├── layouts/AppLayout.jsx        # role-aware sidebar
│   │   └── pages/
│   │       ├── LoginPage.jsx
│   │       ├── SetPasswordPage.jsx      # used for both activation & reset
│   │       ├── ForgotPasswordPage.jsx
│   │       ├── admin/                   # AdminDashboard, TLManagement,
│   │       │                            # BatchManagement, WeeklyPlans, PlacementReport
│   │       ├── tl/                      # TLDashboard, InternManagement,
│   │       │                            # SubmissionsView, EvaluationsPage
│   │       └── intern/                  # InternDashboard, MyUpdates, MyScores
│   ├── package.json, vite.config.js, tailwind.config.js, postcss.config.js, index.html
└── sample_interns.csv
```

---

## Setup — Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# edit .env:
#   DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/knowledge_factory
#   JWT_SECRET=<long random string>
#   ADMIN_EMAIL / ADMIN_PASSWORD for the first admin

# Create the database
createdb knowledge_factory       # or: psql -c "CREATE DATABASE knowledge_factory;"

# Bootstrap: tables auto-create on first run, then seed the admin
python -m scripts.seed_admin

# Run the API
uvicorn app.main:app --reload
```

API runs on **http://localhost:8000**, interactive docs at **/docs**.

---

## Setup — Frontend

```bash
cd frontend
npm install
npm run dev
```

App runs on **http://localhost:5173** and proxies `/api` to the backend automatically.

---

## End-to-end smoke test

1. **Seed admin** — `python -m scripts.seed_admin`
2. **Log in as admin** at `/login` (use `ADMIN_EMAIL` / `ADMIN_PASSWORD` from `.env`).
3. **Create a TL** — Sidebar → *Technical Leads* → *+ New TL*. The activation URL is logged to the backend console.
4. **Activate the TL** — copy the `set-password?token=…` URL from the backend log into your browser, set a password, log in.
5. **As Admin: create a batch** and assign the new TL.
6. **As Admin: create a weekly plan** matching the batch's tech stack.
7. **As TL: bulk upload interns** via CSV (use `sample_interns.csv` — replace `batch_id` with a real one shown on the upload page). Then select rows → *Activate selected*. Activation links go to the backend log.
8. **As Intern: set password, log in.** Login auto-marks attendance for today. Submit a daily update.
9. **As TL: submit a weekly evaluation** for the intern. The total score = TL score (0–4) + auto-computed update component (0–0.5) + auto-computed attendance component (0–0.5).
10. **As Admin: open Placement** to see the weighted final score (50/20/15/15) and READY / BORDERLINE / NOT_READY classification.

---

## Authentication contract

| Endpoint                          | Method | Auth        | Notes                                                    |
| --------------------------------- | ------ | ----------- | -------------------------------------------------------- |
| `/api/auth/login`                 | POST   | public      | Returns JWT + user. Marks attendance on success.         |
| `/api/auth/logout`                | POST   | bearer      | Stateless — client drops the token.                      |
| `/api/auth/me`                    | GET    | bearer      | Current user info.                                       |
| `/api/auth/set-password`          | POST   | token-in-body | Used for both activation and reset.                    |
| `/api/auth/forgot-password`       | POST   | public      | Always returns OK (no enumeration).                      |
| `/api/users/tl`                   | POST   | ADMIN       | Creates TL with PENDING_PASSWORD status, sends link.     |
| `/api/users/intern`               | POST   | TL          | Single intern, INACTIVE status, must be activated.       |
| `/api/users/interns/csv`          | POST   | TL          | Bulk CSV upload. TL can only target their own batches.   |
| `/api/users/activate`             | POST   | ADMIN/TL    | Triggers PENDING_PASSWORD + sends activation link.       |
| `/api/users/{id}/deactivate`      | POST   | ADMIN/TL    | Sets DEACTIVATED. TL only on own interns.                |
| `/api/users/{id}/send-reset`      | POST   | ADMIN/TL    | Out-of-band password reset.                              |

**There is no register/signup route.** Adding one would violate the controlled-access guarantee.

---

## Scoring formulas

**Weekly score (out of 5) — auto-computed when TL submits an evaluation:**

```
daily_update_component = (days_with_submission / 6) * 0.5     # 0..0.5
attendance_component   = (present_days / 6) * 0.5             # 0..0.5
weekly_score           = tl_score + daily_update_component + attendance_component
```

**Placement final score (out of 100):**

```
final = (avg_weekly_score_pct * 0.50)
      + (consistency_pct      * 0.20)   # 100 - normalized stddev
      + (attendance_pct       * 0.15)   # across the program
      + (task_completion_pct  * 0.15)   # avg of update components
```

| Final score   | Status      |
| ------------- | ----------- |
| ≥ 75          | READY       |
| 60 – 74       | BORDERLINE  |
| < 60          | NOT_READY   |

---

## Production checklist (out of scope for the scaffold)

- Replace `notifier.py` console logging with real SMTP / SES / SendGrid.
- Switch from `Base.metadata.create_all` on startup to **Alembic** migrations.
- Move JWT secret to a secret manager; rotate keys.
- Add a token denylist table for server-side logout/revocation if needed.
- Add rate limiting on `/auth/login` and `/auth/forgot-password` (e.g. SlowAPI).
- Configure HTTPS, CORS allowlist, and HSTS.
- Add request audit logging (who created/activated/deactivated whom).
- Add Alembic + a CI pipeline running `pytest` against a test DB.
