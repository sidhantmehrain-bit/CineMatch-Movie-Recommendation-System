# CineMatch — Personalized Movie Recommendation System


🔗 **Live Demo:** [Visit CineMatch] https://cinematch-movie-recommendation-system-lwxi.onrender.com

CineMatch is a machine learning-based movie recommendation website built using Python, Flask, HTML, CSS, and JavaScript. It recommends movies based on user-selected genres, movie ratings, and personal feedback.

The website provides an interactive recommendation experience where users can like, dislike, or mark movies as watched. The recommendation system updates the user's preferences and generates new recommendations based on their feedback.

## Features

- **Personalized Movie Recommendations:** Recommends movies according to selected genres and user preferences.
- **Dynamic Recommendations:** Recommendations are refreshed after users like or dislike movies, allowing the system to suggest new titles that better match their interests.
- **Genre-Based Filtering:** Users can select their preferred movie genres.
- **Like, Dislike, and Watched:** Users can provide feedback on recommended movies.
- **Preference Management:** View liked, disliked, and watched movies through the My Preferences section.
- **Preference-Based Scoring:** Liked movies contribute to genre preferences and movie similarity calculations.
- **Movie Information:** Displays movie titles, genres, average ratings, and rating counts.
- **Movie Posters:** Retrieves movie poster images through TMDB when an API key is configured.
- **Notifications:** Displays feedback notifications when users interact with the website.
- **Reset Preferences:** Allows users to clear their feedback and start a new recommendation session.

## Machine Learning Approach

CineMatch uses a content-based recommendation approach with movie genre information and user feedback.

### 1. Dataset

The project uses the MovieLens `ml-latest-small` dataset, which contains movie metadata and community ratings.

The dataset includes:

- `movies.csv` — Movie titles and genres.
- `ratings.csv` — User ratings for movies.

### 2. TF-IDF Vectorization

The movie genre strings are converted into numerical feature vectors using TF-IDF (Term Frequency–Inverse Document Frequency).

This allows the system to represent movies based on their genre composition.

### 3. Genre Preference Scoring

The recommendation system calculates genre preference scores based on the user's selected genres and feedback.

Liked movies contribute additional weight to their genres, helping the system learn the user's interests.

### 4. Movie Similarity

Cosine similarity is used to measure the similarity between movies based on their genre feature vectors.

When the user likes a movie, the system can recommend other movies with similar genre characteristics.

### 5. Rating Quality Score

A Bayesian-style rating quality score is used to balance movie ratings and rating counts.

The minimum vote threshold is set to `20`, helping reduce the influence of movies with very few ratings.

### 6. Recommendation Scoring

When the user has liked movies, the recommendation score is calculated using:

`0.50 × Genre Score + 0.30 × Similarity Score + 0.20 × Quality Score`

Before the user likes any movie, the system uses:

`0.70 × Genre Score + 0.30 × Quality Score`

The final recommendations are ranked by score and rating count.

## Dynamic Recommendation Workflow

Unlike a static recommendation list, CineMatch updates recommendations based on user feedback.

1. The user selects preferred genres.
2. The system generates an initial list of recommended movies.
3. The user likes, dislikes, or marks a movie as watched.
4. The feedback updates the user's preference data.
5. The recommendation algorithm recalculates the scores.
6. The website displays an updated list of recommendations.

Liked movies help strengthen the user's genre preferences and similarity-based recommendations. Disliked and watched movies are excluded from future recommendation results.

This creates an interactive recommendation experience in which the movie suggestions evolve as the user explores the website.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Machine Learning | Scikit-learn, TF-IDF, Cosine Similarity |
| Dataset | MovieLens |
| Movie Posters | TMDB API |
| Data Processing | Pandas, NumPy |

## Project Structure

```text
CineMatch/
│
├── app.py
├── recommender.py
├── requirements.txt
├── README.md
│
├── ML/
│   └── MovieLens dataset and ML resources
│
├── static/
│   ├── app.js
│   └── style.css
│
└── templates/
    └── index.html
```

### File Description

- `app.py` — Flask application, backend API endpoints, feedback handling, and session management.
- `recommender.py` — Machine learning recommendation logic and movie scoring.
- `templates/index.html` — Website structure and user interface.
- `static/app.js` — Frontend interactions, API communication, dynamic recommendation updates, and notifications.
- `static/style.css` — Website styling and responsive layout.
- `ML/` — Stores the MovieLens dataset and related machine learning resources.
- `requirements.txt` — Python dependencies.

## Installation and Setup

### Requirements

- Python 3.10 or newer
- pip
- Internet connection for the initial dataset download
- Optional TMDB API key for movie posters

### Setup on macOS

Open Terminal and navigate to the project directory:

```bash
cd CineMatch
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate the virtual environment:

```bash
source venv/bin/activate
```

Install the required packages:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run the Flask application:

```bash
python app.py
```

Open the website in your browser:

http://127.0.0.1:5000

The MovieLens dataset is downloaded automatically on the first launch if it is not already available.

## TMDB API Configuration

CineMatch can use The Movie Database (TMDB) API to retrieve real movie poster images.

1. Create an account at [TMDB](https://www.themoviedb.org/).
2. Request an API key from the [TMDB API settings](https://www.themoviedb.org/settings/api).
3. Configure the API key before running the application.

Example:

```bash
export TMDB_API_KEY="your_tmdb_api_key"
export FLASK_SECRET_KEY="your_secret_key"
python app.py
```

If no TMDB API key is configured, the recommendation system continues to work and displays poster placeholders where images are unavailable.

TMDB attribution and usage terms apply. Refer to the [TMDB developer documentation](https://developer.themoviedb.org/docs).

## User Preference Management

CineMatch stores user feedback in the Flask session.

The following actions are supported:

- Like a movie.
- Dislike a movie.
- Mark a movie as watched.
- View personal movie preferences.
- Reset preferences.

The preference system allows the recommendation algorithm to adapt to user interactions during the browsing session.

Preferences are stored in a signed Flask session cookie and are not maintained in a permanent user database. They are session-based rather than account-based.

## Important Notes

- CineMatch is a local demonstration project intended for educational purposes.
- Flask debug mode is enabled for development and should be disabled before public deployment.
- User preferences are not permanently stored in a database.
- Movie ratings are obtained from the MovieLens dataset and are not live IMDb ratings.
- Movie poster availability depends on TMDB API access and successful movie matching.
- The recommendation system excludes liked, disliked, and watched movies from the recommendation list.

## Future Enhancements

- User authentication and personalized accounts.
- Persistent preference storage using a database.
- Collaborative filtering using user rating patterns.
- Improved movie similarity using additional movie metadata.
- Deployment on a cloud platform.
- Enhanced recommendation explanations.

## Conclusion

CineMatch demonstrates the application of machine learning techniques in a real-world movie recommendation website. By combining genre-based content filtering, movie similarity, rating quality, and dynamic user feedback, the system provides personalized movie suggestions that adapt to the user's interests.

The project integrates a machine learning recommendation algorithm with a Flask backend and an interactive web interface, creating a complete end-to-end movie recommendation application.
