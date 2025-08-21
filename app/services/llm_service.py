import httpx
import json
from app.config import settings

async def _call_llm(messages: list, is_json_output: bool = False) -> str:
    """Fungsi pembantu untuk memanggil API OpenRouter."""
    json_payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": messages,
    }


    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.OPENROUTER_API_KEY}"},
                json=json_payload,
                timeout=45.0
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            print(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            return "Maaf, terjadi kesalahan saat menghubungi layanan AI."
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return "Maaf, terjadi kesalahan yang tidak terduga."

async def get_llm_response(prompt: str) -> str:
    """Mengirim prompt untuk mendapatkan jawaban bahasa natural."""
    return await _call_llm([{"role": "user", "content": prompt}])

async def generate_database_query_code(question: str, user_id: int) -> str:

    schema_context = """
    TABLE mdl_course_categories (
        id BIGINT PRIMARY KEY,
        name VARCHAR(255), -- Nama kategori kursus, contoh: 'Sains & Teknologi'
        description LONGTEXT,
        parent BIGINT -- ID dari kategori induk, untuk membuat struktur hierarki. 0 jika tidak memiliki induk.
    );

    TABLE mdl_course (
        id BIGINT PRIMARY KEY,
        category BIGINT, -- Foreign key ke mdl_course_categories.id
        fullname VARCHAR(254), -- Nama lengkap kursus, contoh: 'Fisika Dasar'
        shortname VARCHAR(100), -- Nama pendek unik untuk kursus, contoh: 'FIS101'
        summary LONGTEXT, -- Deskripsi atau ringkasan kursus
        startdate BIGINT, -- Waktu mulai kursus (timestamp)
        visible TINYINT(1) -- Status keterlihatan kursus (1 = terlihat)
    );

    TABLE mdl_user (
        id BIGINT PRIMARY KEY,
        username VARCHAR(100),
        password VARCHAR(255),
        firstname VARCHAR(100),
        lastname VARCHAR(100),
        email VARCHAR(100),
        city VARCHAR(120),
        country VARCHAR(2),
        confirmed TINYINT(1) -- Status konfirmasi akun pengguna
    );

    TABLE mdl_role (
        id BIGINT PRIMARY KEY,
        name VARCHAR(255),
        shortname VARCHAR(100) -- Nama pendek untuk peran, contoh: 'student', 'editingteacher'
    );

    TABLE mdl_enrol (
        id BIGINT PRIMARY KEY,
        enrol VARCHAR(20), -- Metode pendaftaran, contoh: 'manual', 'self'
        courseid BIGINT, -- Foreign key ke mdl_course.id, menunjukkan kursus mana yang pendaftarannya diatur
        roleid BIGINT -- Peran default untuk metode pendaftaran ini, foreign key ke mdl_role.id
    );

    TABLE mdl_user_enrolments (
        id BIGINT PRIMARY KEY,
        enrolid BIGINT, -- Foreign key ke mdl_enrol.id, ini adalah link ke metode pendaftaran di kursus tertentu
        userid BIGINT, -- Foreign key ke mdl_user.id, menunjukkan pengguna yang terdaftar
        timestart BIGINT,
        timeend BIGINT
    );

    TABLE mdl_context (
        id BIGINT PRIMARY KEY,
        contextlevel BIGINT, -- Level konteks (50 = course, 30 = user, 40 = course category, etc.)
        instanceid BIGINT -- ID dari instansi terkait, contoh: jika contextlevel=50, maka instanceid adalah id dari mdl_course
    );

    TABLE mdl_role_assignments (
        id BIGINT PRIMARY KEY,
        roleid BIGINT, -- Foreign key ke mdl_role.id
        contextid BIGINT, -- Foreign key ke mdl_context.id, menentukan di mana peran ini berlaku (misal dalam sebuah kursus)
        userid BIGINT -- Foreign key ke mdl_user.id, pengguna yang diberi peran
    );

    TABLE mdl_cohort (
        id BIGINT PRIMARY KEY,
        contextid BIGINT, -- Foreign key ke mdl_context.id
        name VARCHAR(254), -- Nama cohort, contoh: 'Angkatan 2024'
        idnumber VARCHAR(100) -- ID unik untuk cohort
    );

    TABLE mdl_cohort_members (
        id BIGINT PRIMARY KEY,
        cohortid BIGINT, -- Foreign key ke mdl_cohort.id
        userid BIGINT, -- Foreign key ke mdl_user.id
        timeadded BIGINT
    );
    """

    system_prompt = f"""
    Anda adalah chatbot yang bertugas membantu pengguna untuk mengakses data dari database Moodle.
    Gunakan model SQLAlchemy

    Skema yang bisa Anda gunakan:
    {schema_context}

    Contoh:
    Pertanyaan: "siapa saja di kelas Social?"
    db.query(User).join(UserEnrolment, User.id == UserEnrolment.userid).join(Enrol, UserEnrolment.enrolid == Enrol.id).join(Course, Enrol.courseid == Course.id).filter(Course.fullname.ilike('%Social%')).all()

    Pertanyaan: "tugas apa saja yang belum saya kerjakan?"
    db.query(Assignment).options(joinedload(Assignment.course_rel)).filter(Assignment.id.notin_([sub.assignment for sub in db.query(AssignmentSubmission.assignment).filter(AssignmentSubmission.userid == user_id).all()])).all()
    
    Pertanyaan: "siapa nama lengkap saya?"
    db.query(User).filter(User.id == user_id).first()
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"user_id = {user_id}\nPertanyaan: \"{question}\""}
    ]
    

    generated_code = await _call_llm(messages)
    return generated_code.strip().replace("```python", "").replace("```", "")


async def analyze_iot_data(transcript: str, emotion_data: dict) -> str:
    """Membuat prompt khusus untuk menganalisis data IoT dan mengirimkannya ke LLM."""
    prompt = f"Analisis data berikut: Transkrip: \"{transcript}\", Emosi: {emotion_data}. Berikan kesimpulan singkat."
    return await get_llm_response(prompt)