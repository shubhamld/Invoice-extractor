import logfire  # type: ignore[import-untyped]
from app.config import settings
from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.messages import BinaryContent
from app.agent.prompt import system_prompt_v2
from app.schema.invoice import Invoice
from app.agent.tools import convert_to_dollars

logfire.configure()
logfire.instrument_pydantic_ai()

model = GoogleModel(
    model_name=settings.model_name
)

agent = Agent(
    model=model,
    output_type=Invoice,
    system_prompt=system_prompt_v2,
    tools=[convert_to_dollars]
)


async def extract_invoice(image_bytes: bytes) -> Invoice:
    result = await agent.run([
        BinaryContent(data=image_bytes, media_type="image/png"),
        "Extract all invoice data from this image.",
    ])
    return result.output

