#!/bin/bash
# 급여명세서 생성 간편 스크립트
# 사용법: ./급여생성.sh 급여입력_202601.xlsx

# Python 경로 설정 (환경변수 PYTHON_PATH가 설정되어 있으면 사용, 아니면 python3 사용)
PYTHON_PATH="${PYTHON_PATH:-python3}"

"$PYTHON_PATH" excel_salary_generator.py "$@"
