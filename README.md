# MathPrep — E-Learning Platform for Math Education

An on-demand & live mathematics learning platform: video lessons, auto-graded
topic quizzes, timed WAEC/NECO/JAMB mock exams, live classes (Jitsi Meet),
monthly subscriptions (Paystack), a parent progress view, and a Django admin
dashboard for day-to-day running — no developer required after launch.

Built with **Django + Django REST Framework** (backend/API + admin) and
**Next.js (App Router, TypeScript, Tailwind)** (student-facing frontend).

## Repo layout

```
backend/    Django project (config/) + apps/ (accounts, curriculum, videos,
            quizzes, liveclasses, subscriptions, progress)
frontend/   Next.js app (src/app, src/components, src/lib, src/types)
```

## What's implemented

- **Accounts** — email/password auth (JWT via SimpleJWT), student/parent/admin
  roles, parent-child linking.
- **Curriculum** — ClassLevel → Term → Topic structure, browsable publicly.
- **Videos** — Lesson model wired to Cloudflare Stream (direct-upload URLs
  for admins, short-lived signed playback URLs for subscribed students),
  downloadable lesson notes, watch-progress tracking.
- **Quizzes** — auto-graded topic quizzes with instant per-question feedback,
  timed mock exams tagged by exam board/year, question bank tagged by topic
  so results can be scored per-topic.
- **Live classes** — scheduling + Jitsi Meet room join (public meet.jit.si by
  default; JWT-signed rooms once a self-hosted instance is configured),
  replay via a recording URL set by the admin after the class ends.
- **Subscriptions** — Plans, Paystack checkout initialize/verify + webhook,
  a `HasActiveSubscription` permission gating lessons/quizzes/live classes.
- **Progress** — a performance dashboard aggregating quiz results by topic
  into strengths/weak areas, reused for the parent view.
- **Admin dashboard** — every model registered in Django admin with useful
  list views/filters/inlines, so the teacher can manage everything without
  touching code.

Everything above runs end-to-end locally (verified: register → login →
browse curriculum → subscribe (sandbox) → watch lesson → take quiz → grade →
performance dashboard → join live class).

## What's intentionally stubbed (needs real credentials before launch)

- **Cloudflare Stream** — the platform is fully wired to it, but you need a
  real account: set `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_STREAM_API_TOKEN`,
  and a signing key pair (`CLOUDFLARE_STREAM_SIGNING_KEY_ID` /
  `_PEM`) in `.env`. Until then, lesson playback URLs are unsigned
  placeholders.
- **Paystack** — sandbox-ready; put your test secret/public keys in `.env`
  to actually redirect to a real Paystack checkout page.
- **Jitsi** — defaults to the free public `meet.jit.si` (fine for testing).
  For production, point `JITSI_DOMAIN` at a self-hosted instance and set
  `JITSI_JWT_APP_ID` / `JITSI_JWT_APP_SECRET` so joins are access-controlled
  and moderator rights go to teacher accounts.
- **Video/recording upload UI** — the admin currently sets the Cloudflare
  video UID and recording URL as plain fields in Django admin; a nicer
  drag-and-drop uploader in the admin is a good next iteration.

## Running locally

### Backend (Django)

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # defaults work out of the box (SQLite, test keys)
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo_data   # optional: sample curriculum/quiz/plan/live-class
python manage.py runserver
```

API: http://localhost:8000/api/ · Admin: http://localhost:8000/admin/ ·
Swagger docs: http://localhost:8000/api/docs/

### Frontend (Next.js)

```bash
cd frontend
npm install
# .env.local already points NEXT_PUBLIC_API_URL at http://localhost:8000/api
npm run dev
```

App: http://localhost:3000

### Postgres instead of SQLite

Set `DATABASE_NAME` (and `DATABASE_USER`/`PASSWORD`/`HOST`/`PORT`) in
`backend/.env` — the settings module automatically switches from SQLite.

## Running with Docker

The whole stack (Postgres + Django/gunicorn + Next.js) runs with one command
via `docker-compose.yml` at the repo root.

```bash
cp .env.example .env        # defaults work out of the box
docker compose up --build
```

- Frontend: http://localhost:3000
- API: http://localhost:8000/api/ · Admin: http://localhost:8000/admin/ ·
  Swagger: http://localhost:8000/api/docs/

On first boot the backend container automatically waits for Postgres, runs
migrations, collects static files, and — because `.env` ships with
`SEED_DEMO_DATA=true` and a `DJANGO_SUPERUSER_EMAIL`/`PASSWORD` set — creates
an admin login (`admin@windave.test` / `Admin12345!`) and sample curriculum,
quiz, subscription plan, and live-class data so there's something to click
around immediately. Turn both off in `.env` once you're past local testing
(blank the superuser email/password, set `SEED_DEMO_DATA=false`).

**How the pieces fit together:**

- `docker-compose.yml` (root) wires the three containers together and owns
  Postgres credentials + cross-service URLs. Django-specific secrets
  (Cloudflare, Paystack, Jitsi, `SECRET_KEY`) still come from `backend/.env`
  via `env_file` — the compose `environment:` block only overrides the
  handful of values that must point at the Docker network (`DATABASE_HOST=db`,
  etc.), so the same `backend/.env` keeps working for a non-Docker run too.
- `backend/Dockerfile` installs deps, then runs `backend/entrypoint.sh`
  (wait-for-Postgres → migrate → collectstatic → optional
  superuser/seed → `gunicorn`). Static files (admin CSS/JS, Swagger UI) are
  served straight out of the container by WhiteNoise — no separate nginx
  needed for a straightforward deploy. `media_data` is a named volume so
  uploaded lesson notes/question images survive container restarts.
- `frontend/Dockerfile` is a multi-stage build using Next.js's `standalone`
  output for a small image. `NEXT_PUBLIC_API_URL` is baked in **at build
  time** (it runs in the student's browser, not inside the Docker network),
  so it defaults to `http://localhost:8000/api` — override it via the
  `NEXT_PUBLIC_API_URL` build arg in `.env` if you're pointing at a real
  domain instead of localhost.

**Useful commands:**

```bash
docker compose up -d --build     # rebuild + start in the background
docker compose logs -f backend   # tail one service's logs
docker compose exec backend python manage.py createsuperuser
docker compose down              # stop (add -v to also wipe the db volume)
```

> A note on this delivery: I built and validated every Docker file in this
> repo (`docker compose config`, Dockerfile logic, the entrypoint script,
> and gunicorn/WhiteNoise serving the app directly), but the sandbox this
> session runs in blocks pulls from Docker Hub/GHCR/ECR/Quay, so I could not
> run `docker compose up` end-to-end myself. It should come up cleanly on
> a machine with normal internet access — if you hit anything, send me the
> error and I'll fix it.

## Next steps toward launch

1. Wire real Cloudflare Stream + Paystack + (optionally) a self-hosted Jitsi
   instance using the env vars above.
2. Deploy: Django behind gunicorn/nginx (or a PaaS), Next.js on Vercel or
   similar, Postgres + Redis managed instances.
3. Point Paystack's webhook at `POST /api/subscriptions/webhook/`.
4. Build out the real curriculum/quiz/video content via the Django admin
   (or extend the admin with bulk-import tooling if the question bank is
   large — WAEC/NECO/JAMB past questions in particular).
5. Add automated tests (pytest for the API, Playwright for the frontend)
   before this goes in front of paying students.
