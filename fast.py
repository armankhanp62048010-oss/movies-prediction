import os
import gdown
import pickle
import pandas as pd
import numpy as np

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# ==========================
# Download PKL Files
# ==========================

if not os.path.exists("similarity.pkl"):
    gdown.download(
        "https://drive.google.com/uc?id=1enObAXztRCExZtvVSZpL_CmCZ-tuIykr",
        "similarity.pkl",
        quiet=False
    )

if not os.path.exists("movies.pkl"):
    gdown.download(
        "https://drive.google.com/uc?id=1sP4lqlftxsoVbGvd5HLBQwTTREMB1lm3",
        "movies.pkl",
        quiet=False
    )

# ==========================
# FastAPI App
# ==========================

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

# ==========================
# Load Data
# ==========================

Movies = pickle.load(open("movies.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

# ==========================
# Search Movies
# ==========================

@app.get("/search/{query}")
def search_movie(query: str):

    movies = Movies[
        Movies["title"].str.contains(
            query,
            case=False,
            na=False
        )
    ]["title"].head(10)

    return movies.tolist()

# ==========================
# Recommendation Function
# ==========================

def recommend(movie):

    movie_index = Movies[Movies['title'] == movie].index[0]

    distance = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distance)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []

    for i in movie_list:

        recommended_movies.append(
            Movies.iloc[i[0]].title
        )

    return recommended_movies

# ==========================
# Home Page
# ==========================

@app.get("/")
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )

# ==========================
# Recommendation API
# ==========================

@app.get("/recommend/{movie}")
async def recommend_movie(movie: str):

    names = recommend(movie)

    return {
        "movies": names
    }

# ==========================
# Run App
# ==========================

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
