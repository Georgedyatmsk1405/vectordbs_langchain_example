from langchain_gigachat import GigaChatEmbeddings
from config.config import settings

embedding_client = GigaChatEmbeddings(
    credentials=settings.OPENAPI_KEY, verify_ssl_certs=False
)
