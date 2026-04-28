#!/bin/bash
# 급여명세서 생성 스크립트

# Python 경로 설정 (환경변수 PYTHON_PATH가 설정되어 있으면 사용, 아니면 python3 사용)
PYTHON_PATH="${PYTHON_PATH:-python3}"

# 인자가 없으면 기본 파일 사용
if [ $# -eq 0 ]; then
    echo "사용법: ./run_salary.sh [엑셀파일명]"
    echo "예시: ./run_salary.sh 급여입력_202601.xlsx"
    exit 1
fi

# 급여명세서 생성
"$PYTHON_PATH" excel_salary_generator.py "$1"
