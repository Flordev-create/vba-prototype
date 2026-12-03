from fastapi import FastAPI

app = FastAPI(
    title="Village Banking App API",
    description="Backend API for managing informal savings groups.",
    version="0.1.0"
)

@app.get("/")
def root():
    return {
        "message": "Village Banking App API is running."

    }
