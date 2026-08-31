"""
knowledge_base.py

هذا الملف هو قاعدة المعرفة (RAG) الحقيقية:
1. يقسم ملف السياسات لأجزاء (chunking.py).
2. يحول كل جزء لمتجه حقيقي (Embedding) عبر نموذج فعلي يشتغل محليًا.
3. يخزن المتجهات بقاعدة بيانات متجهات محلية (ChromaDB).
4. عند أي سؤال، يبحث عن أقرب الأجزاء بالمعنى ويرجعها.

التثبيت المطلوب على جهازك (مرة وحدة):
    pip install chromadb sentence-transformers

ملاحظة: أول تشغيل بينزّل نموذج صغير تلقائيًا (يحتاج إنترنت مرة وحدة بس).
"""

import chromadb
from sentence_transformers import SentenceTransformer

from chunking import chunk_text


# نموذج embedding محلي مجاني، يدعم العربي
# embedding_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
embedding_model = SentenceTransformer("paraphrase-albert-small-v2")

# قاعدة بيانات المتجهات المحلية (تُخزَّن كملفات على القرص)
chroma_client = chromadb.PersistentClient(path="./chroma_data")
collection = chroma_client.get_or_create_collection(name="store_policies")


def build_knowledge_base(file_path: str = "policies.txt") -> None:
    """
    تُشغَّل مرة وحدة (أو كل ما تغيّر ملف السياسات) لبناء قاعدة المعرفة.
    """
    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    chunks = chunk_text(content)
    embeddings = embedding_model.encode(chunks).tolist()

    collection.upsert(
        ids=[f"chunk_{i}" for i in range(len(chunks))],
        embeddings=embeddings,
        documents=chunks,
    )
    

    print(f"تم بناء قاعدة المعرفة: {len(chunks)} جزء مخزّن.")


def search_policy_docs(query: str, n_results: int = 2) -> dict:
    """
    هذي "الأداة" اللي راح نضيفها لـ tools.py.
    تاخذ سؤال المستخدم، تحوّله لمتجه، وتبحث عن أقرب الأجزاء بالمعنى.
    """
    query_embedding = embedding_model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=n_results,
    )

    matched_chunks = results["documents"][0]

    return {
        "relevant_policy_sections": matched_chunks
    }


if __name__ == "__main__":
    build_knowledge_base()

    print("\n--- تجربة بحث ---")
    result = search_policy_docs("كيف أقدر أرجع منتج اشتريته؟")
    for section in result["relevant_policy_sections"]:
        print(f"- {section}\n")
