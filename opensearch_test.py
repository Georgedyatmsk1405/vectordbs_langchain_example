import time

from langchain.schema import Document
from typing import List
from langchain_community.vectorstores import OpenSearchVectorSearch
from embeding_client import embedding_client
import asyncio
from opensearchpy._async.client import AsyncOpenSearch
from opensearchpy import OpenSearch
from config.opensearch.config import opensearch_settings

os = OpenSearch(
    hosts=[{"host": opensearch_settings.HOST, "port": opensearch_settings.PORT}],
    http_auth=(opensearch_settings.ADMIN_USER, opensearch_settings.ADMIN_PASSWORD),
    use_ssl=False,
    verify_certs=False,
)


connector = AsyncOpenSearch(
    {
        "hosts": [{"host": opensearch_settings.HOST, "port": opensearch_settings.PORT}],
        "http_auth": (
            opensearch_settings.ADMIN_USER,
            opensearch_settings.ADMIN_PASSWORD,
        ),
    }
)

INDEX_NAME = "your-index-name"


class OpenSearchManager:
    def __init__(self, vector_store):
        self.vector_store = vector_store

    async def add_documents_to_opensearch(
        self, documents: List[Document], batch_size: int = 500
    ) -> None:
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            print(
                f"Обработка батча {i // batch_size + 1}/{(len(documents) - 1) // batch_size + 1}"
            )
            await self.vector_store.aadd_documents(batch)

    async def search_similar_documents(
        self,
        query: str,
        k: int = 4,
    ) -> List[Document]:
        old = time.time()
        results = await self.vector_store.asimilarity_search(
            query=query,
            k=k,
        )
        print(f"seconds = {time.time() - old}")
        return results


# Пример использования
async def main():
    # Инициализация вашего vector_store (как в вашем примере)
    vector_store = OpenSearchVectorSearch(
        opensearch_url=f"http://{opensearch_settings.HOST}:{opensearch_settings.PORT}",
        index_name=INDEX_NAME,
        embedding_function=embedding_client,
        engine="faiss",
        space_type="cosinesimil",
        async_client=connector,
        use_ssl=False,  # Отключаем SSL для локальной разработки
        verify_certs=False,
    )
    #  os.delete_by_query(index=INDEX_NAME, body={"query":{"match_all":{}}})

    # Создаем менеджер
    opensearch_manager = OpenSearchManager(vector_store)
    documents = []
    for i in range(50000):
        documents.append(
            Document(
                page_content=f"Текст {i} документа",
                metadata={"source": "file1", "category": "tech"},
            )
        )

    # Добавляем документы
    count = os.count(index=INDEX_NAME)
    print(f"всего документов {count}")
    # await opensearch_manager.add_documents_to_opensearch(documents)

    similar_docs = await opensearch_manager.search_similar_documents(
        query="текст 44444 документа",
        k=3,
    )

    # Выводим результаты
    for i, doc in enumerate(similar_docs):
        print(f"\nРезультат {i + 1}:")
        print(f"Контент: {doc.page_content[:100]}...")
        print(f"Метаданные: {doc.metadata}")


# Запуск примера
if __name__ == "__main__":
    asyncio.run(main())
