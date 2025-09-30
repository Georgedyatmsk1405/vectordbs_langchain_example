import logging
from langchain_community.vectorstores import OpenSearchVectorSearch
from langchain.schema import Document
from opensearchpy._async.client import AsyncOpenSearch

from embeding_client import embedding_client

logger = logging.getLogger()
connector = AsyncOpenSearch()
INDEX_NAME = "your-index-name"


class VectorRepo:
    def __init__(self):
        # Инициализация асинхронного векторного хранилища
        self.vector_store = OpenSearchVectorSearch(
            opensearch_url="http://localhost:9200",
            index_name=INDEX_NAME,
            embedding_function=embedding_client,
            engine="faiss",
            space_type="cosinesimil",
            async_client=connector,
            use_ssl=False,  # Отключаем SSL для локальной разработки
            verify_certs=False,
        )
        self.config = {"text_for_saving": "text", "vector_field": "text_for_embedding_as_key"}

    async def bulk_create(self, **data):
        documents = [
            Document(
                page_content=obj["text_for_embedding_as_key"], metadata={"text": obj["text"]}
            )
            for obj in data["docs"]
        ]
        await self.vector_store.aadd_documents(
            documents, index_name=data["index_name"], **self.config
        )
