"""Blink-an-LED API for a Raspberry Pi 4, designed to be called by a Foundry OpenAPI tool.

Run on the Pi:  LED_API_KEY=... uvicorn led_blink.server:app --host 127.0.0.1 --port 8000
Expose it with an outbound HTTPS tunnel (see README.md). Set LED_FAKE=1 to run without GPIO.
"""
import hmac
import os
import threading
import time

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

MAX_TIMES = 10
MAX_ON_SECONDS = 1.0
LED_PIN = int(os.environ.get("LED_GPIO_PIN", "17"))  # BCM numbering

app = FastAPI(
    title="LED Blink API",
    version="1.0.0",
    servers=[{"url": os.environ.get("PUBLIC_BASE_URL", "https://example.invalid")}],
)
_lock = threading.Lock()  # one blink sequence at a time
_led = None


def get_led():
    global _led
    if _led is None:
        if os.environ.get("LED_FAKE") == "1":
            class _Fake:
                def on(self): print("LED on")
                def off(self): print("LED off")
            _led = _Fake()
        else:
            from gpiozero import LED
            _led = LED(LED_PIN)
    return _led


def require_key(x_api_key: str = Header(default="")):
    expected = os.environ.get("LED_API_KEY", "")
    if not expected or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="invalid api key")


class BlinkRequest(BaseModel):
    times: int = Field(3, ge=1, le=MAX_TIMES, description="Number of blinks (1-10).")
    on_seconds: float = Field(0.3, gt=0, le=MAX_ON_SECONDS, description="Seconds the LED stays on per blink (max 1).")
    off_seconds: float = Field(0.3, gt=0, le=MAX_ON_SECONDS, description="Seconds the LED stays off between blinks (max 1).")


class BlinkResponse(BaseModel):
    status: str
    blinks: int
    elapsed_seconds: float


@app.post("/blink", operation_id="blink_led", response_model=BlinkResponse,
          summary="Blink the physical LED", dependencies=[Depends(require_key)])
def blink(req: BlinkRequest) -> BlinkResponse:
    if not _lock.acquire(blocking=False):
        raise HTTPException(status_code=409, detail="LED is already blinking")
    try:
        led, start = get_led(), time.monotonic()
        for _ in range(req.times):
            led.on(); time.sleep(req.on_seconds)
            led.off(); time.sleep(req.off_seconds)
        return BlinkResponse(status="done", blinks=req.times, elapsed_seconds=round(time.monotonic() - start, 2))
    finally:
        _lock.release()
