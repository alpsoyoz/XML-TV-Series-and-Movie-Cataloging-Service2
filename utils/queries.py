SPANISH_MOVIES_XPATH = "./movies/movie[originalLanguage='Spanish']"
MYSTERY_OR_THRILLER_MOVIES_XPATH = "./movies/movie[genre='Mystery' or genre='Thriller']"
SERIES_OVER_TWO_SEASONS_XPATH = "./series/tvShow[count(seasons/season) > 2]"
HIGH_RATED_ITEMS_XPATH = "./movies/movie[number(imdbRating) > 8.0] | ./series/tvShow[number(imdbRating) > 8.0]"
MOVIES_2010_2025_XPATH = "./movies/movie[number(releaseYear) >= 2010 and number(releaseYear) <= 2025]"
MOVIES_BY_COUNTRY_USA_XPATH = "./movies/movie[country='USA']"
RECENT_HIGH_RATED_ITEMS_XPATH = "./movies/movie[number(releaseYear) >= 2015 and number(imdbRating) >= 8.5] | ./series/tvShow[number(releaseYear) >= 2015 and number(imdbRating) >= 8.5]"
CHRISTIAN_BALE_ITEMS_XPATH = "./movies/movie[cast/actor/name='Christian Bale'] | ./series/tvShow[cast/actor/name='Christian Bale']"
HIGHEST_RATED_ITEMS_XPATH = "./movies/movie[number(imdbRating) = {max_rating}] | ./series/tvShow[number(imdbRating) = {max_rating}]"

NAMED_QUERIES = {
    "spanish_movies": SPANISH_MOVIES_XPATH,
    "mystery_or_thriller_movies": MYSTERY_OR_THRILLER_MOVIES_XPATH,
    "series_over_two_seasons": SERIES_OVER_TWO_SEASONS_XPATH,
    "high_rated_items": HIGH_RATED_ITEMS_XPATH,
    "movies_2010_2025": MOVIES_2010_2025_XPATH,
    "movies_by_country_usa": MOVIES_BY_COUNTRY_USA_XPATH,
    "recent_high_rated_items": RECENT_HIGH_RATED_ITEMS_XPATH,
    "christian_bale_items": CHRISTIAN_BALE_ITEMS_XPATH,
    "highest_rated_items": HIGHEST_RATED_ITEMS_XPATH,
}
