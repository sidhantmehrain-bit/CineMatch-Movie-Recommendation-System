
import os
from concurrent.futures import ThreadPoolExecutor

from flask import Flask, render_template, request, jsonify, session
from recommender import CineMatchEngine


# FLASK CONFIGURATION

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "cinematch-local-development-key"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"



# INITIALIZE RECOMMENDATION ENGINE

engine = CineMatchEngine()

# USER PREFERENCES


def get_preferences():

    if "preferences" not in session:

        session["preferences"] = {
            "liked": [],
            "disliked": [],
            "seen": []
        }

    return session["preferences"]



# HOME PAGE

@app.route("/")
def home():

    return render_template(
        "index.html",
        genres=engine.all_genres
    )



# GENERATE MOVIE RECOMMENDATIONS

@app.route("/api/recommend", methods=["POST"])
def recommend():

    data = request.get_json(silent=True) or {}

    selected_genres = data.get("genres", [])

    if not isinstance(selected_genres, list):

        return jsonify({
            "error": "Invalid genre selection."
        }), 400

    selected_genres = [
        genre
        for genre in selected_genres
        if isinstance(genre, str)
        and genre in engine.all_genres
    ]

    if not selected_genres:

        return jsonify({
            "error": "Please select at least one genre."
        }), 400

    preferences = get_preferences()

    # Generate recommendations using the existing ML engine

    recommendations = engine.recommend_movies(
        selected_genres,
        preferences,
        limit=10
    )

    # Return movie information WITHOUT fetching posters

    movies = []

    for _, movie in recommendations.iterrows():

        movies.append({

            "movie_id": int(movie["movieId"]),

            "title": str(movie["title"]),

            "genres": str(movie["genres"]).replace("|", ", "),

            "average_rating": round(
                float(movie["average_rating"]), 2
            ),

            "rating_count": int(movie["rating_count"]),

            "poster": None

        })

    return jsonify({
        "movies": movies
    })


# ============================================================
# FETCH POSTERS SEPARATELY AND CONCURRENTLY
# ============================================================

@app.route("/api/posters", methods=["POST"])
def get_posters():

    data = request.get_json(silent=True) or {}

    movie_ids = data.get("movie_ids", [])

    if not isinstance(movie_ids, list):

        return jsonify({
            "error": "Invalid movie IDs."
        }), 400

    # Limit requests to 10 movies

    movie_ids = movie_ids[:10]

    valid_movies = []

    for movie_id in movie_ids:

        try:

            movie_id = int(movie_id)

            if movie_id in engine.movie_index:

                index = engine.movie_index[movie_id]

                title = str(
                    engine.movies.iloc[index]["title"]
                )

                valid_movies.append((movie_id, title))

        except (ValueError, TypeError, IndexError):

            continue

    # Fetch posters concurrently

    posters = {}

    with ThreadPoolExecutor(max_workers=10) as executor:

        future_to_movie = {

            executor.submit(
                engine.get_poster,
                title
            ): movie_id

            for movie_id, title in valid_movies

        }

        for future, movie_id in future_to_movie.items():

            try:

                posters[str(movie_id)] = future.result()

            except Exception as error:

                print(
                    f"Poster error for movie {movie_id}: {error}"
                )

                posters[str(movie_id)] = None

    return jsonify({
        "posters": posters
    })



# SAVE USER FEEDBACK

@app.route("/api/feedback", methods=["POST"])
def feedback():

    data = request.get_json(silent=True) or {}

    try:

        movie_id = int(data["movie_id"])

        action = data["action"]

    except (KeyError, TypeError, ValueError):

        return jsonify({
            "error": "Invalid feedback request."
        }), 400

    if action not in ["liked", "disliked", "seen"]:

        return jsonify({
            "error": "Invalid feedback action."
        }), 400

    if movie_id not in engine.movie_index:

        return jsonify({
            "error": "Movie not found."
        }), 404

    preferences = get_preferences()

    # Remove movie from previous categories

    for category in preferences:

        preferences[category] = [
            mid
            for mid in preferences[category]
            if mid != movie_id
        ]

    # Add movie to selected category

    preferences[action].append(movie_id)

    session["preferences"] = preferences

    return jsonify({

        "success": True,

        "preferences": engine.preferences_summary(
            preferences
        )

    })



# DISPLAY USER PREFERENCES

@app.route("/api/preferences", methods=["GET"])
def preferences():

    user_preferences = get_preferences()

    return jsonify({

        "preferences": engine.preferences_summary(
            user_preferences
        )

    })



# RESET USER PREFERENCES

@app.route("/api/reset", methods=["POST"])
def reset():

    session["preferences"] = {

        "liked": [],
        "disliked": [],
        "seen": []

    }

    return jsonify({

        "success": True,

        "message": "Preferences have been reset."

    })



# RUN FLASK APPLICATION

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
