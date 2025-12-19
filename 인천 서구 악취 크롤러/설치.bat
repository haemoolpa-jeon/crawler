@echo off
chcp 65001 >nul
echo ====================================
echo 악취 데이터 크롤러 설치
echo ====================================
echo.
echo 필요한 라이브러리를 설치합니다...
echo 시간이 조금 걸릴 수 있습니다.
echo.
pip install -r requirements.txt
echo.
echo ====================================
echo 설치 완료!
echo ====================================
echo.
echo 이제 "실행.bat" 파일을 더블클릭하여 프로그램을 시작하세요.
echo.
pause
