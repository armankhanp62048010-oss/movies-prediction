from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import pickle
import requests
import uvicorn
import pandas  as pd
import numpy as np

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

Movies = pickle.load(open("movies.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

API_KEY = "YOUR_TMDB_API_KEY"


""" @app.get("/input")
def get_input():
    return Movies["title"].tolist() """

@app.get("/search/{query}")
def search_movie(query: str):
# yaha substring se Movies data ke title column se match karega or ushi oreder me ak naya pd dataframe banayega
# or not maching ko remove kar dega ye dataframe me pura rows ka data rahega sirf title ka nhi , iske baad last 
# me ham ush Dataframe se title col se 10 row fetch kar lenge or nparray me convert kar denge
    movies = Movies[
        Movies["title"].str.contains(
            query,
            case=False,
            na=False
        )
    ]["title"].head(10)

    return movies.tolist()


def fetch_poster(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"

    data = requests.get(url).json()

    poster_path = data.get("poster_path")

    if poster_path:
        return f"https://image.tmdb.org/t/p/w500{poster_path}"

    return ""


def recommend(movie):

    movie_index = Movies[Movies['title'] == movie].index[0]

    distance = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distance)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    #recommended_posters = []

    for i in movie_list:

     #   movie_id = Movies.iloc[i[0]].id

        recommended_movies.append(
            Movies.iloc[i[0]].title
        )

        """ recommended_posters.append(
            fetch_poster(movie_id)
        ) """

    return recommended_movies


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.get("/recommend/{movie}")
async def recommend_movie(movie: str):

    names = recommend(movie)

    return {
        "movies": names
    }
import os
import gdown

FILE_ID = "1enObAXztRCExZtvVSZpL_CmCZ-tuIykr"

if not os.path.exists("similarity.pkl"):
    url = f"https://drive.google.com/uc?id={FILE_ID}"
    gdown.download(url, "similarity.pkl", quiet=False)

# movies.pkl
if not os.path.exists("movies.pkl"):
    gdown.download(
        "https://drive.google.com/uc?id=1sP4lqlftxsoVbGvd5HLBQwTTREMB1lm3",
        "movies.pkl",
        quiet=False
    )

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000

    )