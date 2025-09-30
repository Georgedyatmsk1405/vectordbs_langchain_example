import time
from langchain.schema import Document
from typing import List
from langchain_qdrant import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
import asyncio
from embeding_client import embedding_client
from config.qdrant.config import qdrant_settings

# Инициализация Qdrant клиента
client = QdrantClient(host=qdrant_settings.HOST, port=qdrant_settings.PORT)

INDEX_NAME = "your-index-name"


class QdrantManager:
    def __init__(self, vector_store):
        self.vector_store = vector_store

    async def add_documents_to_qdrant(
        self, documents: List[Document], batch_size: int = 500
    ) -> None:
        """Асинхронно добавляет документы в Qdrant"""
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            print(
                f"Обработка батча {i // batch_size + 1}/{(len(documents) - 1) // batch_size + 1}"
            )

            # Для Qdrant используем синхронный метод, так как он уже оптимизирован
            self.vector_store.add_documents(batch)

    async def search_similar_documents(
        self,
        query: str,
        k: int = 4,
    ) -> List[Document]:
        """Асинхронный поиск похожих документов"""
        old = time.time()
        results = self.vector_store.similarity_search(
            query=query,
            k=k,
        )
        print(f"seconds = {time.time() - old}")
        return results


# Функция для создания коллекции Qdrant
def create_qdrant_collection():
    """Создает коллекцию в Qdrant если она не существует"""
    try:
        # Получаем информацию о коллекции
        client.get_collection(collection_name=INDEX_NAME)
        print(f"Коллекция {INDEX_NAME} уже существует")
    except Exception:
        # Создаем новую коллекцию

        client.create_collection(
            collection_name=INDEX_NAME,
            vectors_config=VectorParams(
                size=1024,  # Размерность эмбеддингов (уточните для вашей модели)
                distance=Distance.COSINE,
            ),
        )
        print(f"Создана новая коллекция {INDEX_NAME}")


# Пример использования
async def main():
    # Создаем коллекцию если нужно
    # create_qdrant_collection()

    # Инициализация Qdrant vector store
    vector_store = Qdrant(
        client=client,
        collection_name=INDEX_NAME,
        embeddings=embedding_client,
    )

    # Создаем менеджер
    qdrant_manager = QdrantManager(vector_store)
    # Генерируем тестовые документы
    documents = []
    for i in range(50000):
        documents.append(
            Document(
                page_content=f"Текст {i} документа",
                metadata={"source": "file1", "category": "tech", "doc_id": i},
            )
        )

    # Проверяем количество документов перед добавлением
    collection_info = client.get_collection(collection_name=INDEX_NAME)
    print(f"Всего документов до добавления: {collection_info.points_count}")

    # Добавляем документы
    # await qdrant_manager.add_documents_to_qdrant(documents)

    # Проверяем количество документов после добавления
    collection_info = client.get_collection(collection_name=INDEX_NAME)
    print(f"Всего документов после добавления: {collection_info.points_count}")

    # Ищем похожие документы
    similar_docs = await qdrant_manager.search_similar_documents(
        query="текст 4678 документа",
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
