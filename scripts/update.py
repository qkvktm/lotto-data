"""매주 동행복권에서 새 회차 당첨번호를 받아 data/draws.json 에 붙여요.
새 회차가 없으면 아무것도 바꾸지 않아요. 이상한 값은 저장하지 않아요."""
import json, sys, time, datetime, urllib.request

PATH = "data/draws.json"
API = "https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do?srchDir=center&srchLtEpsd="
HEAD = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9",
}

def fetch(rnd):
    req = urllib.request.Request(API + str(rnd), headers=HEAD)
    with urllib.request.urlopen(req, timeout=15) as r:
        body = json.loads(r.read().decode("utf-8"))
    for it in (body.get("data") or {}).get("list") or []:
        if int(it.get("ltEpsd") or 0) == rnd:
            return it
    return None

def row(it):
    nums = [int(it[f"tm{i}WnNo"]) for i in range(1, 7)]
    b = int(it["bnsWnNo"])
    ok = len(set(nums)) == 6 and all(1 <= n <= 45 for n in nums) and 1 <= b <= 45 and b not in nums
    if not ok:
        raise ValueError(f"이상한 번호: {nums} + {b}")
    amt = [int(it.get(k) or 0) for k in ("rnk1WnAmt", "rnk2WnAmt", "rnk3WnAmt")]
    return nums + [b] + amt

def main():
    data = json.load(open(PATH, encoding="utf-8"))
    # 건강 검사: 이미 가진 마지막 회차를 다시 받아 똑같은지 봐요. 다르면 사이트가 바뀐 거라 실패로 멈춰요.
    last = len(data["d"])
    it = fetch(last)
    if not it or row(it)[:7] != data["d"][-1][:7]:
        print(f"건강 검사 실패: {last}회를 제대로 못 받아왔어요. 동행복권 사이트가 바뀌었는지 확인이 필요해요.")
        return 1
    print(f"건강 검사 통과: {last}회 확인")
    added = 0
    while added < 10:
        nxt = len(data["d"]) + 1
        try:
            it = fetch(nxt)
        except Exception as e:
            print(f"{nxt}회 받아오기 실패: {e}")
            break
        if not it:
            print(f"{nxt}회는 아직 없어요")
            break
        data["d"].append(row(it))
        added += 1
        print(f"{nxt}회 저장: {data['d'][-1][:7]}")
        time.sleep(1)
    if added:
        data["latest"] = len(data["d"])
        data["updated"] = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        json.dump(data, open(PATH, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"새로 넣은 회차: {added}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
