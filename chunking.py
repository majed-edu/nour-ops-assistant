"""
chunking.py

الخطوة الأولى بـ RAG: تقسيم نص طويل إلى أجزاء صغيرة (Chunks).

ليش نقسم؟ لأنه لو أرسلنا الملف كامل مع كل سؤال، هذا:
1. مكلف (توكنز كثيرة).
2. يشتت النموذج (يحتاج معلومة وحدة بس، مو الملف كامل).

هنا التقسيم بسيط: كل فقرة (سطرين فاضيين) = جزء واحد.
"""


def chunk_text(text: str) -> list[str]:
    """
    تقسم نص طويل لأجزاء (فقرات)، وتشيل الفراغات الزائدة.
    """
    raw_chunks = text.strip().split("\n\n")
    chunks = [chunk.strip() for chunk in raw_chunks if chunk.strip()]
    return chunks


if __name__ == "__main__":
    with open("policies.txt", encoding="utf-8") as f:
        content = f.read()

    chunks = chunk_text(content)

    print(f"عدد الأجزاء: {len(chunks)}\n")
    for i, chunk in enumerate(chunks, 1):
        print(f"[جزء {i}] {chunk}\n")


        