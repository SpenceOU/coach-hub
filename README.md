# Coach Hub

Coach Hub is a web app that helps youth sports coaches manage their team in one place. Coaches build a roster, schedule practices and games, take attendance, post announcements, and see an attendance report. Players and parents get a read-only view of the schedule and announcements. Parents only see their own child, and contact information is hidden from everyone except coaches.

Live app: https://coach-hub-699737660769.us-central1.run.app

## Features

- Coach sign up and login (passwords are hashed)
- Roles: coach, player, parent (coaches create player/parent accounts and link them to a roster player)
- Roster: add, edit, and remove players (coach only)
- Schedule: coaches create and cancel practices and games; everyone can view them
- Attendance: coaches mark who attended each event
- Announcements (Sprint 3): coaches post team messages; everyone reads them; the latest show on the home page
- Attendance report (Sprint 3): attendance totals and percent per player, with low attendance highlighted for coaches
- Parent privacy (Sprint 3): a parent's roster and report only show the player linked to their account
- Dashboard (Sprint 3): next event, player count, and upcoming events at a glance
- Request logging and friendly error pages (Sprint 3), visible in Cloud Run Logs

## Tech Stack

- Backend: Python, Flask, gunicorn
- Database: SQLite (PostgreSQL is a planned improvement, see Known Limitations)
- Frontend: HTML, CSS (Jinja templates), no JavaScript framework
- Containers: Docker and Docker Compose
- CI/CD: GitHub Actions
- Hosting: Google Cloud Run
- Testing: pytest (42 tests)

## Architecture

    Browser
       |
       v
    Google Cloud Run (container: gunicorn + Flask app "coachhub")
       |-- auth.py            sign up, login, roles, account creation
       |-- roster.py          players (parents see only their child)
       |-- events.py          schedule and attendance
       |-- announcements.py   team announcements
       |-- reports.py         attendance report
       |-- logs.py            request logging and error pages
       |-- db.py + schema.sql SQLite access and tables
       v
    SQLite file (/tmp/coachhub.db inside the container)

    GitHub (feature branch -> pull request -> merge to main)
       |
       v
    GitHub Actions: test job (pytest + Docker build) -> deploy job (main only) -> Cloud Run
       |
       v
    /health check, automatic rollback to the previous revision if it fails

Database tables: users, players, events, attendance, announcements.

## Setup

Run with Docker:

    docker compose up --build

Then open http://localhost:5000

Run without Docker:

    python -m venv venv
    venv\Scripts\activate        (Mac/Linux: source venv/bin/activate)
    pip install -r requirements-dev.txt
    flask --app coachhub run --debug

Run the tests:

    pytest -v

Configuration (environment variables, nothing is hardcoded):
- SECRET_KEY: Flask session secret (a dev-only default is used locally; production gets a real one from a GitHub secret)
- DATABASE: path of the SQLite file
- LOG_LEVEL: INFO by default

## How to Use

1. Click "Coach sign up" and create a coach account, then log in.
2. Add players on the Roster page.
3. Add practices and games on the Schedule page.
4. Click "Attendance" next to an event to mark who showed up.
5. Open "Attendance report" to see each player's percentage.
6. Post team news under "Announcements".
7. Use "Add player/parent account" so families can log in. Pick the linked player so a parent only sees their own child.

## Deployment and CI/CD Pipeline

Workflow file: .github/workflows/ci.yml

1. Test job (every push and pull request): installs dependencies, runs pytest, and builds the Docker image.
2. Deploy job (only pushes to main, and only if the test job passes): builds and pushes the image to Google Container Registry, deploys it to Cloud Run, then calls /health.
3. Rollback: if the health check fails, traffic is sent back to the previous revision and the workflow is marked failed.

Required GitHub secrets (Settings > Secrets and variables > Actions):
- GCP_PROJECT_ID: Google Cloud project ID
- GCP_REGION: Cloud Run region (us-central1)
- GCP_SA_KEY: service account key JSON (never commit this)
- SECRET_KEY: Flask session secret used in production

Proof that tests gate deployment: pull request #11 added a deliberately failing test. The test check went red, the deploy job was skipped, and removing the test turned the check green. That pull request was closed without merging.

Proof that rollback works: pull request #20 deliberately shipped a release whose /health returned 503. The deploy job failed its health check, logged Health check FAILED, and automatically rolled traffic back to the previous revision (workflow run #30). The live app stayed healthy. A follow-up pull request reverted the change. After any rollback, the next deploy runs update-traffic --to-latest so new releases serve users again.

## Monitoring and Logging

The app writes one log line per request to stdout, and Cloud Run collects it automatically:

    request method=GET path=/schedule status=200 ms=4 role=coach

Failed logins are logged as warnings (never the password):

    login_failed client=<ip address>

To view them: Google Cloud Console > Cloud Run > coach-hub > Logs tab. Filter with text such as `login_failed` or `status=500`. The Metrics tab shows request count, latency, and instance count. The /health endpoint is not logged because the deploy check calls it.

## Troubleshooting

- Docker says it cannot connect: start Docker Desktop and run `docker compose up --build` again.
- Port 5000 already in use: stop the other program or change the left side of `5000:8080` in docker-compose.yml.
- Tests fail locally: activate the virtual environment and run `pip install -r requirements-dev.txt`.
- Data disappeared on the live site: expected with SQLite on Cloud Run, because data resets when an instance restarts (see Known Limitations).
- Deploy failed at the authentication step: check that the GCP_SA_KEY secret holds the full JSON key.
- Deploy failed with a permission error: the service account needs Cloud Run Admin, Service Account User, Storage Admin, and Artifact Registry roles.
- Deploy skipped: deploys only run for pushes to main, not pull requests.
- Deploy ran but the workflow is red: open the "Health check" step. If /health failed, the pipeline already rolled traffic back to the previous revision. Read the Cloud Run logs to find the cause.
- A parent sees no players: link the parent account to a player when creating it.

## Git Workflow

Every feature was built on its own branch and merged into main with a pull request:

- Sprint 1 (MVP): feature/app-skeleton-docker, feature/auth-and-roles, feature/roster, feature/schedule-and-attendance, feature/tests-ci-docs, feature/copilot-input-checks, feature/readme-ai-docs
- Sprint 2 (CI/CD): feature/cicd-deploy-pipeline, feature/cicd-docs
- Sprint 3 (features): feature/announcements, feature/attendance-report, feature/parent-privacy, feature/logging-monitoring, feature/ui-polish, feature/sprint3-docs

## AI Tool Usage

AI-generated code is marked in the source with a comment that starts with `AI-GENERATED (Claude)`. Search the project for that text to find every section.

**Claude (Anthropic AI assistant)** generated the first version of the Flask structure, routes, templates, tests, Dockerfile, and CI workflow in the MVP, and in Sprint 3 drafted announcements.py, reports.py, logs.py, the parent-linking code in auth.py and roster.py, the database upgrade function in db.py, and the new stylesheet. I reviewed each change, ran the tests, and wrote the pull requests and Jira updates.

**GitHub Copilot (Copilot Chat in VS Code)** was used on the feature/copilot-input-checks branch:
- It wrote the test test_roster_rejects_non_numeric_jersey_number, which checks that a non-numeric jersey number is rejected and the player is not saved.
- It added a docstring to the _clean_player function in coachhub/roster.py.

**Example 1 (Claude, MVP):** the input validation for the roster form:

    def _clean_player(form):
        name = (form.get("name") or "").strip()
        jersey = (form.get("jersey") or "").strip()
        if not name:
            return None, "Name is required."
        if jersey and not jersey.isdigit():
            return None, "Jersey number must be a number."
        return (name, int(jersey) if jersey else None, (form.get("contact") or "").strip()), None

**Example 2 (Claude, Sprint 3):** the attendance report only counts events where attendance was actually saved, so a brand new event does not lower anyone's percentage. This rule is in `attendance_rows` in coachhub/reports.py and is covered by `test_events_without_attendance_do_not_count`.

**Example 3 (Claude, Sprint 3):** `_add_missing_columns` in coachhub/db.py adds the new `player_id` column to databases created before Sprint 3, so an existing Docker volume does not break. It is covered by `test_old_database_is_upgraded_with_player_id_column`.

**What I changed or checked myself:** adding the parent-privacy feature made an old roster test fail, because it assumed every parent sees the whole team. I reviewed that failure, decided the new behavior was correct, and updated the test to link the parent to a player.

**Impact on development:** AI tools sped up boilerplate, tests, and styling, so I spent more time reviewing code, testing, and deploying. Every AI change was run through the pytest suite (42 tests) and CI before merging. Player data is never sent to any AI tool.

## Project Planning

- Jira: https://spencer-utomi.atlassian.net/jira/software/projects/KAN/boards/1
- Confluence: https://spencer-utomi.atlassian.net/wiki/spaces/~712020c9ff64408936469e91dc057880e6d2ad/overview

Sprint 1 built the MVP, Sprint 2 added CI/CD with automatic deployment, and Sprint 3 added announcements, the attendance report, parent privacy, logging, and UI polish. Time spent is tracked in Jira comments on each story and subtask, and each sprint has a retrospective in Confluence.

## Known Limitations

- SQLite data is not persistent on Cloud Run: it resets on every deploy or restart. The service is limited to one instance that is kept warm (--max-instances 1 --min-instances 1) so data does not split between copies. PostgreSQL (Cloud SQL) is the planned fix.
- No CSRF protection or password reset yet (planned)
- A rollback restores the previous version of the code, but SQLite data still resets on every deploy.
