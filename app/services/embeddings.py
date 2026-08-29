import openai
from app.core.config import settings

client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def get_embedding(text: str) -> list[float]:
    """
    Generates a 1536-dimensional embedding vector for given text
    using text-embedding-3-small.
    """
    clean_text = text.replace("\n", " ").strip()
    response = await client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=[clean_text]
    )
    return response.data[0].embedding