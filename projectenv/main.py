from fastapi import FastAPI

app = FastAPI()


@app.get("/upload_video")

def index():
    return  "Hello World"