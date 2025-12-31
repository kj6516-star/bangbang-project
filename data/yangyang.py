import requests
import json
import time
from urllib.parse import unquote

# 1. 키를 넣을 때 unquote를 사용하여 '쌩' 상태로 만듭니다.
RAW_KEY = unquote("ff68c25654ff9a5325205a32111ed6b4da4c23a4b6343f2ed1bbc681b2a7efc7")


def enrich_yangyang_final():
    # 목록 파일 읽기
    try:
        with open("tour_content_list.txt", "r", encoding="utf-8") as f:
            all_list = json.load(f)
    except:
        print("❌ 'tour_content_list.txt'가 없습니다.")
        return

    # 양양 데이터만 필터링
    yangyang_list = [i for i in all_list if str(i.get('areacode')) == '32' and str(i.get('sigungucode')) == '5']
    print(f"📍 양양 데이터 {len(yangyang_list)}개 상세 수집 시작...")

    final_results = []

    for target in yangyang_list:
        c_id = target.get('contentid')
        title = target.get('title')

        # [핵심] params 대신 URL을 직접 문자열로 만듭니다.
        # 이렇게 해야 인증키의 특수문자가 변형되지 않습니다.
        url = "http://apis.data.go.kr/B551011/KorService2/detailCommon2"
        params = {
            "serviceKey": RAW_KEY,
            "MobileOS": "ETC",
            "MobileApp": "LocalFlavorApp",
            "_type": "json",
            "contentId": c_id,

        }

        try:
            # params 옵션을 아예 빼고 호출합니다.
            response = requests.get(url, params=params,timeout=10)

            # 서버 응답이 JSON인지 체크
            if "application/json" not in response.headers.get('Content-Type', ''):
                # 만약 에러가 난다면 서버가 뭐라고 하는지 딱 한 번만 출력해봅니다.
                if len(final_results) == 0:
                    print(f"\n❌ 서버 답변: {response.text[:150]}")
                continue

            data = response.json()
            info = data['response']['body']['items']['item'][0]

            final_results.append({
                "title": title,
                "overview": info.get('overview', '').replace('<br>', '\n').strip(),
                "addr": info.get('addr1')
            })
            print(f"🔎 수집 성공: {title}", end='\r')
            time.sleep(0.2)

        except Exception as e:
            continue

    # 파일 저장
    with open("yangyang_enriched.json", "w", encoding="utf-8") as f:
        json.dump(final_results, f, ensure_ascii=False, indent=4)

    with open("yangyang_list.txt", "w", encoding="utf-8") as f:
        for res in final_results:
            f.write(f"[{res['title']}]\n{res['overview']}\n\n")

    print(f"\n✅ 수집 완료! 총 {len(final_results)}개 저장됨.")


enrich_yangyang_final()