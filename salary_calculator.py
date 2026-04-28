"""
월급 명세서 계산 모듈
급여 및 공제 항목을 계산합니다.
"""

class SalaryCalculator:
    """급여 및 공제 항목 계산 클래스"""

    # 2025년 기준 요율
    NATIONAL_PENSION_RATE = 0.0475  # 국민연금 4.75% (총 9.5%, 근로자/사업주 각각 50%)
    HEALTH_INSURANCE_RATE = 0.03595  # 건강보험 3.595% (총 7.19%, 근로자/사업주 각각 50%)
    LONG_TERM_CARE_RATE = 0.1314  # 장기요양보험 13.14% (건강보험료의 13.14%)
    EMPLOYMENT_INSURANCE_RATE = 0.009  # 고용보험 0.9%

    def __init__(self, base_salary, overtime_pay=0, bonus=0, meal_allowance=0,
                 transportation=0, other_allowance=0, resident_number=None):
        """
        급여 계산기 초기화

        Args:
            base_salary: 기본급
            overtime_pay: 연장근로수당
            bonus: 상여금
            meal_allowance: 식대 (비과세)
            transportation: 교통비 (비과세)
            other_allowance: 기타 수당
            resident_number: 주민등록번호 (YYMMDD-NNNNNNN)
        """
        self.base_salary = base_salary
        self.overtime_pay = overtime_pay
        self.bonus = bonus
        self.meal_allowance = min(meal_allowance, 200000)  # 식대 비과세 한도 20만원
        self.transportation = min(transportation, 200000)  # 교통비 비과세 한도 20만원
        self.other_allowance = other_allowance
        self.resident_number = resident_number
        self.age = self._calculate_age() if resident_number else 0

    def calculate_total_salary(self):
        """총 급여액 계산"""
        return (self.base_salary + self.overtime_pay + self.bonus +
                self.meal_allowance + self.transportation + self.other_allowance)

    def _calculate_age(self):
        """주민등록번호로 나이 계산"""
        if not self.resident_number:
            return 0

        from datetime import datetime

        try:
            # 주민번호 파싱
            resident_num = self.resident_number.replace('-', '')
            birth_year = int(resident_num[:2])
            birth_month = int(resident_num[2:4])
            birth_day = int(resident_num[4:6])
            gender_digit = int(resident_num[6])

            # 출생년도 결정 (1,2: 1900년대, 3,4: 2000년대)
            if gender_digit in [1, 2]:
                birth_year += 1900
            elif gender_digit in [3, 4]:
                birth_year += 2000
            else:
                return 0

            # 만 나이 계산
            today = datetime.now()
            age = today.year - birth_year

            # 생일이 지나지 않았으면 -1
            if (today.month, today.day) < (birth_month, birth_day):
                age -= 1

            return age
        except (ValueError, IndexError):
            return 0

    def calculate_taxable_salary(self):
        """과세 대상 급여 (비과세 제외)"""
        return self.base_salary + self.overtime_pay + self.bonus + self.other_allowance

    def calculate_national_pension(self):
        """국민연금 계산 (만 60세 이상은 공제 제외)"""
        # 만 60세 이상은 국민연금 공제 안함
        if self.age >= 60:
            return 0

        taxable = self.calculate_taxable_salary()
        # 2025년 상한액 617만원, 하한액 39만원 적용
        if taxable > 6170000:
            taxable = 6170000
        elif taxable < 390000:
            return 0
        return int(taxable * self.NATIONAL_PENSION_RATE)

    def calculate_health_insurance(self):
        """건강보험 계산"""
        taxable = self.calculate_taxable_salary()
        return int(taxable * self.HEALTH_INSURANCE_RATE)

    def calculate_long_term_care(self):
        """장기요양보험 계산 (건강보험의 13.14%)"""
        health_insurance = self.calculate_health_insurance()
        return round(health_insurance * self.LONG_TERM_CARE_RATE)

    def calculate_employment_insurance(self):
        """고용보험 계산"""
        taxable = self.calculate_taxable_salary()
        return round(taxable * self.EMPLOYMENT_INSURANCE_RATE)

    def calculate_income_tax(self):
        """소득세 간이세액 계산 (간단한 근사치)"""
        taxable = self.calculate_taxable_salary()
        monthly_taxable = taxable

        # 간이세액표 기준 (1인 가구 기준 근사치)
        if monthly_taxable <= 1000000:
            return 0
        elif monthly_taxable <= 2000000:
            return int((monthly_taxable - 1000000) * 0.06)
        elif monthly_taxable <= 3000000:
            return int(60000 + (monthly_taxable - 2000000) * 0.15)
        elif monthly_taxable <= 5000000:
            return int(210000 + (monthly_taxable - 3000000) * 0.24)
        else:
            return int(690000 + (monthly_taxable - 5000000) * 0.35)

    def calculate_local_income_tax(self):
        """지방소득세 계산 (소득세의 10%)"""
        return int(self.calculate_income_tax() * 0.1)

    def calculate_total_deductions(self):
        """총 공제액 계산"""
        return (
            self.calculate_national_pension() +
            self.calculate_health_insurance() +
            self.calculate_long_term_care() +
            self.calculate_employment_insurance() +
            self.calculate_income_tax() +
            self.calculate_local_income_tax()
        )

    def calculate_net_salary(self):
        """실수령액 계산"""
        return self.calculate_total_salary() - self.calculate_total_deductions()

    # 회사 부담금 계산 메서드
    def calculate_company_national_pension(self):
        """국민연금 회사부담 (직원부담과 동일)"""
        return self.calculate_national_pension()

    def calculate_company_health_insurance(self):
        """건강보험 회사부담 (직원부담과 동일)"""
        return self.calculate_health_insurance()

    def calculate_company_long_term_care(self):
        """장기요양보험 회사부담 (직원부담과 동일)"""
        return self.calculate_long_term_care()

    def calculate_company_employment_insurance(self):
        """고용보험 회사부담 (사업주 부담 0.9%, 고용안정·직업능력개발사업 보험료는 별도)"""
        taxable = self.calculate_taxable_salary()
        # 회사는 0.9% (직원과 동일) + 실업급여 0.25% = 1.15%
        return int(taxable * 0.009)  # 기본 0.9%만 계산 (실업급여 제외)

    def calculate_workers_compensation(self):
        """산재보험 회사부담 (회사 전액 부담, 2026년 평균 1.47%)"""
        # 급여지급액 = 과세대상 급여
        taxable = self.calculate_taxable_salary()
        return int(taxable * 0.0076)  # 2025년 기준 0.76% (예: SW업종)

    def calculate_total_company_contribution(self):
        """회사부담 4대보험 + 산재보험 합계"""
        return (
            self.calculate_company_national_pension() +
            self.calculate_company_health_insurance() +
            self.calculate_company_long_term_care() +
            self.calculate_company_employment_insurance() +
            self.calculate_workers_compensation()
        )

    def get_salary_details(self):
        """급여 명세서 상세 정보 반환"""
        return {
            '지급항목': {
                '기본급': self.base_salary,
                '연장근로수당': self.overtime_pay,
                '상여금': self.bonus,
                '식대': self.meal_allowance,
                '교통비': self.transportation,
                '기타수당': self.other_allowance,
                '지급총액': self.calculate_total_salary()
            },
            '공제항목': {
                '국민연금': self.calculate_national_pension(),
                '건강보험': self.calculate_health_insurance(),
                '장기요양보험': self.calculate_long_term_care(),
                '고용보험': self.calculate_employment_insurance(),
                '소득세': self.calculate_income_tax(),
                '지방소득세': self.calculate_local_income_tax(),
                '공제총액': self.calculate_total_deductions()
            },
            '실수령액': self.calculate_net_salary()
        }
