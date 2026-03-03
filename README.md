# Smart Room Search & Rental Management System

A web application built with Python Flask, SQLite, and Jinja2 templates for managing room rentals.

## Project Structure
- `app.py`: Main Flask application
- `database/`: Contains the SQLite database and schema
- `static/`: CSS and uploaded images
- `templates/`: HTML templates for the frontend
- `init_db.py`: Script to initialize the database

## How to Run Locally

### 1. Prerequisites
- Python installed on your system.
- Flask installed (`pip install flask`).

### 2. Setup
Open your terminal in the project root directory and run:

```bash
# Initialize the database
python init_db.py
```

### 3. Run the Application
Start the Flask development server:

```bash
python app.py
```

### 4. Access the App
Open your web browser and navigate to:
`http://127.0.0.1:5000`

## Features
- **Authentication**: Register as a Room Owner or Room Seeker.
- **Room Seeker**: Search rooms by location, price, and type. Filter by facilities.
- **Room Owner**: List rooms, upload images, and manage (edit/delete) listings.
- **Messaging**: Seekers can send messages to owners about specific rooms.
