# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Teacher-only sign-up and unregister actions
- Public activity and participant lists

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Add each assigned teacher account. Passwords are hashed before they are stored:

   ```
   python -m src.manage_teachers add teacher-username
   ```

3. Run the application from the repository root:

   ```
   uvicorn src.app:app --reload
   ```

4. Open your browser and go to:
   - Activities: http://localhost:8000/
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

Teacher credentials are stored in `src/teachers.json` as PBKDF2-SHA256 password hashes. Do not store plaintext passwords in this file. Teacher sessions use random bearer tokens and expire after eight hours; logging out invalidates the current token. The student-facing activity list remains public, but both activity registration endpoints require a teacher login.

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/auth/login`                                                     | Log in as a teacher and receive an access token                     |
| POST   | `/auth/logout`                                                    | Revoke the current teacher session                                  |
| GET    | `/auth/me`                                                        | Get the current teacher                                             |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up a student (teacher only)                                    |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher only)                              |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

Activity data and active sessions are stored in memory, which means they reset when the server restarts.
