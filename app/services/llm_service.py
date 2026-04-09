"""LLM-backed generation helpers."""

from collections.abc import Iterator

from openai import OpenAI

from app.core.config import Settings


def iter_business_idea_stream(client: OpenAI, settings: Settings) -> Iterator[str]:
    """
    Yield plain-text chunks from a streamed chat completion for one business idea.

    Args:
        client: OpenAI-compatible client (e.g. OpenRouter).
        settings: Application settings including model id.

    Yields:
        Non-empty text fragments from the model stream.
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant that generates creative and unique business "
                "ideas involving AI Agents. Your provide clear action and profitable business "
                "idea for the user. Provide clear heading and subheading for the business idea."
            ),
        },
        {
            "role": "user",
            "content": "Come up with a creative and unique business idea involving AI Agents.",
        },
    ]
    stream = client.chat.completions.create(
        model=settings.openrouter_model,
        messages=messages,
        temperature=0.8,
        stream=True,
    )
    for chunk in stream:
        content = chunk.choices[0].delta.content
        if content:
            yield content