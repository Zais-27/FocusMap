# FocusMap — Study Productivity Analytics

**Track your study habits. Understand your focus. Study smarter.**

FocusMap is a web-based study productivity tracker built with Python, Flask, SQLite, JavaScript, and Chart.js.

The application allows students to record study sessions, visualize learning patterns, and explore relationships between study habits and self-reported concentration.

## Features

- **Study Session Tracking:** Record subject, duration, focus level, difficulty, sleep hours, study method, and session time.
- **Session Management:** Add, edit, view, and delete study sessions.
- **Dashboard Statistics:** View total study time, average focus, average difficulty, and total sessions.
- **Subject Analytics:** Compare study duration and average focus across different subjects.
- **Interactive Charts:** Visualize study time and focus scores using Chart.js.
- **Productivity Insights:** Explore patterns related to study time, study method, sleep duration, and session length.
- **Input Validation:** Validate user inputs to prevent invalid records.
- **Automated Testing:** Test important application functionality using Python's unittest framework.
- **Responsive Interface:** Use the application on desktop and mobile screen sizes.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic and data processing |
| Flask | Web framework and routing |
| SQLite | Database management |
| HTML & CSS | User interface and responsive layout |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |
| unittest | Automated backend testing |

## Installation

1. Clone the repository:

   `git clone https://github.com/Zais-27/FocusMap.git`

2. Navigate to the project directory:

   `cd FocusMap`

3. Create a virtual environment:

   `python -m venv venv`

4. Activate the virtual environment on Windows:

   `.\venv\Scripts\Activate.ps1`

5. Install dependencies:

   `python -m pip install -r requirements.txt`

6. Run the application:

   `python app.py`

7. Open the application in your browser:

   `http://127.0.0.1:5000/`

## How It Works

FocusMap stores study session records in a local SQLite database.

Flask retrieves and processes these records to calculate descriptive statistics such as total study time and average focus.

Chart.js transforms the processed data into interactive visualizations.

The productivity insights feature groups study sessions by selected characteristics and compares average self-reported focus scores. These findings describe observed patterns and do not establish causation.

## Testing

Run the automated test suite using:

`python -m unittest -v test_app.py`

Tests cover important scenarios such as valid and invalid input, session creation, missing records, and empty dashboard behavior.

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### All Sessions
![All Sessions](screenshots/sessions.png)

### Add Study Session
![Add Session](screenshots/add-session.png)

## Future Improvements

- Add session dates and weekly/monthly progress tracking.
- Introduce user authentication.
- Add data export to CSV.
- Improve statistical analysis with larger datasets.
- Deploy the application online.

## Project Motivation

FocusMap was created to explore how programming and data analysis can help students understand their study habits.

The project combines backend development, database management, frontend design, and descriptive analytics into a practical application.

It also provides hands-on experience with the complete software development lifecycle, from implementation and testing to documentation.

## Author

Developed as an independent Computer Science portfolio project.