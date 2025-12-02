"""
[나의 프롬프트]
대상: 이전에 작업한 파이썬 코드의 결과물인 userinfo.csv 파일
조건: 
- userinfo.csv 파일 내 age 컬럼을 기준으로 나이대별 평균 나이 도출
- userinfo.csv 파일 내 age 컬럼을 기준으로 나이대별 인원 수 도출
- 윈도우에서 실행 가능한 파이썬 코드
- 외부 라이브러리가 필요하다면 pip 를 이용한 설치 코드 포함
"""

# age_summary_windows.py
# 목적: userinfo.csv 파일의 age 컬럼을 기준으로 연령대별 평균 나이와 인원 수를 계산하여
#       콘솔에 출력하고 CSV(age_summary.csv)로 저장합니다.
#
# 실행 환경: Windows (명령 프롬프트 또는 PowerShell)
# 사용 라이브러리: pandas (설치되어 있지 않다면 'pip install pandas'로 설치하세요)

import pandas as pd
import os

# --- 설정(필요 시 수정) ---
INPUT_CSV = "userinfo.csv"       # 분석할 원본 CSV 파일 (같은 폴더에 있어야 함)
OUTPUT_SUMMARY_CSV = "age_summary.csv"  # 결과 저장 파일명
ENCODING = "utf-8-sig"           # 윈도우 엑셀에서 한글 깨짐 방지용(원래 파일도 이 인코딩이면 안전)

# --- 유틸리티: 연령대(나이대) 구간을 정의하는 함수 ---
def make_age_bins(max_age=100):
    """
    연령대(나이대) 구간을 만드는 함수.
    예: 0-9, 10-19, 20-29, ..., 90-99, 100
    반환:
      bins: 실제 수치 경계 리스트 (예: [0,10,20,...,100,101])
      labels: 각 구간의 문자열 라벨 리스트 (예: '0-9','10-19',...,'100')
    """
    # 0~9, 10~19, ..., 90~99 를 위해 0,10,20,...,100 경계 생성 후 최종 상한으로 101 추가
    bins = list(range(0, 101, 10))  # [0,10,20,...,100]
    bins.append(101)                # 마지막 구간 포함을 위해 101 추가 (100 포함)
    # 라벨 생성: 0-9, 10-19, ..., 90-99, 100
    labels = []
    for start in range(0, 100, 10):
        end = start + 9
        labels.append(f"{start}-{end}")
    labels.append("100")  # 100만 따로 라벨
    return bins, labels

def main():
    # 1) 파일 존재 확인
    if not os.path.exists(INPUT_CSV):
        print(f"오류: 입력 파일이 존재하지 않습니다: {INPUT_CSV}")
        print("userinfo.csv 파일이 현재 작업 폴더에 있는지 확인해 주세요.")
        return

    # 2) CSV 파일 읽기
    #    encoding은 원본 파일의 인코딩에 맞게 조정하세요 (utf-8-sig 권장)
    try:
        df = pd.read_csv(INPUT_CSV, encoding=ENCODING)
    except Exception as e:
        print("CSV 파일을 읽는 도중 오류가 발생했습니다:", str(e))
        print("인코딩이나 파일 포맷을 확인해 주세요.")
        return

    # 3) age 컬럼 존재 여부 확인
    if "age" not in df.columns:
        print("오류: 입력 CSV에 'age' 컬럼이 존재하지 않습니다. 컬럼명을 확인하세요.")
        print("현재 컬럼 목록:", df.columns.tolist())
        return

    # 4) age 컬럼 데이터 타입 정리: 숫자로 변환 및 결측/비정상값 처리
    #    - to_numeric으로 변환, 변환 불가 값은 NaN으로 처리
    df["age"] = pd.to_numeric(df["age"], errors="coerce")

    #    - 1~100 범위 외 값은 NaN으로 간주하고 제외(필요 시 정책 변경 가능)
    #    - NaN(결측) 카운트 확인
    total_rows = len(df)
    invalid_ages_mask = df["age"].isna() | (df["age"] < 1) | (df["age"] > 100)
    invalid_count = invalid_ages_mask.sum()
    if invalid_count > 0:
        print(f"주의: age가 유효 범위(1~100)를 벗어나거나 결측인 레코드가 {invalid_count}건 있습니다. 해당 레코드는 집계에서 제외됩니다.")
    # 유효한 연령 데이터만 남긴다
    df_valid = df.loc[~invalid_ages_mask].copy()

    # 5) 연령대(나이대) 구간 생성
    bins, labels = make_age_bins(max_age=100)
    # pandas.cut을 사용해 age를 구간화
    df_valid["age_group"] = pd.cut(df_valid["age"], bins=bins, labels=labels, right=False, include_lowest=True)

    # 6) 그룹별 통계 계산: 평균 나이(소수점 2자리)와 인원 수
    summary = df_valid.groupby("age_group").agg(
        count=("age", "size"),
        mean_age=("age", "mean")
    ).reset_index()

    # 평균 나이는 소수점 둘째 자리로 반올림
    summary["mean_age"] = summary["mean_age"].round(2)

    # 7) 빈 구간(해당 그룹이 없는 경우)도 표시하려면 모든 라벨을 보장
    # 현재 summary에는 등장한 age_group만 존재하므로, 모든 라벨을 보장한 표 생성
    all_labels_df = pd.DataFrame({"age_group": labels})
    summary_full = all_labels_df.merge(summary, on="age_group", how="left")
    # 결측값을 0 또는 NaN 처리: count는 0, mean_age는 NaN으로 두는 편이 명확
    summary_full["count"] = summary_full["count"].fillna(0).astype(int)
    # mean_age는 결측이면 빈 문자열로 바꾸어 CSV에서 보기 쉽게 처리(원하면 NaN 유지)
    summary_full["mean_age"] = summary_full["mean_age"].where(summary_full["mean_age"].notna(), "")

    # 8) 결과 출력
    print("\n=== 나이대별 요약 ===")
    print(summary_full.to_string(index=False))

    # 9) 결과를 CSV로 저장 (윈도우 엑셀 호환 인코딩)
    try:
        summary_full.to_csv(OUTPUT_SUMMARY_CSV, index=False, encoding="utf-8-sig")
        abs_path = os.path.abspath(OUTPUT_SUMMARY_CSV)
        print(f"\n결과를 '{OUTPUT_SUMMARY_CSV}'로 저장했습니다: {abs_path}")
    except Exception as e:
        print("결과 CSV 저장 중 오류 발생:", str(e))

    # 10) 요약 통계(선택): 전체 레코드 대비 유효 레코드 비율 출력
    print(f"\n총 원본 레코드 수: {total_rows}")
    print(f"유효한 age 레코드 수: {len(df_valid)} (제외된 레코드: {invalid_count})")

if __name__ == "__main__":
    main()