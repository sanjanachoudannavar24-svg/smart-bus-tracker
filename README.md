# Smart Bus Tracking and Crowd Predictor

A web app that shows simulated live bus movement near Davanagere,
estimates arrival time and predicts how crowded a bus will be.

## Features
- Map view with live bus simulation
- Estimated arrival time (ETA)
- Crowd prediction using a Random Forest model

## Tech Stack
Python, FastAPI, SQLite, scikit-learn, HTML

## How to Run
1. pip install fastapi uvicorn pandas scikit-learn
2. uvicorn main:app --reload
3. Open http://127.0.0.1:8000 in a browser
