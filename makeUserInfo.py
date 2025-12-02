# 프롬프트를 이용한 CSV 파일 생성
""" 
[나의 프롬프트]
테스트 10년차 전문가로서 웹 서비스의 기능을 테스트 하기 위해서 사용자 계정정보가 필요하다.
다음 기준에 따라 사용자 계정 정보를 100건 만든다.
- 아이디 : 영문 7자 이내   (예: chris)
- 이름: 한국사람 (성이름 순서)  (김윤수)
- 나이 : 1~100 사이의 숫자.  ( 15 )
- 주소 : 대한민국 주소 (도, 시, 군 포함) (경기도 안양시 평촌)
- 이메일 : 영문 이메일 ( kchris000@example.com )
결과물은 userinfo.csv로 저장

상황과 조건에 맞는 윈도우에서 실행 가능한 파이썬 코드 작성해줘.
해당 코드에 상세한 주석까지 포함해줘.
"""

# userinfo_generate_windows_commented.py
# 초심자용 상세 주석 포함 파일
#
# 목적: 테스트용 더미 사용자 100건을 생성하여 userinfo.csv로 저장
# 필드: id, name, age, address, email
# 윈도우에서 엑셀로 열어도 한글이 깨지지 않도록 UTF-8 BOM(utf-8-sig)으로 저장

# --- 표준 및 외부 라이브러리 임포트 ---
# faker: 한글 이름과 한국 주소 생성을 돕는 라이브러리
# pandas: 테이블 형태의 데이터를 CSV로 저장하기 편리한 라이브러리
# random, string: 랜덤 값 생성에 사용
# os: 생성된 파일의 절대 경로 출력시에 사용
from faker import Faker
import pandas as pd
import random
import string
import os

# === 설정 섹션 (사용자가 필요에 맞춰 수정할 부분) ===
NUM_USERS = 100          # 생성할 더미 사용자 수
CSV_FILENAME = "userinfo.csv"  # 저장할 CSV 파일명
SEED = 42                # 재현성(같은 결과를 재생하려면 숫자를 고정). 매번 다른 값을 원하면 None으로 설정

# 이메일에 사용할 도메인 목록 (필요 시 도메인 추가/제거)
DOMAINS = ["example.com", "testmail.com", "mailinator.com", "sample.org", "email.com"]

# === Faker 초기화 ===
# Faker('ko_KR')로 설정하면 한글 이름과 한국 주소 형식이 생성됩니다.
fake = Faker("ko_KR")

# 재현성을 위해 시드(seed)를 고정하는 코드입니다.
# seed를 설정하면 코드 실행 시마다 동일한 더미 데이터가 생성됩니다.
if SEED is not None:
    random.seed(SEED)   # Python의 random 모듈 시드
    Faker.seed(SEED)    # Faker 라이브러리 시드

# === 보조 함수: 아이디 생성 ===
def make_id(existing_ids, max_len=7, min_len=3):
    """
    영문 소문자만 사용한 아이디 생성 함수(중복 방지).
    - existing_ids: 이미 생성된 아이디를 담은 집합(set) (중복 방지용)
    - max_len/min_len: 생성할 아이디의 길이 범위 (요구사항: 최대 7자)
    반환: 중복이 아닌 새 아이디 문자열
    동작 설명:
    - 반복문으로 랜덤한 길이의 문자열을 만들고, 기존 집합에 없으면 반환
    - 너무 많은 시도 후에도 생성되지 않으면 예외 발생
    """
    for _ in range(10000):  # 충분한 재시도 횟수
        length = random.randint(min_len, max_len)  # 길이 무작위 선택 (예: 3~7)
        candidate = ''.join(random.choices(string.ascii_lowercase, k=length))  # 소문자 영문자만 사용
        if candidate not in existing_ids:
            existing_ids.add(candidate)
            return candidate
    # 만약 중복 때문에 생성이 안되면 예외 발생(실제 환경에서는 길이 확장 또는 숫자 추가 권장)
    raise RuntimeError("아이디 생성 실패: 중복으로 인해 새로운 아이디를 생성할 수 없습니다.")

# === 보조 함수: 이메일 생성 ===
def make_email(uid):
    """
    간단한 이메일 생성 함수.
    - uid를 로컬 파트로 사용하고, 도메인은 DOMAINS에서 무작위 선택.
    예: uid@example.com
    """
    return f"{uid}@{random.choice(DOMAINS)}"

# === 보조 함수: 주소 정리 ===
def sanitize_address(addr):
    """
    Faker의 주소는 개행문자('\\n')을 포함할 수 있으므로 한 줄로 변환.
    - 개행을 공백으로 바꾸고 앞뒤 공백을 제거함.
    """
    return addr.replace("\n", " ").strip()

# === 메인 함수: 사용자 목록 생성 ===
def generate_users(n):
    """
    n개의 사용자 레코드를 생성하여 리스트로 반환.
    각 레코드는 딕셔너리 형태: { "id":..., "name":..., "age":..., "address":..., "email":... }
    """
    rows = []
    ids = set()  # 중복 체크용 집합
    for i in range(n):
        # 1) 아이디 생성 (중복 방지)
        uid = make_id(ids, max_len=7, min_len=3)
        # 2) 이름 생성: Faker의 name()이 한국식 '성 이름' 형태로 반환(예: 박지은)
        name = fake.name()
        # 3) 나이: 요구사항에 맞게 1~100 사이 랜덤 정수
        age = random.randint(1, 100)
        # 4) 주소: Faker의 address()를 한 줄로 정리
        address = sanitize_address(fake.address())
        # 5) 이메일: 아이디 기반 이메일 생성
        email = make_email(uid)

        # 생성된 레코드를 리스트에 추가
        rows.append({
            "id": uid,
            "name": name,
            "age": age,
            "address": address,
            "email": email
        })
    return rows

# === CSV 저장 함수 ===
def save_to_csv(rows, filename):
    """
    pandas DataFrame으로 변환 후 CSV로 저장.
    - encoding='utf-8-sig'를 사용하여 윈도우 엑셀에서 한글 깨짐을 방지합니다.
    - index=False로 인덱스 열을 포함하지 않음.
    """
    df = pd.DataFrame(rows, columns=["id", "name", "age", "address", "email"])
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    return df

# === 스크립트 직접 실행 시 동작 ===
if __name__ == "__main__":
    # 사용자에게 현재 진행 상황을 알려주기 위한 출력
    print("사용자 더미 데이터 생성 시작...")
    # 실제 데이터 생성 호출
    users = generate_users(NUM_USERS)
    # 생성된 데이터를 CSV로 저장
    df = save_to_csv(users, CSV_FILENAME)
    # 생성된 파일의 절대 경로 출력(윈도우에서 파일 위치 확인에 편리)
    abs_path = os.path.abspath(CSV_FILENAME)
    print(f"userinfo.csv 파일을 생성했습니다: {abs_path}")
    print(f"총 레코드 수: {len(df)}")
    print("\n샘플 10건 출력(콘솔):")
    # 콘솔에 샘플 10건을 테이블 형태로 예쁘게 출력
    print(df.head(10).to_string(index=False))