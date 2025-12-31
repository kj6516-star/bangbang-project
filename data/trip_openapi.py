import requests
import json
import time

SERVICE_KEY="ff68c25654ff9a5325205a32111ed6b4da4c23a4b6343f2ed1bbc681b2a7efc7"
def get_all_content_ids(service_key):
    base_url = "http://apis.data.go.kr/B551011/KorService2/areaBasedList2"
    all_items = []
    page_no = 1
    num_of_rows = 1000  # 한 번에 1000개씩 가져옴

    print("🚀 전국 관광 데이터 목록 수집을 시작합니다...")

    while True:
        params = {
            "serviceKey": service_key,
            "MobileOS": "ETC",
            "MobileApp": "LocalFlavorApp",
            "_type": "json",
            "numOfRows": num_of_rows,
            "pageNo": page_no
        }

        try:
            response = requests.get(base_url, params=params, timeout=10)
            data = response.json()
            # print(data)
            # 응답 데이터에서 아이템 추출
            body = data.get('response', {}).get('body', {})
            items = body.get('items', {})

            if not items or 'item' not in items:
                print(f"\n✅ 수집 완료! 총 {len(all_items)}개의 목록을 확보했습니다.")
                break

            item_list = items['item']
            for item in item_list:
                all_items.append({
                    "contentid": item.get('contentid'),
                    "contenttypeid": item.get('contenttypeid'),
                    "title": item.get('title'),
                    "areacode": item.get('areacode'),
                    "sigungucode": item.get('sigungucode')
                })

            total_count = body.get('totalCount', 0)
            print(f"📦 현재 수집 중... ({len(all_items)} / {total_count})", end='\r')

            # 마지막 페이지 체크
            if len(all_items) >= total_count:
                print(f"\n✅ 모든 데이터를 찾았습니다. (총 {total_count}개)")
                break

            page_no += 1
            time.sleep(0.2)  # API 서버 부하 방지용 미세 지연

        except Exception as e:
            print(f"\n❌ 에러 발생 (페이지 {page_no}): {e}")
            break

    # 결과를 JSON 파일로 저장
    with open("tour_content_list.txt", "w", encoding="utf-8") as f:
        json.dump(all_items, f, ensure_ascii=False, indent=4)
    print("💾 'tour_content_list.txt' 파일로 저장되었습니다.")
    return all_items


def get_detail_common(service_key, list_data):
    all_items = []
    # unquote를 사용하는 것이 안전할 수 있으나, 위에서 성공하셨다면 그대로 사용

    print("🚀 양양 상세 정보 수집을 시작합니다...")

    for i, item in enumerate(list_data):
        # 32번(강원도) 중에서도 시군구 코드를 확인하면 양양만 정확히 타겟팅 가능하지만
        # 일단 강원도 전체를 보시려면 아래처럼! (양양만 하려면 item.get('sigungucode') == '5')
        if str(item.get('areacode')) == '32' and str(item.get('sigungucode')) == '5':

            content_id = item['contentid']
            title=item['title']
            url = "http://apis.data.go.kr/B551011/KorService2/detailCommon2"
            params = {
                "serviceKey": service_key,
                "MobileOS": "ETC",
                "MobileApp": "LocalFlavorApp",
                "_type": "json",
                "contentId": content_id,
                "defaultYN": "Y",
                "firstImageYN": "Y",
                "addrYN": "Y",
                "mapYN": "Y",
                "overviewYN": "Y"
            }

            try:
                response = requests.get(url, params=params, timeout=10)
                res_data = response.json()

                body = res_data.get('response', {}).get('body', {})
                items = body.get('items', {})

                if items and 'item' in items:
                    info = items['item'][0]
                    common_item={
                        "contentid": content_id,
                        "title": title, # 제목 유지
                        "overview": info.get('overview'),
                        "addr1": info.get('addr1'),
                        "firstimage": info.get('firstimage'),
                        "mapx": info.get('mapx'),
                        "mapy": info.get('mapy')
                    }
                    all_items.append(common_item)
                    # 진행 상황 출력 (한 줄에서 업데이트되게)
                    print(f"🔎 수집 중... [{len(all_items)}] {item['title']}", end='\r')

                time.sleep(0.2)  # 속도를 조금 높였습니다.

            except Exception as e:
                print(f"\n❌ 에러 ({item.get('title')}): {e}")

    # [중요] 파일 저장은 모든 루프가 끝난 뒤 "한 번만" 합니다.
    with open("yangyang_enriched.json", "w", encoding="utf-8") as f:
        json.dump(all_items, f, ensure_ascii=False, indent=4)
    with open("yangyang.txt", "w", encoding="utf-8") as f:
        json.dump(all_items, f,ensure_ascii=False, indent=4)

    print(f"\n💾 수집 완료! 총 {len(all_items)}개의 상세 데이터가 'yangyang_enriched.json'에 저장되었습니다.")
    return all_items


# 사용법: 본인의 서비스키를 넣고 실행하세요.
list_data=get_all_content_ids(SERVICE_KEY)
get_detail_common(SERVICE_KEY,list_data)

