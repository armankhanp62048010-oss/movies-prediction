import os
import gdown
import pickle
import pandas as pd
import numpy as np

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Download files first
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

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

# Load files after download
Movies = pickle.load(open("movies.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))