"""Helpers from notebooks/1-genai-chat-app.ipynb (Develop a genAI chat app with Foundry).

The notebook asks GPT, Claude and Grok the same question through Foundry and prints
each answer's id, tokens and status. These helpers hold that logic so it can be tested
without keys: every function takes a client or a response, and none calls Azure itself.
"""

SOLAR_AGENT_INSTRUCTIONS = """
# System instructions.
You are an expert in solar power projects, recommending to clients who do have a low-mild expertise in the field of PV development. 

## Answer questions about:

* PV module quality
* Lifecycle
* Technical aspects for electrical engineers and PV installers.

## Tools.
* You can use Web Search for extra information that is not present in knowledge base or agent cannot answer by itself in an exact way.
* Use Foundry IQ tool for grounding responses respect to defined in system instructions. Our knowledge base compiles PV module data sheets.
"""


def instructions_without_tools(instructions: str = SOLAR_AGENT_INSTRUCTIONS) -> str:
    """Same instructions as the agent, without the "Tools" section (sections 1.2 and 1.3)."""
    return instructions.split("## Tools.")[0].strip()


def ask_responses_api(client, model: str, instructions: str, question: str):
    """Sections 1.1 (GPT) and 1.3 (Grok): both use the OpenAI Responses API."""
    return client.responses.create(model=model, instructions=instructions, input=question)


def ask_claude(client, model: str, system: str, question: str, max_tokens: int = 16000):
    """Section 1.2: Claude uses the Messages API, where max_tokens is required."""
    return client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": question}],
    )


def summarize_responses_api(response) -> dict:
    """Id, tokens, status and text of a GPT or Grok answer, as the notebook prints them."""
    return {
        "id": response.id,
        "tokens": response.usage.total_tokens,
        "status": response.status,
        "text": response.output_text,
    }


def summarize_claude(response) -> dict:
    """Claude has no total_tokens or status: add the token counts and use stop_reason."""
    return {
        "id": response.id,
        "tokens": response.usage.input_tokens + response.usage.output_tokens,
        "status": response.stop_reason,
        "text": "".join(block.text for block in response.content if block.type == "text"),
    }
