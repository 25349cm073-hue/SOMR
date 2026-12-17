
import os
import time
import uuid
import cv2


def analyze_video(file_path):

    start_time = time.perf_counter()

    if not os.path.exists(file_path):
        raise FileNotFoundError("Video file not found")

    file_size = os.path.getsize(file_path)

    video = cv2.VideoCapture(file_path)

    if not video.isOpened():
        raise ValueError("Unable to open video file")

    try:
        width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = video.get(cv2.CAP_PROP_FPS)
        total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))

        duration = total_frames / fps if fps > 0 else 0

        channels = 3
        bytes_per_pixel = 1

        frame_data_bytes = (
            width * height * channels * bytes_per_pixel
        )

        estimated_total_frame_bytes = (
            frame_data_bytes * total_frames
        )

        profile = {
            "data_id": "VID-" + str(uuid.uuid4())[:8],
            "data_type": "Video",
            "video_format": os.path.splitext(file_path)[1].replace(".", "").upper(),
            "file_size_bytes": file_size,
            "width": width,
            "height": height,
            "fps": round(fps, 2),
            "total_frames": total_frames,
            "duration_seconds": round(duration, 4),
            "estimated_frame_data_bytes": frame_data_bytes,
            "estimated_total_frame_data_bytes": estimated_total_frame_bytes
        }

    finally:
        video.release()

    profile["processing_time_ms"] = round(
        (time.perf_counter() - start_time) * 1000, 4
    )

    return profile
