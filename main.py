from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Holis, el server funciona krak"}