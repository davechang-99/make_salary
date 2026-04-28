"""
급여명세서 생성 프로그램
salary_calculator.py를 사용하여 급여명세서를 출력하고 저장합니다.
"""

from salary_calculator import SalaryCalculator
from datetime import datetime
import os


def format_currency(amount):
    """금액을 원화 형식으로 포맷"""
    return f"{amount:,}원"


def print_separator(char="=", length=60):
    """구분선 출력"""
    print(char * length)


def generate_salary_statement_text(employee_name, employee_id, base_salary,
                                  overtime_pay=0, bonus=0, meal_allowance=0):
    """
    급여명세서 텍스트 생성

    Args:
        employee_name: 직원 이름
        employee_id: 사원 번호
        base_salary: 기본급
        overtime_pay: 연장근로수당
        bonus: 상여금
        meal_allowance: 식대

    Returns:
        급여명세서 문자열
    """
    # 급여 계산
    calculator = SalaryCalculator(base_salary, overtime_pay, bonus, meal_allowance)
    details = calculator.get_salary_details()

    # 현재 날짜
    current_date = datetime.now().strftime("%Y년 %m월")

    # 명세서 텍스트 생성
    lines = []
    lines.append("=" * 60)
    lines.append(f"{'급 여 명 세 서':^56}")
    lines.append("=" * 60)
    lines.append(f"지급월: {current_date:<20} 성명: {employee_name}")
    lines.append(f"사원번호: {employee_id}")
    lines.append("-" * 60)

    # 지급 항목
    lines.append(f"\n{'[지급 항목]':^56}")
    lines.append("-" * 60)
    for item, amount in details['지급항목'].items():
        if item == '지급총액':
            lines.append("-" * 60)
            lines.append(f"{item:<30} {format_currency(amount):>25}")
        else:
            lines.append(f"{item:<30} {format_currency(amount):>25}")

    # 공제 항목
    lines.append(f"\n{'[공제 항목]':^56}")
    lines.append("-" * 60)
    for item, amount in details['공제항목'].items():
        if item == '공제총액':
            lines.append("-" * 60)
            lines.append(f"{item:<30} {format_currency(amount):>25}")
        else:
            lines.append(f"{item:<30} {format_currency(amount):>25}")

    # 실수령액
    lines.append("=" * 60)
    lines.append(f"{'실 수 령 액':<30} {format_currency(details['실수령액']):>25}")
    lines.append("=" * 60)
    lines.append("")

    return "\n".join(lines)


def print_salary_statement(employee_name, employee_id, base_salary,
                          overtime_pay=0, bonus=0, meal_allowance=0):
    """
    급여명세서 출력

    Args:
        employee_name: 직원 이름
        employee_id: 사원 번호
        base_salary: 기본급
        overtime_pay: 연장근로수당
        bonus: 상여금
        meal_allowance: 식대
    """
    statement = generate_salary_statement_text(
        employee_name, employee_id, base_salary,
        overtime_pay, bonus, meal_allowance
    )
    print(statement)


def save_salary_statement(employee_name, employee_id, base_salary,
                         overtime_pay=0, bonus=0, meal_allowance=0,
                         output_dir="salary_statements"):
    """
    급여명세서를 텍스트 파일로 저장

    Args:
        employee_name: 직원 이름
        employee_id: 사원 번호
        base_salary: 기본급
        overtime_pay: 연장근로수당
        bonus: 상여금
        meal_allowance: 식대
        output_dir: 저장할 디렉토리

    Returns:
        저장된 파일 경로
    """
    # 출력 디렉토리 생성
    os.makedirs(output_dir, exist_ok=True)

    # 파일명 생성 (날짜_사원번호_이름.txt)
    current_date = datetime.now().strftime("%Y%m")
    filename = f"{current_date}_{employee_id}_{employee_name}.txt"
    filepath = os.path.join(output_dir, filename)

    # 명세서 텍스트 생성
    statement = generate_salary_statement_text(
        employee_name, employee_id, base_salary,
        overtime_pay, bonus, meal_allowance
    )

    # 파일 저장
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(statement)

    return filepath


def main():
    """메인 함수 - 샘플 급여명세서 출력 및 저장"""

    print("\n급여명세서 생성 중...\n")

    # 직원 정보 리스트
    employees = [
        {
            "name": "홍길동",
            "id": "2024001",
            "base_salary": 3000000,
            "overtime_pay": 300000,
            "bonus": 0,
            "meal_allowance": 200000
        },
        {
            "name": "김철수",
            "id": "2024002",
            "base_salary": 5000000,
            "overtime_pay": 500000,
            "bonus": 1000000,
            "meal_allowance": 200000
        },
        {
            "name": "이영희",
            "id": "2024003",
            "base_salary": 2100000,
            "overtime_pay": 0,
            "bonus": 0,
            "meal_allowance": 150000
        }
    ]

    # 각 직원의 급여명세서 출력 및 저장
    for emp in employees:
        # 화면에 출력
        print_salary_statement(
            employee_name=emp["name"],
            employee_id=emp["id"],
            base_salary=emp["base_salary"],
            overtime_pay=emp["overtime_pay"],
            bonus=emp["bonus"],
            meal_allowance=emp["meal_allowance"]
        )

        # 파일로 저장
        filepath = save_salary_statement(
            employee_name=emp["name"],
            employee_id=emp["id"],
            base_salary=emp["base_salary"],
            overtime_pay=emp["overtime_pay"],
            bonus=emp["bonus"],
            meal_allowance=emp["meal_allowance"]
        )
        print(f"저장 완료: {filepath}\n")

    print(f"\n모든 급여명세서가 'salary_statements' 폴더에 저장되었습니다.")


if __name__ == "__main__":
    main()
