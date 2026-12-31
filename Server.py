import os, json, urllib.request, xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, HTTPServer
from email.utils import parsedate_to_datetime

# 카테고리별 RSS 주소야. 나중에 다른 뉴스 회사 주소로 바꿔도 돼.
RSS = {
"정치": "https://www.yna.co.kr/rss/politics.xml",
"사회": "https://www.yna.co.kr/rss/society.xml",
"경제": "https://www.yna.co.kr/rss/economy.xml",
"국제": "https://www.yna.co.kr/rss/international.xml",
"문화·연예": "https://www.yna.co.kr/rss/entertainment.xml",
"스포츠": "https://www.yna.co.kr/rss/sports.xml",
"과학·IT": "https://rss.etnews.com/Section901.xml",
"생활": "https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=08&plink=RSSREADER",
"울주군": "https://news.google.com/rss/search?q=%EC%9A%B8%EC%A3%BC%EA%B5%B0&hl=ko&gl=KR&ceid=KR:ko",
}

def get_news():
    result = []
    for category, url in RSS.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=10).read()
            root = ET.fromstring(data)
            count = 0
            for item in root.iter("item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                date = (item.findtext("pubDate") or "").strip()
                desc = (item.findtext("description") or "").strip()
                if not title or not link or not date:
                    continue
                try:
                    date = parsedate_to_datetime(date).isoformat()
                except Exception:
                    pass
                result.append({
                    "title": title,
                    "summary": desc[:200] if desc else title,
                    "date": date,
                    "category": category,
                    "url": link,
                    "importance": 5 - count if count < 5 else 1,
                })
                count += 1
                if count >= 10:
                    break
        except Exception as e:
            print(category, "실패", e)
    return result

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/news"):
            body = json.dumps({"articles": get_news()}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)
        else:
            body = open("Index.html", "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

port = int(os.environ.get("PORT", "8000"))
print("서버 켜졌어", port)
HTTPServer(("0.0.0.0", port), Handler).serve_forever()
