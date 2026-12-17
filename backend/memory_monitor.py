
import os
import time
import psutil
from datetime import datetime, timezone


def get_memory_snapshot():

    start_time = time.perf_counter()

    # Current SOMR Python process
    process = psutil.Process(os.getpid())

    process_memory = process.memory_info()

    # Complete system memory
    system_memory = psutil.virtual_memory()

    profile = {
        "data_type": "Memory Monitoring",

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "process_id": os.getpid(),

        # Process memory
        "process_rss_bytes": process_memory.rss,
        "process_vms_bytes": process_memory.vms,

        # System memory
        "total_ram_bytes": system_memory.total,
        "available_ram_bytes": system_memory.available,
        "used_ram_bytes": system_memory.used,
        "ram_usage_percentage": system_memory.percent
    }

    profile["monitoring_time_ms"] = round(
        (time.perf_counter() - start_time) * 1000,
        4
    )

    return profile
