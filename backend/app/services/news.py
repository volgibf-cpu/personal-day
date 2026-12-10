import time, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

TOPICS = ["Технологии","Наука","Спорт","Кино","Игры","Экономика","Здоровье","Музыка","Путешествия","Космос"]
AGE_BOOST = [(0, 25, {"Игры", "Технологии"}), (45, 200, {"Здоровье", "Путешествия"})]
INITIAL = {"interest": 1.0, "age": 0.2, "fresh_max": 0.5, "like_topic": 0.3, "dislike_topic": -0.4,
           "like_source": 0.2, "dislike_source": -0.3, "clamp": (-2.0, 3.0)}
_cache: dict = {}

class NewsUnavailable(Exception): ...

def fetch_topic(topic: str) -> list[dict]:
    hit = _cache.get(topic)
    if hit and time.time() - hit[0] < 600:
        return hit[1]
    q = urllib.parse.quote(f"{topic} when:2d")
    url = f"https://news.google.com/rss/search?q={q}&hl=ru&gl=RU&ceid=RU:ru"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=8) as r:
            root = ET.fromstring(r.read())
    except Exception as e:
        raise NewsUnavailable(str(e))
    items = []
    for it in root.iter("item"):
        src = (it.findtext("source") or "").strip()
        title = (it.findtext("title") or "").strip()
        if src and title.endswith(" - " + src):
            title = title[: -len(src) - 3]
        try:
            pub = parsedate_to_datetime(it.findtext("pubDate"))
        except Exception:
            pub = datetime.now(timezone.utc)
        items.append({"title": title, "url": it.findtext("link"), "source": src or "—", "topic": topic, "published": pub.isoformat()})
    _cache[topic] = (time.time(), items[:15])
    return items[:15]

def rank(items, interests, age, topic_adj, source_adj, hidden):
    now = datetime.now(timezone.utc)
    out, seen = [], set()
    for a in items:
        if a["url"] in hidden or a["url"] in seen:
            continue
        seen.add(a["url"])
        hours = max(0, (now - datetime.fromisoformat(a["published"])).total_seconds() / 3600)
        reasons = [{"factor": f"Ваш интерес «{a['topic']}»", "value": INITIAL["interest"]}]
        if age is not None:
            for lo, hi, ts in AGE_BOOST:
                if lo <= age <= hi and a["topic"] in ts:
                    reasons.append({"factor": f"Возраст {age}: тема популярна в вашей группе", "value": INITIAL["age"]})
        fresh = round(INITIAL["fresh_max"] * max(0, 1 - hours / 48), 2)
        reasons.append({"factor": f"Свежесть ({int(hours)} ч назад)", "value": fresh})
        if topic_adj.get(a["topic"]):
            reasons.append({"factor": f"Ваши оценки темы «{a['topic']}»", "value": round(topic_adj[a["topic"]], 2)})
        if source_adj.get(a["source"]):
            reasons.append({"factor": f"Ваши оценки источника {a['source']}", "value": round(source_adj[a["source"]], 2)})
        out.append({**a, "score": round(sum(r["value"] for r in reasons), 2), "reasons": reasons})
    return sorted(out, key=lambda x: -x["score"])
