
import sqlite3
import os
import uuid
from datetime import datetime, timezone, timedelta

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "database",
    "somr.db"
)

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

def initialize_database():

    with sqlite3.connect(DB_PATH) as connection:

        # TEXT TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memory_profiles (
                data_id TEXT PRIMARY KEY,
                data_type TEXT,
                original_data TEXT,
                encoding TEXT,
                character_count INTEGER,
                byte_size INTEGER,
                bit_size INTEGER,
                binary TEXT,
                ascii_compatible INTEGER,
                processing_time_ms REAL
            )
        """)

        # IMAGE TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS image_profiles (
                data_id TEXT PRIMARY KEY,
                data_type TEXT,
                image_format TEXT,
                width INTEGER,
                height INTEGER,
                pixel_count INTEGER,
                color_mode TEXT,
                channels TEXT,
                channel_count INTEGER,
                original_file_size_bytes INTEGER,
                decoded_pixel_data_bytes INTEGER,
                decoded_pixel_data_bits INTEGER,
                processing_time_ms REAL
            )
        """)

        # AUDIO TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS audio_profiles (
                data_id TEXT PRIMARY KEY,
                data_type TEXT,
                audio_format TEXT,
                file_size_bytes INTEGER,
                channels INTEGER,
                sample_rate_hz INTEGER,
                sample_width_bytes INTEGER,
                sample_width_bits INTEGER,
                frame_count INTEGER,
                duration_seconds REAL,
                compression_type TEXT,
                decoded_audio_data_bytes INTEGER,
                decoded_audio_data_bits INTEGER,
                processing_time_ms REAL
            )
        """)

        # VIDEO TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS video_profiles (
                data_id TEXT PRIMARY KEY,
                data_type TEXT,
                video_format TEXT,
                file_size_bytes INTEGER,
                width INTEGER,
                height INTEGER,
                fps REAL,
                total_frames INTEGER,
                duration_seconds REAL,
                estimated_frame_data_bytes INTEGER,
                estimated_total_frame_data_bytes INTEGER,
                processing_time_ms REAL
            )
        """)

        # MEMORY MONITORING TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memory_snapshots (
                snapshot_id TEXT PRIMARY KEY,
                data_type TEXT,
                timestamp TEXT,
                process_id INTEGER,
                process_rss_bytes INTEGER,
                process_vms_bytes INTEGER,
                total_ram_bytes INTEGER,
                available_ram_bytes INTEGER,
                used_ram_bytes INTEGER,
                ram_usage_percentage REAL,
                monitoring_time_ms REAL
            )
        """)

        # HOT / WARM / COLD ACCESS TRACKING TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memory_access_tracking (
                data_id TEXT PRIMARY KEY,
                data_type TEXT NOT NULL,
                access_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                last_accessed_at TEXT NOT NULL,
                memory_classification TEXT NOT NULL
            )
        """)


# ==================================================
# TEXT DATABASE FUNCTIONS
# ==================================================

def save_profile(profile):

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO memory_profiles VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            profile["data_id"],
            profile["data_type"],
            profile["original_data"],
            profile["encoding"],
            profile["character_count"],
            profile["byte_size"],
            profile["bit_size"],
            profile["binary"],
            int(profile["ascii_compatible"]),
            profile["processing_time_ms"]
        ))


def get_all_profiles():

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT * FROM memory_profiles
            ORDER BY rowid DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_profile_by_id(data_id):

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            "SELECT * FROM memory_profiles WHERE data_id = ?",
            (data_id,)
        )

        record = cursor.fetchone()

    if record:
        record_data_access(data_id, "Text")
        return dict(record)

    return None


# ==================================================
# IMAGE DATABASE FUNCTIONS
# ==================================================

def save_image_profile(profile):

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO image_profiles VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            profile["data_id"],
            profile["data_type"],
            profile["image_format"],
            profile["width"],
            profile["height"],
            profile["pixel_count"],
            profile["color_mode"],
            ",".join(profile["channels"]),
            profile["channel_count"],
            profile["original_file_size_bytes"],
            profile["decoded_pixel_data_bytes"],
            profile["decoded_pixel_data_bits"],
            profile["processing_time_ms"]
        ))


def get_all_image_profiles():

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT * FROM image_profiles
            ORDER BY rowid DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_image_profile_by_id(data_id):

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            "SELECT * FROM image_profiles WHERE data_id = ?",
            (data_id,)
        )

        record = cursor.fetchone()

    if record:
        record_data_access(data_id, "Image")
        return dict(record)

    return None


# ==================================================
# AUDIO DATABASE FUNCTIONS
# ==================================================

def save_audio_profile(profile):

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO audio_profiles VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            profile["data_id"],
            profile["data_type"],
            profile["audio_format"],
            profile["file_size_bytes"],
            profile["channels"],
            profile["sample_rate_hz"],
            profile["sample_width_bytes"],
            profile["sample_width_bits"],
            profile["frame_count"],
            profile["duration_seconds"],
            profile["compression_type"],
            profile["decoded_audio_data_bytes"],
            profile["decoded_audio_data_bits"],
            profile["processing_time_ms"]
        ))


def get_all_audio_profiles():

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT * FROM audio_profiles
            ORDER BY rowid DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_audio_profile_by_id(data_id):

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            "SELECT * FROM audio_profiles WHERE data_id = ?",
            (data_id,)
        )

        record = cursor.fetchone()

    if record:
        record_data_access(data_id, "Audio")
        return dict(record)

    return None


# ==================================================
# VIDEO DATABASE FUNCTIONS
# ==================================================

def save_video_profile(profile):

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO video_profiles VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            profile["data_id"],
            profile["data_type"],
            profile["video_format"],
            profile["file_size_bytes"],
            profile["width"],
            profile["height"],
            profile["fps"],
            profile["total_frames"],
            profile["duration_seconds"],
            profile["estimated_frame_data_bytes"],
            profile["estimated_total_frame_data_bytes"],
            profile["processing_time_ms"]
        ))


def get_all_video_profiles():

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT * FROM video_profiles
            ORDER BY rowid DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_video_profile_by_id(data_id):

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            "SELECT * FROM video_profiles WHERE data_id = ?",
            (data_id,)
        )

        record = cursor.fetchone()

    if record:
        record_data_access(data_id, "Video")
        return dict(record)

    return None


# ==================================================
# MEMORY MONITORING DATABASE FUNCTIONS
# ==================================================

def save_memory_snapshot(profile):

    snapshot_id = "MEM-" + str(uuid.uuid4())[:8]

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO memory_snapshots VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            snapshot_id,
            profile["data_type"],
            profile["timestamp"],
            profile["process_id"],
            profile["process_rss_bytes"],
            profile["process_vms_bytes"],
            profile["total_ram_bytes"],
            profile["available_ram_bytes"],
            profile["used_ram_bytes"],
            profile["ram_usage_percentage"],
            profile["monitoring_time_ms"]
        ))

    return snapshot_id


def get_all_memory_snapshots():

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT * FROM memory_snapshots
            ORDER BY rowid DESC
        """)

        return [dict(row) for row in cursor.fetchall()]


def get_memory_snapshot_by_id(snapshot_id):

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            "SELECT * FROM memory_snapshots WHERE snapshot_id = ?",
            (snapshot_id,)
        )

        record = cursor.fetchone()

        return dict(record) if record else None


# ==================================================
# INITIALIZE DATABASE
# ==================================================

initialize_database()

# ==================================================
# HOT / WARM / COLD MEMORY CLASSIFICATION
# ==================================================

def classify_memory(access_count, last_accessed_at):
    """Return a logical memory category based on access count and recency.

    Prototype rules:
    HOT: 5 or more accesses and last access within 24 hours.
    WARM: 2 or more accesses and last access within 7 days.
    COLD: all other cases.
    """
    try:
        last_access = datetime.fromisoformat(last_accessed_at)
        if last_access.tzinfo is None:
            last_access = last_access.replace(tzinfo=timezone.utc)
        age = datetime.now(timezone.utc) - last_access
    except (TypeError, ValueError):
        return "COLD"

    if access_count >= 5 and age <= timedelta(hours=24):
        return "HOT"
    if access_count >= 2 and age <= timedelta(days=7):
        return "WARM"
    return "COLD"


def record_data_access(data_id, data_type):
    """Record one successful access to an existing Text/Image/Audio/Video item."""
    table_map = {
        "Text": ("memory_profiles", "data_id"),
        "Image": ("image_profiles", "data_id"),
        "Audio": ("audio_profiles", "data_id"),
        "Video": ("video_profiles", "data_id"),
    }

    if data_type not in table_map:
        raise ValueError("Unsupported data_type. Use Text, Image, Audio, or Video.")

    table_name, id_column = table_map[data_type]
    now = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:
        exists = connection.execute(
            f"SELECT 1 FROM {table_name} WHERE {id_column} = ?",
            (data_id,)
        ).fetchone()

        if not exists:
            return None

        current = connection.execute(
            "SELECT access_count FROM memory_access_tracking WHERE data_id = ?",
            (data_id,)
        ).fetchone()
        new_count = (current[0] if current else 0) + 1
        category = classify_memory(new_count, now)

        connection.execute("""
            INSERT INTO memory_access_tracking
                (data_id, data_type, access_count, created_at,
                 last_accessed_at, memory_classification)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(data_id) DO UPDATE SET
                data_type = excluded.data_type,
                access_count = excluded.access_count,
                last_accessed_at = excluded.last_accessed_at,
                memory_classification = excluded.memory_classification
        """, (data_id, data_type, new_count, now, now, category))

        return {
            "data_id": data_id,
            "data_type": data_type,
            "access_count": new_count,
            "last_accessed_at": now,
            "memory_classification": category
        }


def get_memory_classification_by_id(data_id):
    """Get the latest classification for one tracked data item."""
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT * FROM memory_access_tracking WHERE data_id = ?",
            (data_id,)
        ).fetchone()

    if not row:
        return None

    result = dict(row)
    # Re-evaluate the category as time passes, even if there was no new access.
    result["memory_classification"] = classify_memory(
        result["access_count"], result["last_accessed_at"]
    )
    return result


def get_all_memory_classifications():
    """Get all tracked items with categories recalculated for the current time."""
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM memory_access_tracking ORDER BY last_accessed_at DESC"
        ).fetchall()

    results = []
    for row in rows:
        item = dict(row)
        item["memory_classification"] = classify_memory(
            item["access_count"], item["last_accessed_at"]
        )
        results.append(item)
    return results

