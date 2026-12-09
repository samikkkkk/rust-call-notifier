import asyncio
import os

from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI, Request, status

from fastapi.responses import JSONResponse
from pyrogram import Client
from pyrogram.errors.exceptions.forbidden_403 import UserPrivacyRestricted
from pyrogram.connection import MTProxy

from pytgcalls.exceptions import CallBusy
from pytgcalls import PyTgCalls

from dotenv import load_dotenv

from loguru import logger

from config import settings


async def do_notification(call_py: PyTgCalls, request: Request, app_tg: Client):
    is_notification_active = request.app.state.is_notification_active

    if not is_notification_active:
        try:
            await app_tg.resolve_peer(settings.TARGET_USERNAME)

            request.app.state.is_notification_active = True

            await call_py.play(
                settings.TARGET_ID,
                'http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4',
            )
            logger.info("Notification sended")

        except CallBusy:
            logger.warning("User is busy (maybe declined call)")
            request.app.state.is_notification_active = False

        except UserPrivacyRestricted:
            await app_tg.send_message(settings.TARGET_ID, "RAID ALARM")
            logger.error("User's privacy is restricted - unable to notify user via call'")

            request.app.state.is_notification_active = False

        except Exception as e:
            logger.error(f"Error during call: {e}")
        finally:
            request.app.state.is_notification_active = False
    

@asynccontextmanager
async def lifespan(app_fastapi: FastAPI):
    load_dotenv()

    if settings.ENABLE_PROXY:
        app_tg = Client(
            name="notificator",
            api_id=settings.API_ID,
            api_hash=settings.API_HASH,        

            lang_code="ru",
            system_lang_code="ru-RU",
            session_string=settings.SESSION_STRING,
            proxy=MTProxy(
                hostname=settings.PROXY_SERVER, # type: ignore
                port=settings.PROXY_PORT, # type: ignore
                secret=bytes.fromhex(settings.PROXY_SECRET) # type: ignore
            )
        )
    else:
        app_tg = Client(
            name="notificator",
            api_id=settings.API_ID,
            api_hash=settings.API_HASH,        
            lang_code="ru",
            system_lang_code="ru-RU",
            session_string=settings.SESSION_STRING
        )
    call_py = PyTgCalls(app_tg)

    app_fastapi.state.call_py = call_py
    app_fastapi.state.app_tg = app_tg
    app_fastapi.state.is_notification_active = False

    logger.info("Starting UserBot")
    await call_py.start()


    yield
    
    logger.info("Stopping UserBot")

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"status": True}

@app.post("/send_notification")
async def send_notification(req: Request, background_tasks: BackgroundTasks):
    logger.info("Notification request received")

    app_tg = req.app.state.app_tg
    call_py = req.app.state.call_py
    
    background_tasks.add_task(do_notification, call_py, req, app_tg)
    return JSONResponse(
        status_code=status.HTTP_202_ACCEPTED,
        content={"status": True, "message": ""}
    )
