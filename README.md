# Coach Hub

Coach Hub is a web app that helps youth sports coaches manage their team in one place. Coaches build a roster, schedule practices and games, and take attendance. Players and parents get a read-only view of the schedule, and contact information is hidden from everyone except coaches.

## Project Status (MVP)

Working now:
- Coach sign up and login (passwords are hashed)
- Roles: coach, player, parent (coaches create player/parent accounts)
- Roster: add, edit, and remove players
- Schedule: coaches create and cancel practices and games; everyone can view them
- Attendance: coaches mark who attended each event
- Docker container, automated tests, and GitHub Actions CI
- Deployed to Google Cloud Run

Planned next (see Jira): parent-only-sees-own-child privacy, announcements, attendance report, AI-drafted announcements, PostgreSQL.

## Tech Stack

- Backend: Python, Flask, gunicorn
- Database: SQLite for the MVP (PostgreSQL planned for the Production Ready sprint)
- Frontend: HTML, CSS (Jinja templates)
- Containers: Docker and Docker Compose
- CI/CD: GitHub Actions
- Hosting: Google Cloud Run
- Testing: pytest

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

## How to Use

1. Click "Coach sign up" and create a coach account, then log in.
2. Add players on the Roster page.
3. Add practices and games on the Schedule page.
4. Click "Attendance" next to an event to mark who showed up.
5. Use "Add player/parent account" so families can log in and view the schedule.

## Deployment

Live app: https://coach-hub-699737660769.us-central1.run.app

The app is built from the Dockerfile and deployed to Google Cloud Run automatically by the GitHub Actions pipeline (see CI/CD Pipeline below) whenever a pull request is merged to main and the tests pass. Cloud Run provides the PORT variable, and the container listens on it. Note: the MVP uses SQLite stored in the container, so data resets when Cloud Run restarts. PostgreSQL will fix this in Sprint 2.

## Git Workflow

Every feature was built on its own branch and merged into main with a pull request:
- feature/app-skeleton-docker
- feature/auth-and-roles
- feature/roster
- feature/schedule-and-attendance
- feature/tests-ci-docs
- feature/copilot-input-checks

## AI Tool Usage

**Claude (Anthropic AI assistant)** generated the first version of the Flask structure, routes, templates, tests, Dockerfile, and CI workflow. I reviewed the code, ran the tests, and wrote the pull requests and Jira updates.

**GitHub Copilot (Copilot Chat in VS Code)** was used on the feature/copilot-input-checks branch:
- It wrote the test test_roster_rejects_non_numeric_jersey_number, which checks that a non-numeric jersey number is rejected and the player is not saved.
- It added a docstring to the _clean_player function in coachhub/roster.py.

**Example of AI-generated code (Claude):** the input validation for the roster form:

    def _clean_player(form):
        name = (form.get("name") or "").strip()
        jersey = (form.get("jersey") or "").strip()
        if not name:
            return None, "Name is required."
        if jersey and not jersey.isdigit():
            return None, "Jersey number must be a number."
        return (name, int(jersey) if jersey else None, (form.get("contact") or "").strip()), None

**Impact on development:** AI tools sped up writing boilerplate and tests, so I spent more time reviewing code, testing, and deploying. Every AI change was run through the pytest suite (14 tests) and CI before merging. Player data is never sent to any AI tool.

## CI/CD Pipeline

Workflow file: .github/workflows/ci.yml

1. Test job (every push and pull request): installs dependencies, runs pytest, and builds the Docker image.
2. Deploy job (only pushes to main, and only if the test job passes): builds and pushes the image to Google Container Registry, deploys it to Cloud Run, then calls /health.
3. Rollback: if the health check fails, traffic is sent back to the previous revision and the workflow is marked failed.

Required GitHub secrets (Settings > Secrets and variables > Actions):
- GCP_PROJECT_ID: Google Cloud project ID
- GCP_REGION: Cloud Run region (us-central1)
- GCP_SA_KEY: service account key JSON (never commit this)
- SECRET_KEY: Flask session secret used in production

Troubleshooting:
- Authentication step fails: check that GCP_SA_KEY holds the full JSON key.
- Permission errors on deploy: the service account needs Cloud Run Admin, Service Account User, Storage Admin, and Artifact Registry roles.
- Deploy skipped: deploys only run for pushes to main, not pull requests.

## Project Planning

- Jira: https://spencer-utomi.atlassian.net/jira/software/projects/KAN/boards/1
- Confluence: https://spencer-utomi.atlassian.net/wiki/spaces/~712020c9ff64408936469e91dc057880e6d2ad/overview

## Known Limitations

- No CSRF protection or password reset yet (planned)
- SQLite data is not persistent on Cloud Run