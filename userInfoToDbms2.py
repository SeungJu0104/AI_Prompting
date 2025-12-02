'''
[강사님 프롬프트]
사용자 정보를 저장한 csv 파일을 DBMS에 저장하고 활용하고자 한다. 
- 파일명 : userinfo.csv 
- 사용자 정보의 예 구성 : id,name,age,address,email 예 : ulj6sq,손은경,91,경상남도 천안시 동남구 봉은사2길 11,tfreeman@example.net 마케팅 담당자로서 사용자 정보를 분석하려고 한다. 
- DBMS: sqlite 
- 언어 : 파이썬 이것을 위한 파이썬 코드를 작성해 줘. 
- 윈도우에서 실행할 파이썬 코드를 작성해줘 
- 설치할 라이브러리가 있으면 미리 안내해 줘 
- 초심자도 이해할 수 있도록 쉬운 코드를 만들어줘 
- 초심자도 이해할 수 있도록 주석을 상세히 달아줘
'''

# ------------------------------------------------------------
# userinfo.csv 를 SQLite DB에 저장하고,
# 마케팅 분석(나이대별 인원 수 / 평균 나이)을 수행하는 예제 코드
#
# - DB 파일명 : userinfo.db
# - 테이블명 : users
# - CSV 파일명 : userinfo.csv
#
# 작성 대상 : 파이썬 초보자, 윈도우 환경
# ------------------------------------------------------------

import sqlite3   # SQLite DB 사용을 위한 내장 라이브러리
import csv       # CSV 파일 읽기를 위한 내장 라이브러리
import os        # 파일 존재 여부 확인용 (선택)

# ------------------------------------------------------------
# 1. 파일 및 DB 경로 설정
#    - userinfo.csv : 같은 폴더에 있다고 가정
#    - userinfo.db  : 같은 폴더에 생성됨
# ------------------------------------------------------------
CSV_FILE = "userinfo.csv"
DB_FILE = "userinfo.db"

# ------------------------------------------------------------
# 2. CSV 파일 존재 여부 확인
# ------------------------------------------------------------
if not os.path.exists(CSV_FILE):
    print(f"❌ CSV 파일({CSV_FILE})을 찾을 수 없습니다.")
    print("   이 파이썬 파일과 같은 폴더에 userinfo.csv가 있는지 확인하세요.")
    exit()

# ------------------------------------------------------------
# 3. SQLite DB 연결 및 커서 생성
#    - DB 파일이 없으면 새로 생성됨
# ------------------------------------------------------------
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# ------------------------------------------------------------
# 4. users 테이블 생성
#    - 이미 있으면 그대로 사용 (IF NOT EXISTS)
#    - id,name,age,address,email 컬럼으로 구성
# ------------------------------------------------------------
create_table_sql = """
CREATE TABLE IF NOT EXISTS users (
    id      TEXT PRIMARY KEY,   -- 사용자 ID (문자열, 중복 안되도록 기본키)
    name    TEXT,               -- 이름
    age     INTEGER,            -- 나이
    address TEXT,               -- 주소
    email   TEXT                -- 이메일
);
"""
cursor.execute(create_table_sql)

# 기존 데이터가 있으면 깨끗하게 비우고 다시 넣고 싶다면 아래 주석을 해제하세요.
# cursor.execute("DELETE FROM users")

# ------------------------------------------------------------
# 5. CSV 파일을 읽어서 DB에 저장
#    - CSV는 헤더(id,name,age,address,email)가 있다고 가정
# ------------------------------------------------------------
with open(CSV_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)  # 첫 줄을 헤더로 사용

    # 한 줄씩 읽어서 DB에 INSERT
    for row in reader:
        user_id = row.get("id")
        name = row.get("name")
        age_str = row.get("age")
        address = row.get("address")
        email = row.get("email")

        # age는 정수형으로 변환 (예외 발생 방지를 위해 처리)
        try:
            age = int(age_str)
        except (TypeError, ValueError):
            age = None  # 나이가 잘못된 값이면 NULL로 저장

        # REPLACE INTO를 쓰면 같은 id가 있을 때 기존 것을 덮어쓴다.
        insert_sql = """
        REPLACE INTO users (id, name, age, address, email)
        VALUES (?, ?, ?, ?, ?);
        """
        cursor.execute(insert_sql, (user_id, name, age, address, email))

# 변경사항을 DB에 실제로 반영
conn.commit()
print("✅ CSV 데이터를 SQLite DB(userinfo.db)에 성공적으로 저장했습니다.")

# ------------------------------------------------------------
# 6. 마케팅 분석 : 나이대별 인원 수, 평균 나이 계산
#
#   - 나이대 계산 방식 :
#       0~9   → 0대
#       10~19 → 10대
#       20~29 → 20대  ...
#
#   - age/10 은 정수 나누기(예: 25/10 = 2),
#     거기에 다시 *10 하면 20, 즉 '20대'가 됨
# ------------------------------------------------------------

age_group_sql = """
SELECT
    (age / 10) * 10 AS age_group,   -- 0,10,20,30... 형태
    COUNT(*) AS cnt,               -- 해당 나이대 인원 수
    AVG(age) AS avg_age            -- 해당 나이대 평균 나이
FROM users
WHERE age IS NOT NULL              -- 나이가 NULL인 데이터는 제외
GROUP BY (age / 10) * 10
ORDER BY age_group;
"""

cursor.execute(age_group_sql)
rows = cursor.fetchall()

print("\n📊 나이대별 사용자 분석 결과")
print("====================================")
for age_group, cnt, avg_age in rows:
    # age_group 값이 0이면 '0대', 10이면 '10대' 이런 식으로 표시
    label = f"{age_group}대"
    # 평균 나이는 소수점 둘째 자리까지 반올림해서 표시
    avg_age_rounded = round(avg_age, 2)
    print(f"{label:<5} : {cnt:>3}명, 평균 나이 {avg_age_rounded}세")
print("====================================")
print("분석 완료!")

# ------------------------------------------------------------
# 7. 마무리 : 연결 종료
# ------------------------------------------------------------
conn.close()
