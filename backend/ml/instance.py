from ml.engine import RecommendationEngine
from ml.tmdb_fetcher import load_movies

movies = load_movies("data/movies.json")
engine = RecommendationEngine(movies, "data/embeddings.npy")