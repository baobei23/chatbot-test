from pydantic import BaseModel

class ChatRequest(BaseModel):
    user_id: int
    question: str

class ChatResponse(BaseModel):
    answer: str

class IoTDataRequest(BaseModel):
    device_id: str
    transcript: str
    emotion_data: dict

class AnalysisResponse(BaseModel):
    summary: str


