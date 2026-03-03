-- Database Schema for Smart Room Search & Rental Management System

-- Drop tables if they exist to start fresh
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS messages;

-- Users Table: Stores details of Room Owners and Room Seekers
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT CHECK(role IN ('Owner', 'Seeker')) NOT NULL,
    contact TEXT NOT NULL
);

-- Rooms Table: Stores room listings posted by Owners
CREATE TABLE rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    rent REAL NOT NULL,
    location TEXT NOT NULL,
    room_type TEXT CHECK(room_type IN ('Single', 'Shared')) NOT NULL,
    facilities TEXT, -- Store as comma-separated values
    image_path TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users (id)
);

-- Messages Table: Stores messages from Seekers to Owners
CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER NOT NULL,
    sender_name TEXT NOT NULL,
    sender_contact TEXT NOT NULL,
    message_text TEXT NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES rooms (id)
);
