import os
import asyncio
from pyrogram import Client
from dotenv import load_dotenv
load_dotenv()

api_id_str = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")

if not api_id_str or not API_HASH:
    raise ValueError("Переменные окружения API_ID и API_HASH не заданы!")

API_ID = int(api_id_str)

async def main():
    async with Client("my_account", api_id=API_ID, api_hash=API_HASH, in_memory=True) as app:
        session_string = await app.export_session_string()
        print("\nВаша строка сессии:\n")
        print(session_string)

if __name__ == "__main__":
    asyncio.run(main())
