from fastapi import FastAPI

app = FastAPI(title="Digital Banking API")


@app.get("/")
def health_check():
    return {"status": "ok"}