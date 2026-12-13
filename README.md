# Coach Hub

Coach Hub is a web app that helps youth sports coaches manage their team in one place. Coaches can build a roster, schedule practices and games, take attendance, and post announcements. Players and parents get a simple view of the schedule and updates, and parents only see their own child's information.

## Planned Tech Stack

- **Backend:** Python, Flask
- **Database:** PostgreSQL
- **Frontend:** HTML, CSS, JavaScript
- **Containers:** Docker and Docker Compose
- **CI/CD:** GitHub Actions
- **Hosting:** Google Cloud Run
- **Planning:** Jira and Confluence

## Planned Features

- Login and role-based access (coach, player, parent)
- Team roster management
- Schedule practices and games
- Attendance tracking and reports
- Team announcements
- AI-drafted announcements from short coach notes (stretch goal, no player data sent to the AI)

## Installation (planned)

1. Clone the repo: `git clone https://github.com/SpenceOU/coach-hub.git`
2. Go into the folder: `cd coach-hub`
3. Start the app: `docker compose up --build`
4. Open http://localhost:5000 in your browser

## Usage Examples (planned)

- A coach logs in, adds players to the roster, and schedules Saturday's game.
- A parent logs in and sees only their child's schedule and announcements.
- A coach types a short note and the AI drafts a full announcement to review before posting.

## AI Integration

- AI coding assistants help write code, tests, and documentation. All AI output is reviewed and tested before it is used.
- Planned feature: AI drafts announcements from a coach's notes. The coach always reviews before posting, and no player data is sent to the AI.

## Project Planning

- Jira: https://spencer-utomi.atlassian.net/jira/software/projects/KAN/boards/1
- Confluence: https://spencer-utomi.atlassian.net/wiki/spaces/~712020c9ff64408936469e91dc057880e6d2ad/overview

## Status

Planning and design phase. Development begins with Sprint 1 (MVP Core Features).
