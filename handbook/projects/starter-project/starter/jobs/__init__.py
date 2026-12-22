"""The list of jobs. To add one, write a run(config) function and add a line here."""
from starter.jobs import clean_csv, count_words, fetch_api

JOBS = {
    "clean-csv": clean_csv.run,
    "count-words": count_words.run,
    "fetch-api": fetch_api.run,
}
