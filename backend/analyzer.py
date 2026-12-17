
import time
import uuid

def analyze_text(text):

    start = time.perf_counter()

    encoded = text.encode("utf-8")

    binary = " ".join(
        format(byte, "08b")
        for byte in encoded
    )

    profile = {
        "data_id": "DATA-" + str(uuid.uuid4())[:8],
        "data_type": "Text",
        "original_data": text,
        "encoding": "UTF-8",
        "character_count": len(text),
        "byte_size": len(encoded),
        "bit_size": len(encoded) * 8,
        "binary": binary,
        "ascii_compatible": all(
            ord(char) <= 127 for char in text
        )
    }

    profile["processing_time_ms"] = round(
        (time.perf_counter() - start) * 1000, 4
    )

    return profile
