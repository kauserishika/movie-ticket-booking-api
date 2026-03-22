from fastapi import FastAPI, HTTPException
from fastapi import Query
from pydantic import BaseModel, Field
from fastapi import status


app = FastAPI()

# Q1: Root endpoint
@app.get("/")
def home():
    return {"message": "Welcome to CineStar Booking"}


# Q2: Movies data
movies = [
    {"id": 1, "title": "Avengers", "genre": "Action", "language": "English", "duration_mins": 150, "ticket_price": 300, "seats_available": 50},
    {"id": 2, "title": "Inception", "genre": "Action", "language": "English", "duration_mins": 140, "ticket_price": 250, "seats_available": 40},
    {"id": 3, "title": "3 Idiots", "genre": "Comedy", "language": "Hindi", "duration_mins": 170, "ticket_price": 200, "seats_available": 60},
    {"id": 4, "title": "Conjuring", "genre": "Horror", "language": "English", "duration_mins": 120, "ticket_price": 220, "seats_available": 30},
    {"id": 5, "title": "Titanic", "genre": "Drama", "language": "English", "duration_mins": 180, "ticket_price": 280, "seats_available": 25},
    {"id": 6, "title": "Dangal", "genre": "Drama", "language": "Hindi", "duration_mins": 160, "ticket_price": 210, "seats_available": 45}
]


# Q2: Get all movies
@app.get("/movies")
def get_movies():
    total_seats = sum(movie["seats_available"] for movie in movies)
    return {
        "movies": movies,
        "total": len(movies),
        "total_seats_available": total_seats
    }

# Q4: Bookings data
bookings = []
booking_counter = 1

@app.get("/bookings")
def get_bookings():
    total_revenue = sum(b["total_cost"] for b in bookings) if bookings else 0
    return {
        "bookings": bookings,
        "total": len(bookings),
        "total_revenue": total_revenue
    }

# Q5: Movies summary 
@app.get("/movies/summary")
def movies_summary():
    if not movies:
        return {"message": "No movies available"}

    prices = [m["ticket_price"] for m in movies]
    total_seats = sum(m["seats_available"] for m in movies)

    genre_count = {}
    for m in movies:
        genre = m["genre"]
        genre_count[genre] = genre_count.get(genre, 0) + 1

    return {
        "total_movies": len(movies),
        "most_expensive_ticket": max(prices),
        "cheapest_ticket": min(prices),
        "total_seats": total_seats,
        "movies_by_genre": genre_count
    }

@app.get("/movies/filter")
def filter_movies(
    genre: str = Query(None),
    language: str = Query(None),
    max_price: int = Query(None),
    min_seats: int = Query(None)
):
    filtered = filter_movies_logic(genre, language, max_price, min_seats)

    return {
        "total": len(filtered),
        "movies": filtered
    }

# Q6: Pydantic Model
class BookingRequest(BaseModel):
    customer_name: str = Field(min_length=2)
    movie_id: int = Field(gt=0)
    seats: int = Field(gt=0, le=10)
    phone: str = Field(min_length=10)
    seat_type: str = "standard"
    promo_code: str = ""

# Q7: Helper Functions
def find_movie(movie_id):
    for movie in movies:
        if movie["id"] == movie_id:
            return movie
    return None

def calculate_ticket_cost(base_price, seats, seat_type, promo_code):
    multiplier = 1

    if seat_type == "premium":
        multiplier = 1.5
    elif seat_type == "recliner":
        multiplier = 2

    original_cost = base_price * seats * multiplier

    discount = 0
    if promo_code == "SAVE10":
        discount = original_cost * 0.10
    elif promo_code == "SAVE20":
        discount = original_cost * 0.20

    return {
        "original_cost": original_cost,
        "discounted_cost": original_cost - discount
    }

# Q8: POST /bookings
@app.post("/bookings")
def create_booking(request: BookingRequest):
    global booking_counter

    movie = find_movie(request.movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    for b in bookings:
        if b["customer_name"].lower() == request.customer_name and b["movie_title"] == movie["title"]:
            raise HTTPException(status_code=400, detail="Already booked this movie")

    if movie["seats_available"] < request.seats:
        raise HTTPException(status_code=400, detail="Not enough seats available")

    cost = calculate_ticket_cost(
        movie["ticket_price"],
        request.seats,
        request.seat_type,
        request.promo_code
    )

    movie["seats_available"] -= request.seats

    booking = {
        "booking_id": booking_counter,
        "customer_name": request.customer_name,
        "movie_title": movie["title"],
        "seats": request.seats,
        "seat_type": request.seat_type,
        "original_cost": cost["original_cost"],
        "total_cost": cost["discounted_cost"]
    }

    bookings.append(booking)
    booking_counter += 1

    return booking

# Q10: Filter Logic
def filter_movies_logic(genre=None, language=None, max_price=None, min_seats=None):
    result = movies

    if genre is not None:
        result = [m for m in result if m["genre"].lower() == genre.lower()]

    if language is not None:
        result = [m for m in result if m["language"].lower() == language.lower()]

    if max_price is not None:
        result = [m for m in result if m["ticket_price"] <= max_price]

    if min_seats is not None:
        result = [m for m in result if m["seats_available"] >= min_seats]

    return result

# Q11: Create Movie

class NewMovie(BaseModel):
    title: str = Field(min_length=2)
    genre: str = Field(min_length=2)
    language: str = Field(min_length=2)
    duration_mins: int = Field(gt=0)
    ticket_price: int = Field(gt=0)
    seats_available: int = Field(gt=0)


@app.post("/movies", status_code=status.HTTP_201_CREATED)
def add_movie(movie: NewMovie):
    for m in movies:
        if m["title"].lower() == movie.title.lower():
            raise HTTPException(status_code=400, detail="Movie already exists")

    new_movie = movie.dict()
    new_movie["id"] = len(movies) + 1

    movies.append(new_movie)
    return new_movie

# Q12: Update Movie

@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, ticket_price: int = None, seats_available: int = None):
    movie = find_movie(movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if ticket_price is not None:
        movie["ticket_price"] = ticket_price

    if seats_available is not None:
        movie["seats_available"] = seats_available

    return {"message": "Movie updated", "movie": movie}

# Q13: Delete Movie

@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    movie = find_movie(movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    for b in bookings:
        if b["movie_title"] == movie["title"]:
            raise HTTPException(status_code=400, detail="Cannot delete movie with bookings")

    movies.remove(movie)
    return {"message": "Movie deleted"}

# Q14: Seat Hold System

holds = []
hold_counter = 1


class HoldRequest(BaseModel):
    customer_name: str
    movie_id: int
    seats: int


@app.post("/seat-hold")
def create_hold(request: HoldRequest):
    global hold_counter

    movie = find_movie(request.movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if movie["seats_available"] < request.seats:
        raise HTTPException(status_code=400, detail="Not enough seats")

    movie["seats_available"] -= request.seats

    hold = {
        "hold_id": hold_counter,
        "customer_name": request.customer_name,
        "movie_id": request.movie_id,
        "seats": request.seats
    }

    holds.append(hold)
    hold_counter += 1

    return hold


@app.get("/seat-hold")
def get_holds():
    return {"total": len(holds), "holds": holds}

# Q15: Confirm & Release Hold

@app.post("/seat-confirm/{hold_id}")
def confirm_hold(hold_id: int):
    global booking_counter

    for h in holds:
        if h["hold_id"] == hold_id:

            movie = find_movie(h["movie_id"])

            booking = {
                "booking_id": booking_counter,
                "customer_name": h["customer_name"],
                "movie_title": movie["title"],
                "seats": h["seats"],
                "seat_type": "standard",
                "total_cost": movie["ticket_price"] * h["seats"]
            }

            bookings.append(booking)
            booking_counter += 1

            holds.remove(h)

            return {"message": "Booking confirmed", "booking": booking}

    raise HTTPException(status_code=404, detail="Hold not found")


@app.delete("/seat-release/{hold_id}")
def release_hold(hold_id: int):
    for h in holds:
        if h["hold_id"] == hold_id:
            movie = find_movie(h["movie_id"])
            movie["seats_available"] += h["seats"]

            holds.remove(h)
            return {"message": "Hold released"}

    raise HTTPException(status_code=404, detail="Hold not found")

# Q16: Search Movie

@app.get("/movies/search")
def search_movies(keyword: str):
    results = [
        m for m in movies
        if keyword.lower() in m["title"].lower()
        or keyword.lower() in m["genre"].lower()
        or keyword.lower() in m["language"].lower()
    ]

    if not results:
        return {"message": "No movies found"}

    return {"total_found": len(results), "movies": results}

# Q17: Sort Movie

@app.get("/movies/sort")
def sort_movies(sort_by: str = "ticket_price", order: str = "asc"):
    valid_fields = ["ticket_price", "title", "duration_mins", "seats_available"]

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail="Invalid sort field")

    reverse = True if order == "desc" else False

    sorted_movies = sorted(movies, key=lambda x: x[sort_by], reverse=reverse)

    return {"movies": sorted_movies}

# Q18: Pagination

@app.get("/movies/page")
def paginate_movies(page: int = 1, limit: int = 3):
    total = len(movies)
    total_pages = (total + limit - 1) // limit

    start = (page - 1) * limit
    end = start + limit

    return {
        "total": total,
        "total_pages": total_pages,
        "page": page,
        "movies": movies[start:end]
    }

# Q19: Booking Search + Sort + Page

@app.get("/bookings/search")
def search_bookings(name: str):
    result = [b for b in bookings if name.lower() in b["customer_name"].lower()]
    return {"total": len(result), "bookings": result}


@app.get("/bookings/sort")
def sort_bookings(sort_by: str = "total_cost"):
    if sort_by not in ["total_cost", "seats"]:
        raise HTTPException(status_code=400, detail="Invalid sort field")

    sorted_data = sorted(bookings, key=lambda x: x[sort_by])
    return {"bookings": sorted_data}


@app.get("/bookings/page")
def paginate_bookings(page: int = 1, limit: int = 2):
    total = len(bookings)

    total_pages = (total + limit - 1)

    start = (page - 1) * limit
    end = start + limit

    return {
        "total": total,
        "total_pages": total_pages,
        "page": page,
        "bookings": bookings[start:end]
    }

# Q20: Combined Browse

@app.get("/movies/browse")
def browse_movies(
    keyword: str = None,
    genre: str = None,
    language: str = None,
    sort_by: str = "ticket_price",
    order: str = "asc",
    page: int = 1,
    limit: int = 3
):
    result = movies

    # search
    if keyword:
        result = [
            m for m in result
            if keyword.lower() in m["title"].lower()
            or keyword.lower() in m["genre"].lower()
            or keyword.lower() in m["language"].lower()
        ]

    # filter
    if genre:
        result = [m for m in result if m["genre"].lower() == genre.lower()]

    if language:
        result = [m for m in result if m["language"].lower() == language.lower()]

    # sort
    reverse = True if order == "desc" else False
    result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)

    # pagination
    total = len(result)
    total_pages = (total + limit - 1) // limit

    start = (page - 1) * limit
    end = start + limit

    return {
        "total": total,
        "total_pages": total_pages,
        "page": page,
        "movies": result[start:end]
    }

# Q3: Get movie by ID
@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    for movie in movies:
        if movie["id"] == movie_id:
            return movie
    raise HTTPException(status_code=404, detail="Movie not found")

