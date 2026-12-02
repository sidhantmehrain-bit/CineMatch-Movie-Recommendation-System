
// DOM ELEMENTS

const genreInputs = document.querySelectorAll(".genre-option input");

const recommendBtn = document.getElementById("recommendBtn");
const resetBtn = document.getElementById("resetBtn");
const movieGrid = document.getElementById("movieGrid");

const toastElement = document.getElementById("toast");
let toastTimer;



// TOAST NOTIFICATIONS

function showToast(message, type = "success") {
    if (!toastElement) return;

    toastElement.textContent = message;
    toastElement.className = `toast show ${type}`;

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        toastElement.classList.remove("show");
    }, 2800);
}



// GET SELECTED GENRES


function getSelectedGenres() {
    return [...genreInputs]
        .filter(input => input.checked)
        .map(input => input.value);
}



// UPDATE SELECTED GENRE COUNT

genreInputs.forEach(input => {
    input.addEventListener("change", () => {
        const count = getSelectedGenres().length;

        document.getElementById("selectionCount").textContent =
            count + " selected";
    });
});



// DISPLAY MOVIE CARDS

function displayMovies(movies) {
    movieGrid.innerHTML = "";

    if (!movies || movies.length === 0) {
        movieGrid.innerHTML = `
            <p class="empty-message">
                No recommendations found. Try selecting different genres.
            </p>
        `;
        return;
    }

    movies.forEach(movie => {
        const movieCard = document.createElement("div");

        movieCard.className = "movie-card";

        movieCard.innerHTML = `
            <div class="poster" id="poster-${movie.movie_id}">
                <div class="poster-fallback">
                    Loading poster...
                </div>
            </div>

            <div class="movie-info">
                <div class="movie-title">
                    ${movie.title}
                </div>

                <div class="movie-meta">
                    ${movie.genres}
                </div>

                <div class="rating">
                    ⭐ ${movie.average_rating}
                </div>

                <div class="movie-meta">
                    ${movie.rating_count} ratings
                </div>

                <div class="feedback">
                    <button onclick="giveFeedback(${movie.movie_id}, 'liked')">
                        ❤️ Like
                    </button>

                    <button onclick="giveFeedback(${movie.movie_id}, 'disliked')">
                        👎 Dislike
                    </button>

                    <button onclick="giveFeedback(${movie.movie_id}, 'seen')">
                        👀 Watched
                    </button>
                </div>
            </div>
        `;

        movieGrid.appendChild(movieCard);
    });
}



// LOAD MOVIE POSTERS SEPARATELY

async function loadPosters(movieIds) {
    try {
        const response = await fetch("/api/posters", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                movie_ids: movieIds
            })
        });

        if (!response.ok) {
            throw new Error("Unable to load movie posters.");
        }

        const data = await response.json();

        for (const movieId of movieIds) {
            const posterContainer =
                document.getElementById(`poster-${movieId}`);

            if (!posterContainer) continue;

            const posterUrl = data.posters[String(movieId)];

            posterContainer.innerHTML = "";

            if (posterUrl) {
                const img = document.createElement("img");

                img.src = posterUrl;
                img.alt = "Movie poster";

                img.onerror = () => {
                    posterContainer.innerHTML = `
                        <div class="poster-fallback">
                            Poster unavailable
                        </div>
                    `;
                };

                posterContainer.appendChild(img);
            } else {
                posterContainer.innerHTML = `
                    <div class="poster-fallback">
                        Poster unavailable
                    </div>
                `;
            }
        }
    }

    catch (error) {
        console.error("Poster Loading Error:", error);

        movieIds.forEach(movieId => {
            const posterContainer =
                document.getElementById(`poster-${movieId}`);

            if (posterContainer) {
                posterContainer.innerHTML = `
                    <div class="poster-fallback">
                        Poster unavailable
                    </div>
                `;
            }
        });
    }
}



// REFRESH RECOMMENDATIONS USING CURRENT PREFERENCES


async function refreshRecommendations() {
    const genres = getSelectedGenres();

    // Recommendations require at least one selected genre.
    if (genres.length === 0) return;

    const response = await fetch("/api/recommend", {
        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            genres: genres
        })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.error || "Unable to refresh recommendations."
        );
    }

    // Display updated recommendations
    displayMovies(data.movies);

    // Show results section
    document.getElementById("resultsSection").hidden = false;

    // Load posters for updated recommendations
    const movieIds = data.movies.map(movie => movie.movie_id);

    loadPosters(movieIds);
}



// GET MOVIE RECOMMENDATIONS

recommendBtn.addEventListener("click", async () => {
    const genres = getSelectedGenres();

    if (genres.length === 0) {
        showToast("Please select at least one genre.", "error");
        return;
    }

    recommendBtn.disabled = true;
    recommendBtn.textContent = "Finding Movies...";

    try {
        const response = await fetch("/api/recommend", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                genres: genres
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to get recommendations."
            );
        }

        // Display movie cards immediately
        displayMovies(data.movies);

        // Show results section
        document.getElementById("resultsSection").hidden = false;

        // Fetch posters separately
        const movieIds = data.movies.map(movie => movie.movie_id);

        loadPosters(movieIds);

    }

    catch (error) {
        console.error("Recommendation Error:", error);

        showToast(
            error.message || "Unable to get recommendations.",
            "error"
        );
    }

    finally {
        recommendBtn.disabled = false;
        recommendBtn.textContent = "Get Recommendations";
    }
});



// SAVE USER FEEDBACK AND REFRESH RECOMMENDATIONS


async function giveFeedback(movieId, action) {
    try {
        const response = await fetch("/api/feedback", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                movie_id: movieId,
                action: action
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to save preference."
            );
        }

        // Refresh recommendations using updated preferences
        await refreshRecommendations();

        // Show feedback notification
        if (action === "liked") {
            showToast("Added to your liked movies ❤️");
        } else if (action === "disliked") {
            showToast("Added to your disliked movies 👎");
        } else {
            showToast("Marked as watched 👀");
        }

    }

    catch (error) {
        console.error(
            "Feedback / Recommendation Refresh Error:",
            error
        );

        showToast(
            error.message ||
            "Preference saved, but recommendations could not refresh.",
            "error"
        );
    }
}



// RESET USER PREFERENCES


resetBtn.addEventListener("click", async () => {
    const confirmReset = confirm(
        "Are you sure you want to reset all your preferences?"
    );

    if (!confirmReset) {
        return;
    }

    try {
        const response = await fetch("/api/reset", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to reset preferences."
            );
        }

        showToast("Your preferences have been reset.");

        // Clear old recommendations
        movieGrid.innerHTML = "";

        document.getElementById("resultsSection").hidden = true;

        // Close preferences panel
        document.getElementById("preferencesPanel").hidden = true;

    }

    catch (error) {
        console.error("Reset Error:", error);

        showToast(
            error.message || "Unable to reset preferences.",
            "error"
        );
    }
});



// MY PREFERENCES

document.getElementById("preferencesBtn").addEventListener(
    "click",
    async () => {
        try {
            const response = await fetch("/api/preferences");

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to load preferences."
                );
            }

            const preferences = data.preferences;

            const preferenceColumns =
                document.getElementById("preferenceColumns");

            preferenceColumns.innerHTML = "";

            const categories = {
                liked: "❤️ Liked Movies",
                disliked: "👎 Disliked Movies",
                seen: "👀 Watched Movies"
            };

            // Display each preference category
            for (const category in categories) {
                const movies = preferences[category] || [];

                preferenceColumns.innerHTML += `
                    <div class="preference-group">
                        <h3>
                            ${categories[category]}
                        </h3>

                        ${
                            movies.length
                                ? movies.map(movie => `
                                    <p>${movie}</p>
                                `).join("")
                                : "<p>No movies added yet.</p>"
                        }
                    </div>
                `;
            }

            // Show preferences panel
            const preferencesPanel =
                document.getElementById("preferencesPanel");

            preferencesPanel.hidden = false;

            // Automatically scroll to preferences
            requestAnimationFrame(() => {
                preferencesPanel.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            });

        }

        catch (error) {
            console.error("Preferences Error:", error);

            showToast(
                error.message || "Unable to load preferences.",
                "error"
            );
        }
    }
);



// CLOSE PREFERENCES PANEL

document.getElementById("closePreferences").addEventListener(
    "click",
    () => {
        document.getElementById("preferencesPanel").hidden = true;
    }
);