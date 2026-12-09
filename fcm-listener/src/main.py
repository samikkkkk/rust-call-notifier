

import os
from rustplus import FCMListener
import json
import requests
from loguru import logger

with open("src/rustplus.config.json", "r") as input_file:
    fcm_details = json.load(input_file)


class FCM(FCMListener):

    _first_skipped = False

    def on_notification(self, obj, notification, data_message):
        if not FCM._first_skipped:
            logger.info("Skipped a Stale Notification")
            FCM._first_skipped = True
            return

        data = notification if notification is not None else obj
        if not data:
            return

        channel = data.get("channelId")

        app_data = data.get("appData", [])
        body_str = None
        for item in app_data:
            if isinstance(item, dict) and item.get("key") == "body":
                body_str = item.get("value")
                break

        body_data = {}
        if body_str:
            try:
                body_data = json.loads(body_str)
            except json.JSONDecodeError:
                pass

        if channel == "alarm" or body_data.get("type") == "alarm":
            logger.info("Detected alarm, sendind notification...")
            requests.post(f"{os.getenv('API_URL')}/send_notification", timeout=5)



FCM(fcm_details).start()