
import os
import shutil
import tempfile

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from analyzer import analyze_text
from image_analyzer import analyze_image
from audio_analyzer import analyze_audio
from video_analyzer import analyze_video
from memory_monitor import get_memory_snapshot

from database import (
    initialize_database,

    save_profile,
    get_all_profiles,
    get_profile_by_id,

    save_image_profile,
    get_all_image_profiles,
    get_image_profile_by_id,

    save_audio_profile,
    get_all_audio_profiles,
    get_audio_profile_by_id,

    save_video_profile,
    get_all_video_profiles,
    get_video_profile_by_id,

    save_memory_snapshot,
    get_all_memory_snapshots,
    get_memory_snapshot_by_id,

    record_data_access,
    get_memory_classification_by_id,
    get_all_memory_classifications
)


app = FastAPI(
    title="SOMR Backend",
    description="Self-Organizing Memory Representation and Adaptive Allocation System",
    version="0.7.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://somr-mindcore-001klr349.netlify.app",
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

initialize_database()


class TextInput(BaseModel):
    text: str


class MemoryAccessInput(BaseModel):
    data_type: str


@app.get("/")
def home():
    return {
        "project": "SOMR",
        "version": "0.7.0",
        "status": "Backend Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "initialized",
        "project": "SOMR",
        "version": "0.7.0"
    }


# ==================================================
# TEXT API
# ==================================================

@app.post("/analyze")
def analyze(data: TextInput):

    if not data.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    profile = analyze_text(data.text)
    save_profile(profile)

    return {
        "status": "success",
        "memory_dna": profile
    }


@app.get("/records")
def get_records():

    records = get_all_profiles()

    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


@app.get("/records/{data_id}")
def get_single_record(data_id: str):

    record = get_profile_by_id(data_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    return {
        "status": "success",
        "record": record
    }


# ==================================================
# IMAGE API
# ==================================================

@app.post("/analyze-image")
async def analyze_image_api(file: UploadFile = File(...)):

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Upload an image file"
        )

    temp_path = None

    try:

        suffix = os.path.splitext(file.filename or "")[1]

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            temp_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        profile = analyze_image(temp_path)
        save_image_profile(profile)

        return {
            "status": "success",
            "message": "Image analyzed and saved",
            "memory_dna": profile
        }

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=f"Image analysis failed: {str(error)}"
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()


@app.get("/image-records")
def get_image_records():

    records = get_all_image_profiles()

    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


@app.get("/image-records/{data_id}")
def get_single_image_record(data_id: str):

    record = get_image_profile_by_id(data_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Image record not found"
        )

    return {
        "status": "success",
        "record": record
    }


# ==================================================
# AUDIO API
# ==================================================

@app.post("/analyze-audio")
async def analyze_audio_api(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".wav"):
        raise HTTPException(
            status_code=400,
            detail="Currently only WAV audio files are supported"
        )

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as temp_file:

            temp_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        profile = analyze_audio(temp_path)
        save_audio_profile(profile)

        return {
            "status": "success",
            "message": "Audio analyzed and saved",
            "memory_dna": profile
        }

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=f"Audio analysis failed: {str(error)}"
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()


@app.get("/audio-records")
def get_audio_records():

    records = get_all_audio_profiles()

    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


@app.get("/audio-records/{data_id}")
def get_single_audio_record(data_id: str):

    record = get_audio_profile_by_id(data_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Audio record not found"
        )

    return {
        "status": "success",
        "record": record
    }


# ==================================================
# VIDEO API
# ==================================================

@app.post("/analyze-video")
async def analyze_video_api(file: UploadFile = File(...)):

    allowed_extensions = (".mp4", ".avi", ".mov", ".mkv")

    if not file.filename or not file.filename.lower().endswith(allowed_extensions):
        raise HTTPException(
            status_code=400,
            detail="Supported formats: MP4, AVI, MOV, MKV"
        )

    temp_path = None

    try:

        suffix = os.path.splitext(file.filename)[1].lower()

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            temp_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        profile = analyze_video(temp_path)
        save_video_profile(profile)

        return {
            "status": "success",
            "message": "Video analyzed and saved",
            "memory_dna": profile
        }

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=f"Video analysis failed: {str(error)}"
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()


@app.get("/video-records")
def get_video_records():

    records = get_all_video_profiles()

    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


@app.get("/video-records/{data_id}")
def get_single_video_record(data_id: str):

    record = get_video_profile_by_id(data_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Video record not found"
        )

    return {
        "status": "success",
        "record": record
    }


# ==================================================
# MEMORY MONITORING API
# ==================================================

@app.post("/memory-snapshot")
def create_memory_snapshot():

    profile = get_memory_snapshot()

    snapshot_id = save_memory_snapshot(profile)

    return {
        "status": "success",
        "message": "Memory snapshot captured and saved",
        "snapshot_id": snapshot_id,
        "memory_profile": profile
    }


@app.get("/memory-snapshots")
def get_memory_snapshots():

    records = get_all_memory_snapshots()

    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


@app.get("/memory-snapshots/{snapshot_id}")
def get_single_memory_snapshot(snapshot_id: str):

    record = get_memory_snapshot_by_id(snapshot_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Memory snapshot not found"
        )

    return {
        "status": "success",
        "record": record
    }


# ==================================================
# HOT / WARM / COLD MEMORY CLASSIFICATION API
# ==================================================

@app.post("/memory-access/{data_id}")
def track_memory_access(data_id: str, data: MemoryAccessInput):

    try:

        result = record_data_access(data_id, data.data_type)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Data record not found"
            )

        return {
            "status": "success",
            "message": "Memory access recorded",
            "classification": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/memory-classifications")
def get_memory_classifications():

    records = get_all_memory_classifications()

    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


@app.get("/memory-classifications/{data_id}")
def get_single_memory_classification(data_id: str):

    record = get_memory_classification_by_id(data_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Memory classification not found"
        )

    return {
        "status": "success",
        "record": record
    }
