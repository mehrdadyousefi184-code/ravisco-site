import os
import json
import urllib.request

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

MODEL = os.getenv("MODEL_NAME", "openai/gpt-4o-mini")
TASK = os.getenv("TASK", "معرفی رسمی شرکت تعاونی معدنی راویز")

WORKERS = [
    {
        "name": "برنامه‌ریز (Planner)",
        "prompt": "تو برنامه‌ریز هستی. کار خواسته‌شده را به ۳ تا ۵ گام کوتاه و عملی تقسیم کن. خروجی فارسی و ساخت‌یافته باشد."
    },
    {
        "name": "پژوهشگر (Researcher)",
        "prompt": "تو پژوهشگر هستی. بر اساس برنامه، نکات کلیدی و پیشنهادها را جمع‌بندی کن."
    },
    {
        "name": "مجری (Builder)",
        "prompt": "تو مجری هستی. خروجی نهایی (متن یا کد) را کامل و آماده استفاده تولید کن."
    },
    {
        "name": "بازبین (Reviewer)",
        "prompt": "تو بازبین نهایی هستی. خروجی را بررسی و نسخه اصلاح‌شده فارسی و رسمی نهایی را بده."
    },
]

def call_model(system_prompt, user_prompt):
    if ANTHROPIC_API_KEY:
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        body = {
            "model": os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest"),
            "max_tokens": 1200,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
    elif OPENAI_API_KEY:
        url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json",
        }
        body = {
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
    elif GITHUB_TOKEN:
        url = "https://models.github.ai/inference/chat/completions"
        headers = {
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
        }
        body = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
    else:
        raise RuntimeError("هیچ کلید API تنظیم نشده است.")

    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if ANTHROPIC_API_KEY:
        return data["content"][0]["text"]
    return data["choices"][0]["message"]["content"]

def main():
    os.makedirs("outputs", exist_ok=True)
    context = f"شرح کار اصلی:\n{TASK}\n\n"
    results = []

    for i, worker in enumerate(WORKERS, 1):
        print(f"▶ اجرای کارگر {i}: {worker['name']}")
        output = call_model(worker["prompt"], context)
        results.append(f"## {i}. {worker['name']}\n\n{output}\n")
        context += f"\n--- خروجی کارگر قبلی ({worker['name']}) ---\n{output}\n"

    final_text = "# نتیجه همکاری کارگرها\n\n" + "\n---\n\n".join(results)
    with open("outputs/result.md", "w", encoding="utf-8") as f:
        f.write(final_text)

    print("✅ خروجی ذخیره شد: outputs/result.md")

if __name__ == "__main__":
    main()
