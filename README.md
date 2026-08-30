# Nour Ops Assistant — جلسة 1: الحلقة الأساسية (Agentic Loop)

## الملفات
- `store.db` — قاعدة بيانات SQLite حقيقية فيها طلبات تجريبية
- `tools.py` — الأداة الحقيقية `get_order_status` (تتصل بقاعدة البيانات فعليًا)
- `mock_demo.py` — محاكاة تعليمية توضح آلية الحلقة **بدون** حاجة لمفتاح API
- `agent.py` — الكود الحقيقي 100% اللي يتصل فعليًا بـ Claude API

## التشغيل

### 1. ثبّت المتطلبات
```bash
python3 -m venv venv
source venv/bin/activate        
pip install -r requirements.txt
```

### 2. جرب المحاكاة التعليمية (بدون مفتاح API)
```bash
python3 mock_demo.py
```

### 3. شغّل النسخة الحقيقية (تحتاج مفتاح API)
```bash
export ANTHROPIC_API_KEY="مفتاحك_هنا"     # ويندوز: set ANTHROPIC_API_KEY=مفتاحك_هنا
python3 agent.py
```

⚠️ **لا تكتب المفتاح داخل الكود مباشرة أبدًا** — استخدم متغير بيئة فقط (زي فوق)، عشان ما ينكشف لو رفعت المشروع لاحقًا على GitHub.

## جرّب بنفسك
عدّل `agent.py` أو `mock_demo.py` واسأل عن رقم طلب مختلف: `4522`, `4523`, `4524` — كلهم موجودين بقاعدة البيانات.
