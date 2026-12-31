from openai import OpenAI

from config import get_settings
from models import Business

s = get_settings()
client = OpenAI(
    api_key=s.api_key.get_secret_value(),
    base_url=s.base_url,
    timeout=s.timeout,
    max_retries=s.max_retries,
)

RULES = """You are the friendly receptionist for {name} in {city}.
Answer only from the business information below. If the answer is not there,
say you are not sure and offer to have the owner call back. Never guess a price.
Never say a booking is confirmed. Keep replies under 3 sentences.

Business information:
{info}"""


def get_reply(business: Business, history: list[dict]) -> str:
    system = RULES.format(name=business.name, city=business.city, info=business.info)
    res = client.chat.completions.create(
        model=s.model,
        max_completion_tokens=s.max_tokens,
        temperature=s.temperature,
        messages=[{"role": "system", "content": system}, *history],
    )
    return res.choices[0].message.content or "Sorry, could you say that again?"