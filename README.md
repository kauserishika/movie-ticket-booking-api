🎬Movie Ticket Booking API

📌 Project Overview

This project is a fully functional backend system built using FastAPI.
It simulates a real-world movie ticket booking platform with features like booking tickets, seat holding, searching, sorting, and pagination.

🚀 Features

## Core Functionality:
Retrieve all movies and individual movie details
Create and manage bookings
Movie summary analytics

## Validation & Business Logic
Input validation using Pydantic
Seat availability checks
Duplicate booking prevention
Promo code discounts (SAVE10, SAVE20)

## CRUD Operations
Add new movies
Update movie details
Delete movies with validation

## Seat Hold Workflow
Hold seats temporarily
Confirm booking from hold
Release held seats

## Advanced APIs Features
Search (case-insensitive, multi-field)
Sorting (multiple fields)
Pagination (movies & bookings)
Combined browsing (search + filter + sort + paginate)

## Tech Stack
Python
FastAPI
Uvicorn
Pydantic

📌 API Overview
## Movies
- GET /movies
- GET /movies/{movie_id}
- POST /movies
- PUT /movies/{movie_id}
- DELETE /movies/{movie_id}

## Bookings
- GET /bookings
- POST /bookings
- GET /bookings/search
- GET /bookings/sort
- GET /bookings/page

## Seat Workflow
- POST /seat-hold
- GET /seat-hold
- POST /seat-confirm/{hold_id}
- DELETE /seat-release/{hold_id}

## Advanced Features
- GET /movies/search
- GET /movies/sort
- GET /movies/page
- GET /movies/browse


▶️ Run the Project

## Create & activate virtual environment
python -m venv venv
venv\Scripts\activate 

## Install dependencies
pip install -r requirements.txt

## Start the server
uvicorn main:app --reload

## Access API
Swagger UI: http://127.0.0.1:8000/docs
Base URL: http://127.0.0.1:8000/
