"""
엑셀 기반 급여명세서 생성 프로그램
엑셀 파일에서 직원 정보를 읽어 급여명세서를 생성합니다.
"""

import pandas as pd
from salary_calculator import SalaryCalculator
from generate_salary_statement import (
    generate_salary_statement_text,
    print_salary_statement,
    save_salary_statement
)
from pdf_generator import create_salary_pdf
import os
from datetime import datetime


def read_salary_data_from_excel(excel_file):
    """
    엑셀 파일에서 급여 데이터 읽기

    Args:
        excel_file: 엑셀 파일 경로

    Returns:
        직원 급여 데이터 리스트
    """
    try:
        # 엑셀 파일 읽기
        df = pd.read_excel(excel_file, sheet_name='급여입력')

        # 필수 컬럼 확인
        required_columns = ['급여지급월', '사원번호', '성명', '기본급', '주민등록번호']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"필수 컬럼이 없습니다: {col}")

        # 선택적 컬럼 기본값 설정
        if '부서' not in df.columns:
            df['부서'] = 'IT개발팀'
        if '직급' not in df.columns:
            df['직급'] = '사원'
        if '연장근로수당' not in df.columns:
            df['연장근로수당'] = 0
        if '상여금' not in df.columns:
            df['상여금'] = 0
        if '식대' not in df.columns:
            df['식대'] = 0
        if '교통비' not in df.columns:
            df['교통비'] = 0
        if '기타 수당' not in df.columns:
            df['기타 수당'] = 0
        if '은행명' not in df.columns:
            df['은행명'] = '신한은행'
        if '계좌번호' not in df.columns:
            df['계좌번호'] = '110-123-456789'

        # NaN 값을 0 또는 기본값으로 변경
        df = df.fillna({'연장근로수당': 0, '상여금': 0, '식대': 0, '교통비': 0, '기타 수당': 0})
        df['부서'] = df['부서'].fillna('IT개발팀')
        df['직급'] = df['직급'].fillna('사원')
        df['은행명'] = df['은행명'].fillna('신한은행')
        df['계좌번호'] = df['계좌번호'].fillna('110-123-456789')

        # 데이터를 딕셔너리 리스트로 변환
        employees = []
        for _, row in df.iterrows():
            resident_num = str(row['주민등록번호'])
            employee = {
                'payment_month': str(row['급여지급월']),
                'id': str(row['사원번호']),
                'name': str(row['성명']),
                'resident_number': resident_num,
                'department': str(row['부서']),
                'position': str(row['직급']),
                'base_salary': int(row['기본급']),
                'overtime_pay': int(row.get('연장근로수당', 0)),
                'bonus': int(row.get('상여금', 0)),
                'meal_allowance': int(row['식대']),
                'transportation': int(row['교통비']),
                'other_allowance': int(row['기타 수당']),
                'bank': str(row['은행명']),
                'account': str(row['계좌번호'])
            }
            employees.append(employee)

        return employees

    except FileNotFoundError:
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {excel_file}")
    except Exception as e:
        raise Exception(f"엑셀 파일을 읽는 중 오류가 발생했습니다: {str(e)}")


def generate_statements_from_excel(excel_file, output_dir="salary_statements",
                                   print_to_console=True, save_to_file=True,
                                   output_format="pdf"):
    """
    엑셀 파일에서 급여명세서 생성

    Args:
        excel_file: 엑셀 파일 경로
        output_dir: 저장할 디렉토리
        print_to_console: 콘솔에 출력 여부
        save_to_file: 파일로 저장 여부
        output_format: 출력 형식 ("txt" 또는 "pdf")

    Returns:
        생성된 파일 경로 리스트
    """
    print(f"\n엑셀 파일 읽는 중: {excel_file}")

    # 엑셀 데이터 읽기
    employees = read_salary_data_from_excel(excel_file)
    print(f"총 {len(employees)}명의 직원 데이터를 읽었습니다.\n")

    saved_files = []

    # 각 직원의 급여명세서 생성
    for i, emp in enumerate(employees, 1):
        print(f"[{i}/{len(employees)}] {emp['name']} ({emp['id']}) 처리 중...")

        # 콘솔 출력
        if print_to_console:
            print(f"\n{'='*60}")
            print(f"{'급 여 명 세 서':^56}")
            print(f"{'='*60}")
            print(f"성명: {emp['name']:<15} 사번: {emp['id']}")
            print(f"부서: {emp['department']:<15} 직급: {emp['position']}")
            print(f"{'-'*60}")
            print(f"\n{'[지급 항목]':^60}")
            print(f"{'-'*60}")
            print(f"{'기본급':<30} {emp['base_salary']:>15,}원")
            print(f"{'식대':<30} {emp['meal_allowance']:>15,}원")
            print(f"{'교통비':<30} {emp['transportation']:>15,}원")
            print(f"{'기타 수당':<30} {emp['other_allowance']:>15,}원")

            # 계산
            calc = SalaryCalculator(
                emp['base_salary'],
                emp['overtime_pay'],
                emp['bonus'],
                emp['meal_allowance'],
                emp['transportation'],
                emp['other_allowance'],
                emp['resident_number']
            )

            print(f"{'-'*60}")
            print(f"{'지급총액':<30} {calc.calculate_total_salary():>15,}원")
            print(f"\n{'[공제 항목]':^60}")
            print(f"{'-'*60}")
            print(f"{'국민연금':<30} {calc.calculate_national_pension():>15,}원")
            print(f"{'건강보험':<30} {calc.calculate_health_insurance():>15,}원")
            print(f"{'장기요양보험':<30} {calc.calculate_long_term_care():>15,}원")
            print(f"{'고용보험':<30} {calc.calculate_employment_insurance():>15,}원")
            print(f"{'소득세':<30} {calc.calculate_income_tax():>15,}원")
            print(f"{'지방소득세':<30} {calc.calculate_local_income_tax():>15,}원")
            print(f"{'-'*60}")
            print(f"{'공제총액':<30} {calc.calculate_total_deductions():>15,}원")
            print(f"{'='*60}")
            print(f"{'실 수 령 액':<30} {calc.calculate_net_salary():>15,}원")
            print(f"{'='*60}")
            print(f"은행: {emp['bank']} / 계좌: {emp['account']}")
            print()

        # 파일 저장
        if save_to_file:
            if output_format.lower() == "pdf":
                # 급여 계산
                calculator = SalaryCalculator(
                    emp['base_salary'],
                    emp['overtime_pay'],
                    emp['bonus'],
                    emp['meal_allowance'],
                    emp['transportation'],
                    emp['other_allowance'],
                    emp['resident_number']
                )
                details = calculator.get_salary_details()

                # 직원 정보
                employee_data = {
                    'payment_month': emp['payment_month'],
                    'name': emp['name'],
                    'id': emp['id'],
                    'resident_number': emp['resident_number'],
                    'department': emp['department'],
                    'position': emp['position'],
                    'bank': emp['bank'],
                    'account': emp['account']
                }

                # PDF로 저장 (주민번호 뒷자리로 암호화)
                filepath = create_salary_pdf(
                    employee_data=employee_data,
                    calculator_details=details,
                    output_dir=output_dir
                )
            else:
                # 텍스트 파일로 저장
                filepath = save_salary_statement(
                    employee_name=emp['name'],
                    employee_id=emp['id'],
                    base_salary=emp['base_salary'],
                    overtime_pay=emp['overtime_pay'],
                    bonus=emp['bonus'],
                    meal_allowance=emp['meal_allowance'],
                    output_dir=output_dir
                )
            saved_files.append(filepath)
            print(f"저장 완료: {filepath}\n")

    return saved_files


def create_summary_excel(excel_file, output_file="급여명세서_요약.xlsx"):
    """
    급여명세서 요약 엑셀 파일 생성

    Args:
        excel_file: 입력 엑셀 파일
        output_file: 출력 엑셀 파일
    """
    # 엑셀 데이터 읽기
    employees = read_salary_data_from_excel(excel_file)

    # 요약 데이터 생성
    summary_data = []
    for emp in employees:
        # 급여 계산
        calculator = SalaryCalculator(
            emp['base_salary'],
            emp['overtime_pay'],
            emp['bonus'],
            emp['meal_allowance'],
            emp['transportation'],
            emp['other_allowance'],
            emp['resident_number']
        )

        summary = {
            '급여지급월': emp['payment_month'],
            '사원번호': emp['id'],
            '성명': emp['name'],
            '기본급': emp['base_salary'],
            '연장근로수당': emp['overtime_pay'],
            '상여금': emp['bonus'],
            '식대': emp['meal_allowance'],
            '교통비': emp['transportation'],
            '기타수당': emp['other_allowance'],
            '지급총액': calculator.calculate_total_salary(),
            '국민연금(직원)': calculator.calculate_national_pension(),
            '건강보험(직원)': calculator.calculate_health_insurance(),
            '장기요양(직원)': calculator.calculate_long_term_care(),
            '고용보험(직원)': calculator.calculate_employment_insurance(),
            '소득세': calculator.calculate_income_tax(),
            '지방소득세': calculator.calculate_local_income_tax(),
            '공제총액': calculator.calculate_total_deductions(),
            '실수령액': calculator.calculate_net_salary(),
            '국민연금(회사)': calculator.calculate_company_national_pension(),
            '건강보험(회사)': calculator.calculate_company_health_insurance(),
            '장기요양(회사)': calculator.calculate_company_long_term_care(),
            '고용보험(회사)': calculator.calculate_company_employment_insurance(),
            '산재보험(회사)': calculator.calculate_workers_compensation(),
            '회사부담합계': calculator.calculate_total_company_contribution()
        }
        summary_data.append(summary)

    # 데이터프레임 생성
    df = pd.DataFrame(summary_data)

    # 엑셀 파일로 저장
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='급여요약')

        # 워크시트 가져오기
        worksheet = writer.sheets['급여요약']

        # 열 너비 자동 조정
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except (TypeError, ValueError):
                    pass
            adjusted_width = min(max_length + 2, 20)
            worksheet.column_dimensions[column_letter].width = adjusted_width

    print(f"\n요약 엑셀 파일이 생성되었습니다: {output_file}")
    return output_file


def main():
    """메인 함수"""
    import sys

    # 명령행 인수 확인
    excel_file = "급여입력.xlsx"
    output_format = "pdf"  # 기본값: PDF

    if len(sys.argv) > 1:
        excel_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_format = sys.argv[2]

    # 파일 존재 확인
    if not os.path.exists(excel_file):
        print(f"오류: '{excel_file}' 파일을 찾을 수 없습니다.")
        print(f"\n사용법:")
        print(f"  python excel_salary_generator.py [엑셀파일명] [출력형식]")
        print(f"\n출력형식:")
        print(f"  pdf  - PDF 파일로 생성 (기본값)")
        print(f"  txt  - 텍스트 파일로 생성")
        print(f"\n예제:")
        print(f"  python excel_salary_generator.py 급여입력.xlsx pdf")
        print(f"  python excel_salary_generator.py 급여입력.xlsx txt")
        print(f"\n샘플 엑셀 파일을 생성하려면:")
        print(f"  python create_sample_excel.py")
        return

    try:
        # 급여명세서 생성
        print("=" * 60)
        print("급여명세서 생성 프로그램")
        print(f"출력 형식: {output_format.upper()}")
        print("=" * 60)

        saved_files = generate_statements_from_excel(
            excel_file,
            output_dir="salary_statements",
            print_to_console=True,
            save_to_file=True,
            output_format=output_format
        )

        # 요약 엑셀 생성
        summary_file = create_summary_excel(excel_file)

        # 완료 메시지
        print("\n" + "=" * 60)
        print(f"처리 완료!")
        print(f"- 생성된 급여명세서: {len(saved_files)}개")
        print(f"- 저장 위치: salary_statements/")
        print(f"- 파일 형식: {output_format.upper()}")
        print(f"- 요약 파일: {summary_file}")
        print("=" * 60)

    except Exception as e:
        print(f"\n오류가 발생했습니다: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
