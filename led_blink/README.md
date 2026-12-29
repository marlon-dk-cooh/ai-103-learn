# LED blink tool for a Foundry agent (Raspberry Pi 4)

Foundry calls OpenAPI tools from the cloud, so the API must be reachable over public HTTPS.
The Pi runs the API; an outbound tunnel gives it a public URL. The API is protected by an API key
(Foundry project connection) and caps blinks at 10, 1 s per phase.

## Wiring
GPIO17 (physical pin 11) -> 330 ohm resistor -> LED anode; LED cathode -> GND (pin 9). Change with `LED_GPIO_PIN`.

## On the Pi
```bash
pip install fastapi uvicorn gpiozero
export LED_API_KEY=$(openssl rand -hex 24)   # keep it, you need it for the Foundry connection
export PUBLIC_BASE_URL=https://<your-tunnel-hostname>
uvicorn led_blink.server:app --host 127.0.0.1 --port 8000
# local check without hardware: LED_FAKE=1
curl -X POST localhost:8000/blink -H "x-api-key: $LED_API_KEY" -H 'content-type: application/json' -d '{"times":3}'
```
Tunnel (pick one): Cloudflare Tunnel (`cloudflared tunnel --url http://localhost:8000`), or ngrok. Put the
resulting `https://` host in `servers[0].url` of `openapi.json`.

## In Foundry
1. Project > Connections: create a custom-keys/API-key connection with key `x-api-key` and your `LED_API_KEY` value.
2. `export FOUNDRY_PROJECT_ENDPOINT=... FOUNDRY_MODEL_DEPLOYMENT_NAME=... OPENAPI_CONNECTION_ID=<full ARM id>`
3. `python led_blink/create_agent.py`

Notes: every operation needs an `operationId` (letters, `-`, `_`); the spec needs `securitySchemes` + `security`
matching the connection key name, otherwise the key is not sent.
Docs: https://learn.microsoft.com/azure/foundry/agents/how-to/tools/openapi
