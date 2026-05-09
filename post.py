import json, urllib.request, sys

PAGE_ID = "499740783831824"
PAGE_TOKEN = "EAGNaG7NZCHUUBRXtHRQ6KXHePrNdz9cPkXqv5B0xmZA3hZBYsSZB0J53yZAqp6LE0Vl4mE0dZAxLRgAuiGjZAiAYsyQyWrH3EEmEi1neHOGwC60ZCnYVVBn41kuslLZCTLcAbW2ZA96urD5qWUkyzG82AZBiDEsyUWpQFHaCJVuCX5orQidwEg8bG4ZBAnCaIXqObqCOiZAzHenw0Tlfywr8MqWZCS3QZBFt6UplosoAyrstTi7nsQSRjtwoBmFpRB2o0pGLQZDZD"

FOOTER = """
-----------------------------
🔎 𝐓𝐔𝐘𝐄̂̉𝐍 𝐃𝐔̣𝐍𝐆 𝐏𝐐𝐑 | Your Prosperity - Our Success
📍 Trụ sở chính: 101 Nguyễn Cơ Thạch KĐT Sala P. An Khánh TP. HCM"""

def post_now(message, image_url=None):
    if image_url:
        url = f"https://graph.facebook.com/v23.0/{PAGE_ID}/photos"
        data = {"message": message, "url": image_url, "access_token": PAGE_TOKEN}
    else:
        url = f"https://graph.facebook.com/v23.0/{PAGE_ID}/feed"
        data = {"message": message, "access_token": PAGE_TOKEN}
    payload = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read().decode())

def schedule_post(message, unix_time, image_url=None):
    url = f"https://graph.facebook.com/v23.0/{PAGE_ID}/feed"
    data = {
        "message": message,
        "published": "false",
        "scheduled_publish_time": str(unix_time),
        "access_token": PAGE_TOKEN
    }
    if image_url:
        data["link"] = image_url
    payload = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read().decode())

def insert_footer(content):
    lines = content.strip().split("\n")
    hashtag_start = None
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].strip().startswith("#"):
            hashtag_start = i
        else:
            break
    if hashtag_start is not None:
        hashtag_block = "\n".join(lines[hashtag_start:])
        body = "\n".join(lines[:hashtag_start])
        return body.rstrip() + "\n" + FOOTER + "\n\n" + hashtag_block
    else:
        return content.rstrip() + "\n" + FOOTER

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "now"
    print(f"Mode: {mode}")
