import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

API_KEY = os.environ["GEMINI_API_KEY"]
KST = timezone(timedelta(hours=9))
NOW = datetime.now(KST)
TODAY_STR = NOW.strftime("%Y-%m-%d")
UPDATED_AT = NOW.strftime("%Y-%m-%d %H:%M KST")

URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

def ask_gemini(prompt: str) -> str:
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "\n".join(p.get("text", "") for p in parts if "text" in p).strip()

def save_json(filename: str, content: dict):
    os.makedirs("data", exist_ok=True)
    with open(os.path.join("data", filename), "w", encoding="utf-8") as f:
        json.dump(content, f, ensure_ascii=False, indent=2)

def main():
    tasks = {
        "weather": (
            f"오늘({TODAY_STR}) 경기도 용인시 기흥구 날씨를 기상청·에어코리아 기준으로 요약해줘. "
            "현재 기온, 최저/최고 기온, 강수확률과 비 오는 시간대, 미세먼지 등급, 우산·옷차림 조언을 간결하게 정리해줘."
        ),
        "stocks": (
            f"오늘({TODAY_STR}) 기준 경제학과 대학생용 국내외 증시 브리핑을 작성해줘. "
            "미국 3대 지수, 코스피·코스닥, 원/달러 환율, 특징 섹터 3개, 주요 경제 일정을 사실 위주로 정리해줘. 투자 권유는 제외해."
        ),
        "news": (
            f"오늘({TODAY_STR}) 기준 최근 7일 한국 중심 주요 경제 뉴스 4개를 골라 "
            "제목, 한 줄 요약, 중요한 이유, 출처를 정리해줘. 한국은행·기재부·연합뉴스·한경·매경 등 공신력 있는 출처만 사용해줘."
        ),
        "ai": (
            f"오늘({TODAY_STR}) 기준 최근 7일 AI 산업·경제·정책 주요 이슈 4개를 골라 "
            "제목, 한 줄 요약, 산업에 주는 의미, 출처를 정리해줘."
        ),
        "english": (
            "1929년 이전 출간된 영어 고전 문학 속 한 문장을 골라 ① 영어 원문과 작가·작품명 ② 한국어 번역 "
            "③ 핵심 단어 2~3개 ④ 3줄 해설 형식으로 정리해줘."
        ),
    }

    combined = {"updatedAt": UPDATED_AT, "date": TODAY_STR}
    for key, prompt in tasks.items():
        try:
            text = ask_gemini(prompt)
            item = {"updatedAt": UPDATED_AT, "date": TODAY_STR, "content": text}
            save_json(f"{key}.json", item)
            combined[key] = text
        except Exception as e:
            combined[key] = f"수집 오류: {e}"

    save_json("latest.json", combined)
    print("Pix data updated:", UPDATED_AT)

if __name__ == "__main__":
    main()

