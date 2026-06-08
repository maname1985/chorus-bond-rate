#!/usr/bin/env python3
"""
n6104.co.kr 국민주택채권 매도단가 체크 스크립트
GitHub Actions에서 매일 실행하여 시세 변경을 감지합니다.
"""
import json
import os
import sys
from datetime import datetime, timezone, timedelta
import requests

# ─── 설정 ────────────────────────────────────────────
N6104_URL = "http://www.n6104.co.kr/common/srchBar.calculateCdPrice.asp"
TEST_BOND_AMOUNT = 1000000  # 기준 채권금액 (100만원)
DATA_FILE = "data/bond_rate.json"
KST = timezone(timedelta(hours=9))

HEADERS = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "http://www.n6104.co.kr",
    "Referer": "http://www.n6104.co.kr/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
}


def fetch_bond_rate():
    """n6104 API에서 매도단가 조회"""
    try:
        # 먼저 세션 쿠키 획득
        session = requests.Session()
        session.get("http://www.n6104.co.kr/", headers=HEADERS, timeout=10)

        # 매도단가 조회
        resp = session.post(
            N6104_URL,
            data={"price": str(TEST_BOND_AMOUNT), "taxType": "1"},
            headers=HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        return {
            "resultValue": data.get("resultValue"),      # 본인부담금
            "medoPrice": data.get("medoPrice"),           # 매도금액
            "medoDanga": data.get("medoDanga"),            # 매도단가
            "medoSusu": data.get("medoSusu"),             # 수수료
            "success": True,
        }
    except Exception as e:
        print(f"⚠️ n6104 API 호출 실패: {e}")
        return {"success": False, "error": str(e)}


def load_previous():
    """이전 저장 데이터 로드"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_data(data):
    """데이터 저장"""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    now = datetime.now(KST)
    today = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")

    print(f"📊 채권시세 체크 시작 - {today} {time_str} KST")
    print(f"   기준금액: {TEST_BOND_AMOUNT:,}원")

    # n6104 조회
    result = fetch_bond_rate()

    if not result["success"]:
        print(f"❌ 조회 실패: {result.get('error')}")
        # 실패 시에도 기록
        prev = load_previous() or {}
        prev["lastCheck"] = f"{today} {time_str}";
        prev["lastCheckStatus"] = "failed"
        prev["lastError"] = result.get("error", "")
        save_data(prev)
        sys.exit(1)

    medoDanga = result["medoDanga"]
    resultValue = result["resultValue"]
    print(f"   매도단가: {medoDanga}원/만원")
    print(f"   본인부담금: {resultValue:,}원")

    # 이전 데이터와 비교
    prev = load_previous()
    changed = False

    if prev and prev.get("medoDanga") != medoDanga:
        old_danga = prev.get("medoDanga", "없음")
        print(f"🔔 매도단가 변경! {old_danga} → {medoDanga}")
        changed = True
    elif prev is None:
        print("📝 최초 기록")
        changed = True
    else:
        print(f"✅ 변경 없음 (매도단가: {medoDanga})")

    # 데이터 저장
    new_data = {
        "date": today,
        "time": time_str,
        "medoDanga": medoDanga,
        "resultValue": resultValue,
        "medoPrice": result["medoPrice"],
        "medoSusu": result["medoSusu"],
        "testBondAmount": TEST_BOND_AMOUNT,
        "changed": changed,
        "lastCheck": f"{today} {time_str}",
        "lastCheckStatus": "success",
        "previousDanga": prev.get("medoDanga") if prev else None,
        "previousDate": prev.get("date") if prev else None,
        "history": (prev.get("history", []) if prev else [])
    }

    # 변경 이력 추가 (최근 30일)
    if changed:
        new_data["history"].append({
            "date": today,
            "time": time_str,
            "medoDanga": medoDanga,
            "resultValue": resultValue,
        })
        new_data["history"] = new_data["history"][-30:]

    save_data(new_data)
    print(f"💾 저장 완료: {DATA_FILE}")


if __name__ == "__main__":
    main()
