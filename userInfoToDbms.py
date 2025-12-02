'''
[나의 프롬프트]
userinfo.csv 파일에 있는 데이터를 데이터베이스에 저장할거야.
- DBMS: sqlite
- 언어: Python 3.13.9
- 실행환경: 윈도우
- 결과물 파일명: userInfoToDbms.py
'''

# userInfoToDbms.py
# 목적: userinfo.csv 파일을 읽어 SQLite DB(userinfo.db)의 users 테이블에 저장
# 실행 환경: Windows, Python 3.13.9
# 외부 패키지 불필요(내장 sqlite3, csv 사용). CSV 인코딩은 utf-8-sig 권장.

import sqlite3
import csv
import os
from typing import Optional

# 설정
CSV_FILENAME = "userinfo.csv"   # 입력 CSV 파일(같은 폴더에 두세요)
DB_FILENAME = "userinfo.db"     # 생성될 SQLite DB 파일
TABLE_NAME = "users"            # 테이블명

def create_connection(db_file: str) -> sqlite3.Connection:
    """
    SQLite DB 연결을 생성(파일이 없으면 생성됨).
    row_factory를 지정하면 select 결과를 dict-like하게 사용 가능.
    """
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn

def create_table(conn: sqlite3.Connection):
    """
    users 테이블을 생성합니다(이미 존재하면 생성하지 않음).
    id는 기본키로 설정합니다.
    """
    sql = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        id TEXT PRIMARY KEY,
        name TEXT,
        age INTEGER,
        address TEXT,
        email TEXT
    );
    """
    conn.execute(sql)
    conn.commit()

def parse_age(age_str: str) -> Optional[int]:
    """
    age 문자열을 정수로 변환하려 시도합니다.
    변환 불가(빈값, 'N/A' 등)는 None 반환 => DB에는 NULL로 저장.
    """
    if age_str is None:
        return None
    age_str = age_str.strip()
    if age_str == "":
        return None
    try:
        # 소수나 공백 제거 후 정수 변환
        age_val = int(float(age_str))
        # 유효 범위(옵션): 1~120 등으로 제약할 수 있음
        if 1 <= age_val <= 120:
            return age_val
        else:
            return None
    except Exception:
        return None

def upsert_user(conn: sqlite3.Connection, user_row: dict):
    """
    UPSERT(INSERT ON CONFLICT DO UPDATE)를 사용하여 id 충돌 시 기존 레코드 업데이트.
    SQLite 3.24.0 이상에서 ON CONFLICT DO UPDATE 지원(대부분의 현대 환경에서 사용 가능).
    """
    sql = f"""
    INSERT INTO {TABLE_NAME} (id, name, age, address, email)
    VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(id) DO UPDATE SET
      name=excluded.name,
      age=excluded.age,
      address=excluded.address,
      email=excluded.email;
    """
    conn.execute(sql, (user_row["id"], user_row["name"], user_row["age"], user_row["address"], user_row["email"]))

def import_csv_to_sqlite(csv_path: str, db_path: str):
    # 파일 존재 확인
    if not os.path.exists(csv_path):
        print(f"오류: CSV 파일을 찾을 수 없습니다: {csv_path}")
        return

    # DB 연결 및 테이블 생성
    conn = create_connection(db_path)
    create_table(conn)

    inserted = 0
    skipped = 0
    errors = 0

    # 트랜잭션 단위로 처리: 성능과 원자성 확보
    with conn:
        try:
            # CSV 열기: utf-8-sig로 BOM 처리(윈도우에서 엑셀로 저장된 CSV 대비)
            with open(csv_path, newline='', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile, fieldnames=None)
                # 만약 CSV에 헤더가 없다면 fieldnames 인자를 제공하거나 첫 줄을 스킵하도록 구현
                # 보통 userinfo.csv는 헤더가 있으므로 DictReader가 헤더를 자동 사용합니다.
                # 안전하게 헤더가 'id','name','age','address','email'인지 확인:
                header = reader.fieldnames
                # 일부 파일이 여러 조각으로 합쳐진 경우 헤더가 반복될 수 있으니 처리
                if header is None:
                    print("CSV 헤더를 찾지 못했습니다. 파일 포맷을 확인하세요.")
                    return
                # 표준 헤더 기대
                expected = ["id", "name", "age", "address", "email"]
                # 허용: 헤더가 대소문자/공백 등으로 살짝 다른 경우를 대비해 소문자 비교
                lower_header = [h.strip().lower() for h in header]
                if lower_header != expected:
                    # 만약 파일에 헤더가 없고 바로 데이터라면 DictReader가 첫 row를 헤더로 사용하므로
                    # 그 경우 우리가 직접 처리해야 함. 여기서는 사용자에게 알리고 진행을 시도함.
                    print("CSV 헤더가 예상과 다릅니다. 현재 헤더:", header)
                    print("계속 진행하려면 Enter, 취소하려면 Ctrl+C를 누르세요.")
                    input()

                # CSV의 각 행을 순회하면서 DB에 삽입(UPSERT)
                for row in reader:
                    try:
                        # 일부 조각 파일에서는 빈 줄이나 이상한 행이 들어올 수 있으므로 필터링
                        if not row or all((v is None or str(v).strip() == "") for v in row.values()):
                            skipped += 1
                            continue

                        uid = row.get("id") or row.get("ID") or row.get("Id")
                        name = row.get("name") or row.get("NAME")
                        age_raw = row.get("age") or row.get("AGE")
                        address = row.get("address") or row.get("ADDRESS")
                        email = row.get("email") or row.get("EMAIL")

                        # 필수 필드(id) 검사
                        if uid is None or str(uid).strip() == "":
                            skipped += 1
                            continue

                        age_val = parse_age(age_raw)

                        user_row = {
                            "id": str(uid).strip(),
                            "name": (str(name).strip() if name is not None else ""),
                            "age": age_val,
                            "address": (str(address).strip() if address is not None else ""),
                            "email": (str(email).strip() if email is not None else "")
                        }

                        upsert_user(conn, user_row)
                        inserted += 1

                    except Exception as e_row:
                        errors += 1
                        print(f"행 처리 중 오류 (id={row.get('id', 'N/A')}):", e_row)
        except Exception as e:
            print("CSV 읽기/처리 중 오류:", e)
            return

    print("\n작업 완료.")
    print(f"삽입/업데이트 건수: {inserted}")
    print(f"건너뛴(빈행/무효) 건수: {skipped}")
    print(f"에러 건수: {errors}")
    print(f"생성된 DB 파일: {os.path.abspath(db_path)}")

if __name__ == "__main__":
    import_csv_to_sqlite(CSV_FILENAME, DB_FILENAME)