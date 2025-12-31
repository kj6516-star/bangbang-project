import json

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
from selenium.webdriver.common.by import By
# 1. 크롬 브라우저 실행 설정
options = webdriver.ChromeOptions()
# options.add_argument('--headless') # 창을 띄우지 않고 실행하고 싶을 때 주석 해제
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)



try:
    # 2. 페이지 접속
    url = "https://travel.naver.com/domestic/01/autoCourse"
    driver.get(url)
    time.sleep(3)

    # 3. 무한 스크롤 실행
    print("스크롤을 시작합니다. 잠시만 기다려주세요...")
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height
    print("스크롤 완료! 데이터를 수집합니다.")

    # 4. 데이터 수집 (스크롤이 끝난 후 한 번에)
    course_list = []
    # 'CourseItem_link'가 포함된 모든 a 태그 찾기
    course_cards = driver.find_elements(By.CSS_SELECTOR, "a[class*='list_course_detail_link']")

    for card in course_cards:
        try:
            # 카드 안에서 제목과 링크 추출
            title = card.find_element(By.CSS_SELECTOR, "strong[class*='list_name']").text
            link = card.get_attribute('href')

            course_list.append({
                "title": title,
                "link": link
            })
        except Exception as e:
            # 혹시나 요소를 못 찾는 카드는 건너뜁니다
            continue

    print(f"✅ 총 {len(course_list)}개의 링크를 수집했습니다!")

    # 5. JSON 파일 저장
    with open("link_list.json", "w", encoding="utf-8") as f:
        json.dump(course_list, f, ensure_ascii=False, indent=4)
    print("💾 link_list.json 파일로 저장이 완료되었습니다.")

finally:
    # 6. 브라우저 종료
    driver.quit()