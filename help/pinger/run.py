#!/usr/bin/env python3

import json
import random
import time

EVENTS = (
    ("INFO", "Hello there!"),
    ("WARNING", "Something strange"),
    ("ERROR", "Ping failed"),
    ("ERROR", "Unexpected exception"),
)

while True:
    level, message = random.choice(EVENTS)
    print(json.dumps(
        {"service": "elk-homework-pinger", "level": level, "message": message},
        separators=(",", ":"),
    ), flush=True)
    time.sleep(1)
