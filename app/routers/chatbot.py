from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.schemas.chatbot import ChatRequest, ChatResponse, IoTDataRequest, AnalysisResponse
from app.services import llm_service
from app.database import get_db
from app.models.moodle import User, Assignment, AssignmentSubmission, UserEnrolment, Enrol, Course
import traceback

router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"]
)

@router.post("/chat", response_model=ChatResponse)
async def handle_chat(
    request: ChatRequest, 
    db: Session = Depends(get_db)
):
    """
    Endpoint eksperimental yang menghasilkan dan menjalankan kode query secara dinamis.
    **PERINGATAN: SANGAT TIDAK AMAN UNTUK PRODUKSI.**
    """
    context = ""
    try:
        user_id = request.user_id
        generated_code = await llm_service.generate_database_query_code(request.question, user_id)
        
        print("--- Kode yang Dihasilkan LLM ---")
        print(generated_code)
        print("---------------------------------")

        query_result = eval(generated_code, {
            "db": db,
            "user_id": user_id,
            "User": User, "Course": Course, "Assignment": Assignment,
            "AssignmentSubmission": AssignmentSubmission, "UserEnrolment": UserEnrolment,
            "Enrol": Enrol, "joinedload": joinedload
        })


        context = f"Data yang berhasil diambil dari database: {str(query_result)}"

    except Exception as e:
        print("---!!! ERROR SAAT EKSEKUSI KODE DINAMIS !!!---")
        traceback.print_exc()
        print("---------------------------------------------")
        context = f"Terjadi kesalahan saat mencoba mengambil data: {str(e)}. Mungkin pertanyaan Anda terlalu kompleks atau tidak dapat diinterpretasikan."


    final_prompt = f"""
    Anda adalah asisten AI yang sangat membantu untuk platform Moodle.
    Anda baru saja menjalankan sebuah query ke database untuk mendapatkan informasi.
    Gunakan konteks berisi hasil query di bawah ini untuk menjawab pertanyaan pengguna.
    Jika terjadi error, jelaskan dengan ramah apa yang mungkin salah.

    Konteks (Hasil Eksekusi Query):
    {context}

    Pertanyaan Awal Pengguna: "{request.question}"

    Jawaban Anda:
    """

    answer = await llm_service.get_llm_response(final_prompt)
    return ChatResponse(answer=answer)


@router.post("/analyze-iot", response_model=AnalysisResponse)
async def handle_iot_analysis(
    request: IoTDataRequest
):
    summary = await llm_service.analyze_iot_data(
        transcript=request.transcript,
        emotion_data=request.emotion_data
    )
    return AnalysisResponse(summary=summary)
