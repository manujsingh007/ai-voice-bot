from fastapi import APIRouter, Request, Response, WebSocket
from twilio.rest import Client

from config.settings import settings
from src.telephony.audio_stream import handle_audio_stream
from src.telephony.twilio_handler import handle_incoming_call

router = APIRouter()


@router.get("/")
async def root() -> dict:
    return {"status": "ok", "message": "AI Voice Bot is running"}


@router.post("/voice")
async def voice_webhook(request: Request) -> Response:
    # Twilio posts call metadata here; we respond with TwiML
    twiml = handle_incoming_call()
    return Response(content=twiml, media_type="application/xml")


@router.post("/status")
async def status_callback() -> dict:
    return {"status": "received"}



@router.websocket("/ws/audio-stream")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await handle_audio_stream(websocket, None)


@router.post("/call-me")
async def call_me():
    """
    Triggers an outbound call from Twilio to your verified German number.
    """
    client = Client(
        settings.twilio_account_sid,
        settings.twilio_auth_token
    )

    call = client.calls.create(
        to="+4915737762856",  # 🔴 PUT YOUR REAL NUMBER HERE
        from_=settings.twilio_phone_number,
        url=f"{settings.public_base_url}/voice"
    )

    return {
        "message": "Calling you now",
        "call_sid": call.sid
    }