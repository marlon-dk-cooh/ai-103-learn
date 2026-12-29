"""Create a Foundry prompt agent that can blink the LED, then ask it to blink.

Env: FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL_DEPLOYMENT_NAME, OPENAPI_CONNECTION_ID
(OPENAPI_CONNECTION_ID = full ARM id of a project connection whose key name is `x-api-key`).
"""
import json
import os
from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    OpenApiFunctionDefinition,
    OpenApiProjectConnectionAuthDetails,
    OpenApiProjectConnectionSecurityScheme,
    OpenApiTool,
    PromptAgentDefinition,
)
from azure.identity import DefaultAzureCredential

spec = json.loads((Path(__file__).parent / "openapi.json").read_text())
tool = OpenApiTool(
    openapi=OpenApiFunctionDefinition(
        name="led_blink",
        spec=spec,
        description="Blink a physical LED connected to a Raspberry Pi.",
        auth=OpenApiProjectConnectionAuthDetails(
            security_scheme=OpenApiProjectConnectionSecurityScheme(
                project_connection_id=os.environ["OPENAPI_CONNECTION_ID"]
            )
        ),
    )
)

with AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    agent = project.agents.create_version(
        agent_name="led-blinker",
        definition=PromptAgentDefinition(
            model=os.environ["FOUNDRY_MODEL_DEPLOYMENT_NAME"],
            instructions="You control a physical LED. Use the blink_led tool when asked to blink it.",
            tools=[tool],
        ),
    )
    with project.get_openai_client(agent_name=agent.name) as openai:
        print(openai.responses.create(input="Blink the LED 4 times, quickly.").output_text)
