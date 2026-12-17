
import os
import time
import uuid

from PIL import Image


def analyze_image(file_path):

    start_time = time.perf_counter()

    if not os.path.exists(file_path):
        raise FileNotFoundError("Image file not found")

    file_size = os.path.getsize(file_path)

    with Image.open(file_path) as img:

        img.load()

        width, height = img.size
        image_format = img.format
        color_mode = img.mode

        pixel_count = width * height

        bytes_per_pixel = len(img.getbands())

        decoded_size = pixel_count * bytes_per_pixel

        profile = {
            "data_id": "IMG-" + str(uuid.uuid4())[:8],
            "data_type": "Image",
            "image_format": image_format,
            "width": width,
            "height": height,
            "pixel_count": pixel_count,
            "color_mode": color_mode,
            "channels": list(img.getbands()),
            "channel_count": bytes_per_pixel,
            "original_file_size_bytes": file_size,
            "decoded_pixel_data_bytes": decoded_size,
            "decoded_pixel_data_bits": decoded_size * 8,
        }

    profile["processing_time_ms"] = round(
        (time.perf_counter() - start_time) * 1000, 4
    )

    return profile
