import json, re, time, requests
from bs4 import BeautifulSoup

CH = {
 "russia": ["rian_ru", "tass_agency", "rbc_news", "mash", "bbbreaking"],
 "china": ["xinhua_ru", "chinaru_news", "kitaiskiy_vector"],
 "usa": ["cnn", "foxnews", "nytimes", "VOANews_ru"],
}
CATS = {
 "economy": ["эконом","рубл","доллар","инфляц","бирж","нефт","банк","ввп","налог","economy","market","stock","inflation","oil","trade","经济","股市","贸易"],
 "politics": ["президент","правительств","выбор","санкц","дума","мид","переговор","election","president","congress","senate","sanction","政府","总统","外交"],
 "sports": ["спорт","футбол","хоккей","олимпи","матч","чемпион","теннис","nba","nfl","soccer","olympic","体育","足球"],
 "tv": ["телевид","сериал","шоу","фильм","кино","актер","актёр","netflix","movie","series","oscar","电影","电视"],
 "tech": ["технолог","нейросет","искусственный интеллект","смартфон","робот","космос","chip","tesla","openai","space","科技","人工智能"],
 "incidents": ["пожар","авари","взрыв","погиб","задержан","теракт","дтп","crash","fire","shooting","killed","arrest","事故","爆炸"],
 "world": ["войн","армия","фронт","нато","удар","конфликт","war","military","missile","ukraine","gaza","战争","军事"],
}

def classify(t):
    t = t.lower()
    s = {c: sum(t.count(w) for w in ws) for c, ws in CATS.items()}
    b = max(s, key=s.get)
    return b if s[b] else "other"

def fetch(name):
    r = requests.get(f"https://t.me/s/{name}", headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for w in soup.select(".tgme_widget_message_wrap")[-20:]:
        tx = w.select_one(".tgme_widget_message_text")
        if not tx: continue
        text = tx.get_text(" ", strip=True)
        a = w.select_one("a.tgme_widget_message_date")
        tm = w.select_one("time")
        im = w.select_one(".tgme_widget_message_photo_wrap")
        pic = None
        if im:
            m = re.search(r"url\('?([^')]+)", im.get("style", ""))
            pic = m.group(1) if m else None
        out.append({"source": name, "text": text[:600],
                    "url": a["href"] if a else f"https://t.me/{name}",
                    "time": tm["datetime"] if tm else "", "image": pic,
                    "category": classify(text)})
    return out

res = {"updated": time.strftime("%d.%m.%Y %H:%M UTC", time.gmtime())}
for region, chans in CH.items():
    items = []
    for c in chans:
        try: items += fetch(c)
        except Exception as e: print("ERR", c, e)
    seen, uniq = set(), []
    for i in sorted(items, key=lambda x: x["time"], reverse=True):
        k = i["text"][:80]
        if k not in seen:
            seen.add(k); uniq.append(i)
    res[region] = uniq[:200]
json.dump(res, open("news.json", "w", encoding="utf-8"), ensure_ascii=False)
