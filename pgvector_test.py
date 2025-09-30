import time
import asyncio
from langchain.schema import Document
from typing import List
from langchain_community.vectorstores import PGVector
from embeding_client import embedding_client
import psycopg2
from config.pgvector.config import pgvector_settings


COLLECTION_NAME = "your-collection-name"


class PGVectorManager:
    def __init__(self, vector_store):
        self.vector_store = vector_store

    async def add_documents_to_pgvector(
        self, documents: List[Document], batch_size: int = 500
    ) -> None:
        """Добавление документов в PGVector"""
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            print(
                f"Обработка батча {i // batch_size + 1}/{(len(documents) - 1) // batch_size + 1}"
            )

            # PGVector использует синхронный метод add_documents
            # Для асинхронности используем run_in_executor
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.vector_store.add_documents, batch)

    async def search_similar_documents(
        self,
        query: str,
        k: int = 4,
    ) -> List[Document]:
        """Поиск похожих документов в PGVector"""
        old = time.time()

        # PGVector использует синхронный метод similarity_search
        results = self.vector_store.similarity_search(query, k)
        print(f"seconds = {time.time() - old}")
        return results


# Функции для управления базой данных
def setup_database():
    """Настройка базы данных и расширения pgvector"""
    try:
        # Подключаемся к базе данных
        conn = psycopg2.connect(pgvector_settings.CONNECTION_STRING)
        conn.autocommit = True
        cursor = conn.cursor()

        # Создаем расширение pgvector если не существует
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        print("✅ Расширение pgvector создано/проверено")

        # Проверяем существование таблицы
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'langchain_pg_embedding'
            );
        """)
        table_exists = cursor.fetchone()[0]

        if table_exists:
            print("✅ Таблица langchain_pg_embedding существует")
        else:
            print("ℹ️ Таблица langchain_pg_embedding будет создана автоматически")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"❌ Ошибка при настройке базы данных: {e}")


def get_document_count():
    """Получает количество документов в коллекции"""
    try:
        conn = psycopg2.connect(pgvector_settings.CONNECTION_STRING)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT COUNT(*) FROM langchain_pg_embedding 
            WHERE collection_id = (
                SELECT uuid FROM langchain_pg_collection WHERE name = %s
            )
        """,
            (COLLECTION_NAME,),
        )

        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()

        return count
    except Exception as e:
        print(f"Ошибка при получении количества документов: {e}")
        return 0


def clear_collection():
    """Очищает коллекцию"""
    try:
        conn = psycopg2.connect(pgvector_settings.CONNECTION_STRING)
        cursor = conn.cursor()

        # Удаляем все embeddings для данной коллекции
        cursor.execute(
            """
            DELETE FROM langchain_pg_embedding 
            WHERE collection_id = (
                SELECT uuid FROM langchain_pg_collection WHERE name = %s
            )
        """,
            (COLLECTION_NAME,),
        )

        # Удаляем саму коллекцию
        cursor.execute(
            "DELETE FROM langchain_pg_collection WHERE name = %s", (COLLECTION_NAME,)
        )

        conn.commit()
        cursor.close()
        conn.close()

        print(f"✅ Коллекция {COLLECTION_NAME} очищена")

    except Exception as e:
        print(f"❌ Ошибка при очистке коллекции: {e}")


# Пример использования
async def main():
    # Настраиваем базу данных
    setup_database()

    # Инициализация PGVector
    vector_store = PGVector(
        connection_string=pgvector_settings.CONNECTION_STRING,
        embedding_function=embedding_client,
        collection_name=COLLECTION_NAME,
        # Дополнительные параметры
        pre_delete_collection=False,  # Не удалять существующую коллекцию
        use_jsonb=True,  # Использовать JSONB для метаданных
    )

    # Создаем менеджер
    pgvector_manager = PGVectorManager(vector_store)

    # Генерируем тестовые документы
    documents = []
    print("Генерация 50000 тестовых документов...")
    for i in range(50000):
        documents.append(
            Document(
                page_content=f"Текст {i} документа с содержанием о технологиях и искусственном интеллекте",
                metadata={"source": "file1", "category": "tech", "doc_id": i},
            )
        )

    # await pgvector_manager.add_documents_to_pgvector(documents)

    count_after = get_document_count()
    print(f"Всего документов после добавления: {count_after}")

    # Ищем похожие документы
    print("\nТестирование поиска...")
    similar_docs = await pgvector_manager.search_similar_documents(
        query="текст 44144 документа",
        k=3,
    )

    # Выводим результаты
    for i, doc in enumerate(similar_docs):
        print(f"\nРезультат {i + 1}:")
        print(f"Контент: {doc.page_content[:100]}...")
        print(f"Метаданные: {doc.metadata}")


# Запуск примера
if __name__ == "__main__":
    # Очистка коллекции (раскомментируйте если нужно)
    # clear_collection()

    # Запуск основной функции
    asyncio.run(main())
