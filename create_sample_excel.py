"""
샘플 엑셀 파일 생성
급여 입력을 위한 템플릿 엑셀 파일을 생성합니다.
"""

import pandas as pd


def create_sample_excel(filename="급여입력.xlsx"):
    """
    급여 입력용 샘플 엑셀 파일 생성

    Args:
        filename: 생성할 엑셀 파일명
    """
    # 샘플 데이터
    data = {
        '급여지급월': ['2025-01', '2025-01', '2025-01'],
        '사원번호': ['EMP-2024-001', 'EMP-2024-002', 'EMP-2024-003'],
        '성명': ['홍길동', '김철수', '이영희'],
        '주민등록번호': ['850315-1234567', '900520-1234567', '950710-2234567'],
        '부서': ['IT개발팀', '영업팀', '인사팀'],
        '직급': ['차장', '과장', '대리'],
        '기본급': [4000000, 3500000, 3000000],
        '식대': [150000, 150000, 150000],
        '교통비': [100000, 100000, 100000],
        '기타 수당': [50000, 50000, 50000],
        '은행명': ['신한은행', '국민은행', '우리은행'],
        '계좌번호': ['110-123-456789', '123-456-789012', '1002-345-678901']
    }

    # 데이터프레임 생성
    df = pd.DataFrame(data)

    # 엑셀 파일로 저장
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='급여입력')

        # 워크시트 가져오기
        worksheet = writer.sheets['급여입력']

        # 열 너비 조정
        worksheet.column_dimensions['A'].width = 12  # 급여지급월
        worksheet.column_dimensions['B'].width = 15  # 사원번호
        worksheet.column_dimensions['C'].width = 10  # 성명
        worksheet.column_dimensions['D'].width = 16  # 주민등록번호
        worksheet.column_dimensions['E'].width = 12  # 부서
        worksheet.column_dimensions['F'].width = 8   # 직급
        worksheet.column_dimensions['G'].width = 12  # 기본급
        worksheet.column_dimensions['H'].width = 10  # 식대
        worksheet.column_dimensions['I'].width = 10  # 교통비
        worksheet.column_dimensions['J'].width = 12  # 기타 수당
        worksheet.column_dimensions['K'].width = 12  # 은행명
        worksheet.column_dimensions['L'].width = 18  # 계좌번호

    print(f"샘플 엑셀 파일이 생성되었습니다: {filename}")
    print(f"\n컬럼 설명:")
    print("- 급여지급월: 급여 지급 연월 (예: 2025-01)")
    print("- 사원번호: 직원의 고유 번호 (예: EMP-2024-001)")
    print("- 성명: 직원 이름")
    print("- 주민등록번호: 주민등록번호 13자리 (예: 850315-1234567)")
    print("  * 만 60세 이상은 국민연금 공제 제외")
    print("  * PDF 파일 암호는 주민번호 뒷자리 7자리")
    print("- 부서: 소속 부서명")
    print("- 직급: 직급 (차장, 과장, 대리 등)")
    print("- 기본급: 기본 급여")
    print("- 식대: 식사 보조비 (비과세, 최대 20만원)")
    print("- 교통비: 교통 보조비 (비과세, 최대 20만원)")
    print("- 기타 수당: 추가 수당")
    print("- 은행명: 급여 입금 은행")
    print("- 계좌번호: 급여 입금 계좌번호")


if __name__ == "__main__":
    create_sample_excel()
