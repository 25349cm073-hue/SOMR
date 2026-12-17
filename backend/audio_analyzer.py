
import os
import time
import uuid
import wave


def analyze_audio(file_path):

    start_time = time.perf_counter()

    if not os.path.exists(file_path):
        raise FileNotFoundError("Audio file not found")

    file_size = os.path.getsize(file_path)

    try:
        with wave.open(file_path, "rb") as audio:

            channels = audio.getnchannels()
            sample_width = audio.getsampwidth()
            sample_rate = audio.getframerate()
            frame_count = audio.getnframes()
            compression = audio.getcomptype()

            duration = frame_count / sample_rate if sample_rate else 0

            decoded_size = frame_count * channels * sample_width

            profile = {
                "data_id": "AUD-" + str(uuid.uuid4())[:8],
                "data_type": "Audio",
                "audio_format": "WAV",
                "file_size_bytes": file_size,
                "channels": channels,
                "sample_rate_hz": sample_rate,
                "sample_width_bytes": sample_width,
                "sample_width_bits": sample_width * 8,
                "frame_count": frame_count,
                "duration_seconds": round(duration, 4),
                "compression_type": compression,
                "decoded_audio_data_bytes": decoded_size,
                "decoded_audio_data_bits": decoded_size * 8
            }

    except (wave.Error, EOFError) as error:
        raise ValueError(
            f"Unable to analyze this WAV file: {error}"
        )

    profile["processing_time_ms"] = round(
        (time.perf_counter() - start_time) * 1000, 4
    )

    return profile
