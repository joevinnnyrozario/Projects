# Spotify Trend Analysis

Exploratory analysis of what separates popular tracks from the rest, using the Spotify Tracks dataset (~230k tracks across many genres, popularity score 0–100 plus audio features).

## Data

Download `SpotifyFeatures.csv` from Kaggle ("Spotify Tracks DB") and place it in this folder. It is not committed to the repo.

## What the notebook does

1. **Load and rank** – sorts all tracks by popularity and exports the top 100 and top 5% to CSV.
2. **Filter** – keeps tracks with popularity > 70 as the "high popularity" subset.
3. **Genre distribution** – counts tracks per genre and plots popularity by genre as box plots.
4. **Outlier handling** – removes outliers per genre with the IQR rule (`groupby().transform()`), then re-plots to compare with and without outliers.
5. **Top 7 genres** – restricts the high-popularity set to the 7 most frequent genres.
6. **Audio feature profile** – averages 10 audio features (danceability, energy, valence, tempo, loudness, etc.) per genre, Min-Max scales them across genres, reshapes with `melt`, and plots a grouped bar chart.

## Outputs

- `top_100_songs_by_popularity.csv`, `top_5_percent_songs_by_popularity.csv`, `songs_with_popularity_over_70.csv`
- Box plots and bar charts saved as PNG

## Data-handling techniques used

Sorting and filtering in Pandas · group-wise transforms · IQR outlier removal · categorical ordering · Min-Max normalisation · wide-to-long reshaping (`melt`).

## Stack

Python, Pandas, NumPy, Seaborn, Matplotlib, Scikit-learn
