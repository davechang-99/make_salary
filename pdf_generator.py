"""
PDF 급여명세서 생성 모듈
fpdf2를 사용하여 급여명세서를 PDF로 생성합니다.
"""

from fpdf import FPDF
from datetime import datetime
import os
from PyPDF2 import PdfReader, PdfWriter


def format_currency(amount):
    """금액을 원화 형식으로 포맷"""
    return f"{amount:,}"


class SalaryPDF(FPDF):
    """급여명세서 PDF 생성 클래스"""

    def __init__(self):
        super().__init__()
        self.add_page()
        # 나눔고딕 폰트 추가
        self.add_font('NanumGothic', '', '/usr/share/fonts/truetype/nanum/NanumGothic.ttf', uni=True)
        self.add_font('NanumGothic', 'B', '/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf', uni=True)


def create_salary_pdf(employee_data, calculator_details, output_dir="salary_statements"):
    """
    급여명세서 PDF 생성

    Args:
        employee_data: 직원 정보 딕셔너리
        calculator_details: 급여 계산 상세 정보
        output_dir: 저장할 디렉토리

    Returns:
        저장된 파일 경로
    """
    # 출력 디렉토리 생성
    os.makedirs(output_dir, exist_ok=True)

    # PDF 생성
    pdf = SalaryPDF()

    # 여백 설정
    margin = 15
    pdf.set_left_margin(margin)
    pdf.set_right_margin(margin)

    # 급여지급월 (employee_data에서 가져오기, 없으면 현재 날짜 사용)
    payment_month = employee_data.get('payment_month', datetime.now().strftime("%Y-%m"))
    try:
        # payment_month가 'YYYY-MM' 형식인 경우
        year, month = payment_month.split('-')
        pay_date = f"{year}년 {int(month):02d}월"
        year_month = f"{year}년 {int(month):02d}월 25일"
    except (ValueError, AttributeError):
        # 형식이 다를 경우 현재 날짜 사용
        pay_date = datetime.now().strftime("%Y년 %m월")
        year_month = datetime.now().strftime("%Y년 %m월 25일")

    # 제목
    pdf.set_font('NanumGothic', 'B', 18)
    pdf.cell(0, 10, '급 여 명 세 서', 0, 1, 'C')
    pdf.ln(3)

    # 회사명 (우측 정렬)
    pdf.set_font('NanumGothic', '', 9)
    pdf.cell(0, 6, '스마트코아솔루션 주식회사', 0, 1, 'R')
    pdf.ln(5)

    # 테두리 시작
    start_y = pdf.get_y()

    # 상단 정보 테이블
    pdf.set_font('NanumGothic', '', 10)

    # 첫 번째 행
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(45, 8, '성명', 1, 0, 'C', True)
    pdf.cell(45, 8, employee_data.get('name', ''), 1, 0, 'C')
    pdf.cell(45, 8, '사번', 1, 0, 'C', True)
    pdf.cell(45, 8, employee_data.get('id', ''), 1, 1, 'C')

    # 두 번째 행
    pdf.cell(45, 8, '부서', 1, 0, 'C', True)
    pdf.cell(45, 8, employee_data.get('department', 'IT개발팀'), 1, 0, 'C')
    pdf.cell(45, 8, '직급', 1, 0, 'C', True)
    pdf.cell(45, 8, employee_data.get('position', '선임연구원'), 1, 1, 'C')

    # 세 번째 행
    pdf.cell(45, 8, '지급기간', 1, 0, 'C', True)
    pdf.cell(45, 8, pay_date, 1, 0, 'C')
    pdf.cell(45, 8, '지급일', 1, 0, 'C', True)
    pdf.cell(45, 8, year_month, 1, 1, 'C')

    pdf.ln(3)

    # 지급 항목 테이블
    pdf.set_font('NanumGothic', 'B', 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(90, 8, '지급 항목', 1, 0, 'C', True)
    pdf.cell(90, 8, '금액 (원)', 1, 1, 'C', True)

    pdf.set_font('NanumGothic', '', 9)

    # 지급 항목 데이터
    payment_items = [
        ('기본급', calculator_details['지급항목']['기본급']),
        ('식대', calculator_details['지급항목'].get('식대', 0)),
        ('교통비', calculator_details['지급항목'].get('교통비', 0)),
        ('기타 수당', calculator_details['지급항목'].get('기타수당', 0)),
    ]

    for item_name, amount in payment_items:
        pdf.cell(90, 7, item_name, 1, 0, 'L')
        pdf.cell(90, 7, format_currency(amount), 1, 1, 'R')

    # 지급 합계
    pdf.set_font('NanumGothic', 'B', 10)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(90, 8, '지급 합계', 1, 0, 'C', True)
    pdf.cell(90, 8, format_currency(calculator_details['지급항목']['지급총액']), 1, 1, 'R', True)

    pdf.ln(3)

    # 공제 항목 테이블
    pdf.set_font('NanumGothic', 'B', 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(90, 8, '공제 항목', 1, 0, 'C', True)
    pdf.cell(90, 8, '금액 (원)', 1, 1, 'C', True)

    pdf.set_font('NanumGothic', '', 9)

    # 공제 항목 데이터
    deduction_items = [
        ('국민연금', calculator_details['공제항목']['국민연금']),
        ('건강보험', calculator_details['공제항목']['건강보험']),
        ('장기요양보험', calculator_details['공제항목']['장기요양보험']),
        ('고용보험', calculator_details['공제항목']['고용보험']),
        ('소득세', calculator_details['공제항목']['소득세']),
        ('지방소득세', calculator_details['공제항목']['지방소득세']),
    ]

    for item_name, amount in deduction_items:
        pdf.cell(90, 7, item_name, 1, 0, 'L')
        pdf.cell(90, 7, format_currency(amount), 1, 1, 'R')

    # 공제 합계
    pdf.set_font('NanumGothic', 'B', 10)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(90, 8, '공제 합계', 1, 0, 'C', True)
    pdf.cell(90, 8, format_currency(calculator_details['공제항목']['공제총액']), 1, 1, 'R', True)

    pdf.ln(5)

    # 실수령액
    pdf.set_font('NanumGothic', 'B', 12)
    pdf.set_fill_color(144, 238, 144)  # 연한 녹색
    pdf.cell(120, 10, '실 수 령 액', 1, 0, 'C', True)
    pdf.cell(60, 10, format_currency(calculator_details['실수령액']) + ' 원', 1, 1, 'R', True)

    pdf.ln(8)

    # 계좌 정보
    pdf.set_font('NanumGothic', '', 9)
    pdf.set_fill_color(250, 250, 250)
    pdf.cell(90, 7, '입금은행', 1, 0, 'C', True)
    pdf.cell(90, 7, employee_data.get('bank', '신한은행'), 1, 1, 'C')
    pdf.cell(90, 7, '계좌번호', 1, 0, 'C', True)
    pdf.cell(90, 7, employee_data.get('account', '110-123-456789'), 1, 1, 'C')

    pdf.ln(10)

    # 하단 문구
    pdf.set_font('NanumGothic', '', 9)
    pdf.cell(0, 6, '※ 금액을 지급받았음을 확인합니다.', 0, 1, 'C')

    pdf.ln(5)
    pdf.cell(0, 6, year_month, 0, 1, 'R')

    # 임시 파일 저장
    current_date = datetime.now().strftime("%Y%m")
    filename = f"{current_date}_{employee_data['id']}_{employee_data['name']}.pdf"
    filepath = os.path.join(output_dir, filename)
    temp_filepath = filepath.replace('.pdf', '_temp.pdf')

    pdf.output(temp_filepath)

    # 주민번호 뒷자리로 암호화
    resident_number = employee_data.get('resident_number', '')
    if resident_number and '-' in resident_number:
        password = resident_number.split('-')[1]  # 뒷자리 7자리
    else:
        password = '1234567'  # 기본 비밀번호

    # PDF 암호화
    try:
        reader = PdfReader(temp_filepath)
        writer = PdfWriter()

        # 모든 페이지 복사
        for page in reader.pages:
            writer.add_page(page)

        # 암호 설정
        writer.encrypt(password)

        # 암호화된 PDF 저장
        with open(filepath, 'wb') as output_file:
            writer.write(output_file)

        # 임시 파일 삭제
        os.remove(temp_filepath)

    except Exception as e:
        # 암호화 실패시 임시 파일을 최종 파일로 사용
        print(f"암호화 실패: {e}")
        if os.path.exists(temp_filepath):
            os.rename(temp_filepath, filepath)

    return filepath


if __name__ == "__main__":
    # 테스트
    from salary_calculator import SalaryCalculator

    calculator = SalaryCalculator(
        base_salary=4000000,
        overtime_pay=0,
        bonus=0,
        meal_allowance=150000
    )
    details = calculator.get_salary_details()

    employee_data = {
        'name': '홍길동',
        'id': 'EMP-2024-001',
        'department': 'IT개발팀',
        'position': '차장',
        'account': '110-123-456789'
    }

    filepath = create_salary_pdf(employee_data, details)
    print(f"PDF 생성 완료: {filepath}")
