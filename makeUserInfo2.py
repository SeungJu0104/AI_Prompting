'''
[강사님 프롬프트]
테스트 10년차 전문가로서 웹 서비스의 기능을 테스트 하기 위해서 사용자 계정정보가 필요하다. 
다음 기준에 따라 사용자 계정 정보를 100건 만든다. 
- 아이디 : 영문 7자 이내 (예: chris) - 이름: 한국사람 (성이름 순서) (김윤수) 
- 나이 : 1~100 사이의 숫자. ( 15 ) 
- 주소 : 대한민국 주소 (도, 시, 군 포함) (경기도 안양시 평촌) 
- 이메일 : 영문 이메일 이것을 위한 파이썬 코드를 작성해 줘 <제약사항> 
- 윈도우에서 실행할 파이썬 코드를 작성해줘 
- 설치할 라이브러리가 있으면 미리 안내해 줘 
- 초심자도 이해할 수 있도록 쉬운 코드를 만들어줘 
- 초심자도 이해할 수 있도록 주석을 상세히 달아줘
'''

# --------------------------------------------------------------
# 사용자 계정 정보 100건 생성하여 userinfo.csv로 저장하는 코드
# - ID: 영문 7자 이내
# - 이름: 한국 이름
# - 나이: 1~100
# - 주소: 대한민국 주소(도/시/군 포함)
# - 이메일: 영문 이메일
#
# 초심자도 이해할 수 있도록 상세한 주석 포함
# --------------------------------------------------------------

from faker import Faker
import random
import csv

# Faker 객체 생성 (ko_KR 옵션으로 한국 이름/주소 생성 가능)
fake = Faker("ko_KR")

# 영문 이메일, 영문 ID를 위한 별도 faker 생성
fake_en = Faker()

# --------------------------------------------------------------
# 랜덤 ID 생성 함수
# 영문 소문자와 숫자를 조합하여 3~7 글자의 ID를 만든다.
# 예: chris, test12, abcd123
# --------------------------------------------------------------
def generate_random_id():
    length = random.randint(3, 7)  # ID 길이를 3~7 사이로 랜덤 선택
    letters = "abcdefghijklmnopqrstuvwxyz0123456789"
    return "".join(random.choice(letters) for _ in range(length))


# --------------------------------------------------------------
# CSV 파일 생성 및 데이터 저장
# --------------------------------------------------------------
filename = "userinfo.csv"

with open(filename, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    # CSV 헤더 작성
    writer.writerow(["id", "name", "age", "address", "email"])

    # 총 100건의 사용자 정보를 생성
    for _ in range(100):
        user_id = generate_random_id()
        name = fake.name()             # 한국 이름 자동 생성
        age = random.randint(1, 100)   # 1~100세
        address = fake.address().replace("\n", " ")  # 줄바꿈 제거

        # 영문 이메일 생성
        # 예: john.smith@example.com
        email = fake_en.email()

        # CSV 작성
        writer.writerow([user_id, name, age, address, email])

# --------------------------------------------------------------
# 완료 메시지 출력
# --------------------------------------------------------------
print(f"생성 완료! {filename} 파일이 저장되었습니다.")
