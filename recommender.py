
import os
import zipfile
from pathlib import Path

import pandas as pd
import requests

from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity



# CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env", override=True)

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()

print("TMDB API KEY LOADED:", bool(TMDB_API_KEY))
print("TMDB API KEY LENGTH:", len(TMDB_API_KEY))

DATA_URL = (
    "https://files.grouplens.org/"
    "datasets/movielens/ml-latest-small.zip"
)

DATA_DIR = BASE_DIR / "ml-latest-small"

TMDB_SEARCH_URL = "https://api.themoviedb.org/3/search/movie"

TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"



# CINEMATCH RECOMMENDATION ENGINE


class CineMatchEngine:

    def __init__(self):

        self.poster_cache = {}

        self._load_dataset()
        self._prepare_data()
        self._prepare_features()

    
    # LOAD MOVIELENS DATASET
    

    def _load_dataset(self):

        movies_path = DATA_DIR / "movies.csv"
        ratings_path = DATA_DIR / "ratings.csv"

        if not movies_path.exists() or not ratings_path.exists():

            print("Downloading MovieLens dataset...")

            response = requests.get(
                DATA_URL,
                timeout=90
            )

            response.raise_for_status()

            zip_path = BASE_DIR / "movies.zip"

            with open(zip_path, "wb") as file:
                file.write(response.content)

            with zipfile.ZipFile(zip_path, "r") as zip_file:
                zip_file.extractall(BASE_DIR)

            zip_path.unlink(missing_ok=True)

        self.movies = pd.read_csv(movies_path)
        self.ratings = pd.read_csv(ratings_path)

        print("MovieLens dataset loaded successfully!")

   
    # PREPARE MOVIE DATA
   

    def _prepare_data(self):

        movie_stats = (
            self.ratings
            .groupby("movieId")
            .agg(
                rating_count=("rating", "count"),
                average_rating=("rating", "mean")
            )
            .reset_index()
        )

        self.movies = self.movies.merge(
            movie_stats,
            on="movieId",
            how="left"
        )

        self.movies["rating_count"] = (
            self.movies["rating_count"]
            .fillna(0)
            .astype(int)
        )

        self.movies["average_rating"] = (
            self.movies["average_rating"]
            .fillna(0.0)
        )

        self.movies["genres"] = (
            self.movies["genres"]
            .fillna("")
        )

        self.movies = self.movies[
            self.movies["genres"] != "(no genres listed)"
        ].copy()

        self.movies.reset_index(drop=True, inplace=True)

        self.all_genres = sorted({
            genre
            for genre_group in self.movies["genres"]
            for genre in genre_group.split("|")
            if genre and genre != "(no genres listed)"
        })

        self.movie_index = {
            int(movie_id): index
            for index, movie_id in enumerate(
                self.movies["movieId"]
            )
        }


    # TF-IDF FEATURE EXTRACTION


    def _prepare_features(self):

        self.movies["features"] = (
            self.movies["genres"]
            .str.replace("|", " ", regex=False)
        )

        self.vectorizer = TfidfVectorizer()

        self.movie_matrix = self.vectorizer.fit_transform(
            self.movies["features"]
        )

        print("Movie features prepared successfully!")

    
    # MOVIE RECOMMENDATION ALGORITHM


    def recommend_movies(
        self,
        selected_genres,
        preferences,
        limit=10
    ):

        if not selected_genres:
            return pd.DataFrame()

        selected_genres = set(selected_genres)

        recommendations = self.movies.copy()

        # Step 1: Assign weights to selected genres

        genre_weights = {
            genre: 1.0
            for genre in selected_genres
        }

        # Step 2: Learn from liked movies

        for movie_id in preferences.get("liked", []):

            liked_rows = self.movies.loc[
                self.movies["movieId"] == movie_id,
                "genres"
            ]

            if not liked_rows.empty:

                liked_genres = liked_rows.iloc[0].split("|")

                for genre in liked_genres:

                    if genre:
                        genre_weights[genre] = (
                            genre_weights.get(genre, 0.0) + 1.5
                        )

        total_weight = sum(genre_weights.values()) or 1.0

        # Step 3: Calculate genre similarity score

        def calculate_genre_score(genre_text):

            movie_genres = set(genre_text.split("|"))

            matching_score = sum(
                genre_weights.get(genre, 0.0)
                for genre in movie_genres
            )

            return matching_score / total_weight

        recommendations["genre_score"] = (
            recommendations["genres"]
            .apply(calculate_genre_score)
        )

        # Step 4: Calculate movie quality score

        global_average = float(
            self.movies["average_rating"].mean()
        )

        min_votes = 20

        vote_count = recommendations["rating_count"]

        denominator = vote_count + min_votes

        recommendations["quality_score"] = (
            (
                (vote_count / denominator)
                * recommendations["average_rating"]
            )
            +
            (
                (min_votes / denominator)
                * global_average
            )
        ) / 5.0

        # Step 5: Calculate cosine similarity

        liked_indices = [
            self.movie_index[movie_id]
            for movie_id in preferences.get("liked", [])
            if movie_id in self.movie_index
        ]

        if liked_indices:

            liked_similarity = cosine_similarity(
                self.movie_matrix,
                self.movie_matrix[liked_indices]
            )

            recommendations["similarity_score"] = (
                liked_similarity.max(axis=1)
            )

            recommendations["final_score"] = (
                0.50 * recommendations["genre_score"]
                + 0.30 * recommendations["similarity_score"]
                + 0.20 * recommendations["quality_score"]
            )

        else:

            recommendations["similarity_score"] = 0.0

            recommendations["final_score"] = (
                0.70 * recommendations["genre_score"]
                + 0.30 * recommendations["quality_score"]
            )

        # Step 6: Exclude interacted movies

        excluded_ids = (
            set(preferences.get("liked", []))
            | set(preferences.get("disliked", []))
            | set(preferences.get("seen", []))
        )

        recommendations = recommendations[
            (recommendations["genre_score"] > 0)
            &
            (~recommendations["movieId"].isin(excluded_ids))
        ]

        # Step 7: Return top recommendations

        return (
            recommendations
            .sort_values(
                ["final_score", "rating_count"],
                ascending=[False, False]
            )
            .head(limit)
            .copy()
        )


    # FETCH MOVIE POSTERS FROM TMDB
    
    def get_poster(self, title):

        # Check cache first

        if title in self.poster_cache:
            return self.poster_cache[title]

        poster = None

        if not TMDB_API_KEY:

            print("TMDB API key not found!")

            self.poster_cache[title] = None

            return None

        try:

            # Extract movie title

            movie_title = title.rsplit(" (", 1)[0]

            # Extract release year

            year = None

            if title.endswith(")") and "(" in title:

                possible_year = title.rsplit("(", 1)[-1][:-1]

                if (
                    possible_year.isdigit()
                    and len(possible_year) == 4
                ):
                    year = possible_year

            # Prepare TMDB request

            params = {
                "api_key": TMDB_API_KEY,
                "query": movie_title
            }

            if year:
                params["year"] = year

            # Send request to TMDB

            response = requests.get(
                TMDB_SEARCH_URL,
                params=params,
                timeout=5
            )

            print(
                f"TMDB STATUS for {movie_title}:",
                response.status_code
            )

            response.raise_for_status()

            results = response.json().get("results", [])

            print("Searching:", movie_title)
            print("Results found:", len(results))

            # Find the first result with a poster

            for movie in results:

                poster_path = movie.get("poster_path")

                if poster_path:

                    poster = (
                        TMDB_IMAGE_URL + poster_path
                    )

                    print(
                        "Poster found:",
                        movie.get("title")
                    )

                    break

            if not poster:

                print(
                    "No poster available for:",
                    movie_title
                )

        except requests.RequestException as error:

            print(
                f"TMDB API ERROR for {title}: {error}"
            )

        except (ValueError, KeyError) as error:

            print(
                f"TMDB RESPONSE ERROR for {title}: {error}"
            )

        # Store result in cache

        self.poster_cache[title] = poster

        return poster

    
    # CONVERT MOVIE DATA FOR FRONTEND
   

    def serialize_movie(self, row):

        title = str(row["title"])

        return {
            "movie_id": int(row["movieId"]),

            "title": title,

            "genres": str(row["genres"]).replace("|", ", "),

            "average_rating": round(
                float(row["average_rating"]), 2
            ),

            "rating_count": int(row["rating_count"]),

            "poster": self.get_poster(title)
        }

    
    # DISPLAY USER PREFERENCES
   

    def preferences_summary(self, preferences):

        summary = {}

        for category in ["liked", "disliked", "seen"]:

            movie_ids = preferences.get(category, [])

            titles = self.movies.loc[
                self.movies["movieId"].isin(movie_ids),
                "title"
            ].tolist()

            summary[category] = titles

        return summary
