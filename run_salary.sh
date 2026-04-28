#!/bin/bash
# 급여명세서 생성 스크립트

# Python 경로 설정
PYTHON_PATH="/home/aa/anaconda3/envs/mywork/bin/python"

# 인자가 없으면 기본 파일 사용
if [ $# -eq 0 ]; then
    echo "사용법: ./run_salary.sh [엑셀파일명]"
    echo "예시: ./run_salary.sh 급여입력_202601.xlsx"
    exit 1
fi

# 급여명세서 생성
$PYTHON_PATH excel_salary_generator.py "$1"
