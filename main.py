from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from controller import router
from Database import create_db_and_tables
import uvicorn

app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

app.mount("/Frontend", StaticFiles(directory="Frontend"), name="Frontend")

app.include_router(router)


if __name__=="__main__":
    uvicorn.run("main:app", host= "127.0.0.1", port= 8000, reload= True)