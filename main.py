from fastapi import FastAPI
from app.routers import chatbot

app = FastAPI(
    title="Chatbot API for Moodle LMS",
    description="API untuk menangani interaksi chatbot dengan konteks database Moodle dan analisis data IoT.",
    version="1.0.0"
)

# Include router
app.include_router(chatbot.router)

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the Chatbot API!"}

