# HumanAPI 🧑‍💻→🗄️

> A friendly, batteries-included **Django REST Framework** backend for the *human* side of a skills-and-learning platform — user profiles, skill paths, courses, quizzes, job applications and more. It's all CRUD, no fuss.

HumanAPI (internally the `humantohuman` project) gives you a clean, browsable REST API over nine related resources. Point your frontend, your mobile app, or plain old `curl` at it and start reading and writing data in minutes. No secret handshakes required — though you *can* add auth when you're ready.

---

## ✨ What's inside

- **9 fully-wired REST resources** — every one gets list / create / retrieve / update / delete out of the box.
- **Browsable API** — DRF's lovely HTML interface means you can poke every endpoint from your browser, no Postman needed.
- **Pagination everywhere** — big tables won't dump 10,000 rows on you; responses come in tidy `{count, next, previous, results}` pages.
- **Search, filter & ordering** — `?search=`, `?ordering=`, and field filters like `?difficulty_level=advanced` work on the endpoints that make sense.
- **A real Django admin** — every model is registered with sensible list views, filters and search boxes, so non-developers get a usable back office.
- **Media uploads** — profile pictures and face images are handled via `ImageField` and served in development automatically.
- **Environment-driven config** — `SECRET_KEY`, `DEBUG`, and allowed hosts come from env vars (see `.env.example`), so the same code runs on your laptop and in prod.
- **Tests that actually test things** — a small `APITestCase` suite covers routing, CRUD, search and filtering.

---

## 📸 A quick look

The self-documenting **browsable API** root — every resource, one click away:

![Browsable API root](docs/media/browsable-root.png)

Listing user profiles (note the clean, paginated response):

![User profiles endpoint](docs/media/user-profiles.png)

Filtering courses by difficulty with `?difficulty_level=advanced`:

![Filtered courses](docs/media/courses-filtered.png)

And yes, it's happy on a phone-sized screen too:

<p align="center">
  <img src="docs/media/mobile-user-profiles.png" alt="Mobile view" width="320">
</p>

---

## 🚀 Getting started (from zero)

No prior Django experience assumed. If you can copy-paste, you can run this.

### 1. Prerequisites

- **Python 3.11+** — check with `python3 --version`. ([Download here](https://www.python.org/downloads/) if you need it.)
- **pip** and **venv** — these ship with Python.
- **git** — to grab the code.

### 2. Clone and enter the project

```bash
git clone https://github.com/waleedsworld/HumanAPI.git
cd HumanAPI
```

### 3. Create a virtual environment (keeps things tidy)

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

### 4. Install the dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. (Optional) Set up your environment

For local development you can skip this — the defaults just work. For anything public, copy the example and fill it in:

```bash
cp .env.example .env
# then edit .env — at minimum set a real DJANGO_SECRET_KEY
```

> 💡 Generate a fresh secret key:
> ```bash
> python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
> ```

### 6. Create the database

```bash
python manage.py migrate
```

### 7. (Optional) Make yourself an admin

```bash
python manage.py createsuperuser
```

### 8. Fire it up 🔥

```bash
python manage.py runserver
```

Now visit:

| URL | What you'll find |
| --- | --- |
| <http://127.0.0.1:8000/> | A JSON welcome page describing the API |
| <http://127.0.0.1:8000/api/> | The **browsable API** — click around every resource |
| <http://127.0.0.1:8000/admin/> | The Django admin (log in with your superuser) |

---

## 🧭 API reference

**Base URL:** `/api/`

Every resource below supports the full CRUD set:

| Method | Path | Does |
| --- | --- | --- |
| `GET` | `/api/<resource>/` | List (paginated) |
| `POST` | `/api/<resource>/` | Create |
| `GET` | `/api/<resource>/{id}/` | Retrieve one |
| `PUT` / `PATCH` | `/api/<resource>/{id}/` | Update (full / partial) |
| `DELETE` | `/api/<resource>/{id}/` | Delete |

### The resources

| Resource | Endpoint | What it models |
| --- | --- | --- |
| **User Profiles** | `/api/user-profiles/` | People — name, language/computing skills, profile & face images, voice embedding |
| **Skill Paths** | `/api/skill-paths/` | A learning path a user is following |
| **Courses** | `/api/courses/` | Courses with a difficulty level (`basic` / `advanced`) and content |
| **Course Enrollments** | `/api/course-enrollments/` | Which user is on which course, and their progress |
| **Job Skill Applications** | `/api/job-skill-applications/` | Job applications, submissions and feedback |
| **Quizzes** | `/api/quizzes/` | Quiz questions tied to a course, with JSON answer choices |
| **Quiz Submissions** | `/api/quiz-submissions/` | A user's answers and score for a quiz |
| **Real-Time Interactions** | `/api/real-time-interactions/` | Voice/text interaction logs |
| **System Configurations** | `/api/system-configurations/` | Key/value app configuration |

### Beyond plain CRUD

A couple of endpoints do a little extra work for you:

| Method | Path | Does |
| --- | --- | --- |
| `POST` | `/api/quizzes/{id}/submit/` | Answer a quiz and have it **auto-graded**. Send `{"user": <id>, "submitted_answers": [...]}`; the score (0 or 100) and feedback are computed server-side from the quiz's correct answer and a new Quiz Submission is returned. Matching is case-insensitive. |
| `GET` | `/api/user-profiles/{id}/summary/` | Get a **rolled-up learning snapshot** for one user — course counts and average progress, skill-path completion, quiz attempts and average score, and job-application activity — all in a single response. |

Example — submit an answer and get graded:

```bash
curl -X POST http://127.0.0.1:8000/api/quizzes/1/submit/ \
  -H "Content-Type: application/json" \
  -d '{"user": 1, "submitted_answers": ["4"]}'
```

```json
{
  "id": 1,
  "user": 1,
  "quiz": 1,
  "submitted_answers": ["4"],
  "score": 100,
  "feedback": "Correct answer."
}
```

### Handy query parameters

- **Pagination:** `?page=2` (page size is 25).
- **Search:** `?search=<text>` — e.g. `GET /api/user-profiles/?search=Ada`.
- **Ordering:** `?ordering=created_at` or `?ordering=-created_at` (descending).
- **Filtering:** filter by field — e.g. `GET /api/courses/?difficulty_level=advanced` or `GET /api/user-profiles/?english_language_knowledge=true`.

### Example: create a user profile

```bash
curl -X POST http://127.0.0.1:8000/api/user-profiles/ \
  -H "Content-Type: application/json" \
  -d '{
        "name": "John Doe",
        "english_language_knowledge": true,
        "basic_computing_knowledge": true
      }'
```

Response:

```json
{
  "id": 1,
  "name": "John Doe",
  "english_language_knowledge": true,
  "basic_computing_knowledge": true,
  "profile_picture": null,
  "created_at": "2025-01-12T10:00:00Z",
  "updated_at": "2025-01-12T10:00:00Z"
}
```

---

## 🧪 Running the tests

```bash
python manage.py test
```

You should see a friendly row of dots and a triumphant `OK`.

---

## 🌐 Live demo

Live demo — **deploying soon**. In the meantime, the local setup above gets you the full experience in under five minutes.

---

## 🗂️ Project layout

```
HumanAPI/
├── manage.py                 # Django's Swiss-army knife
├── requirements.txt          # Pinned dependencies
├── .env.example              # Copy to .env for real deployments
├── humantohuman/             # Project config
│   ├── settings.py           #   env-driven settings, DRF + media config
│   └── urls.py               #   landing page, admin, /api/ mount
└── api/                      # The app
    ├── models.py             #   the 9 data models
    ├── serializers.py        #   model -> JSON
    ├── views.py              #   viewsets with search/filter/ordering
    ├── urls.py               #   the router
    ├── admin.py              #   admin registrations
    └── tests.py              #   API tests
```

---

## ⚠️ A note on production

The default `SECRET_KEY` and `DEBUG=True` are **development-only**. Before deploying anywhere public:

1. Set a real `DJANGO_SECRET_KEY` (env var).
2. Set `DJANGO_DEBUG=False`.
3. Set `DJANGO_ALLOWED_HOSTS` to your domain(s).
4. Swap SQLite for a production database (Postgres is a great friend), and serve static/media files properly.

---

## 📜 License

Released under the MIT License — build cool things with it.

Made with Django, DRF, and a healthy respect for CRUD. 🧑‍💻
