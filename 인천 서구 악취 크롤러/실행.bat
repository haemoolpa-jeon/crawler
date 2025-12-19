@echo off
chcp 65001 >nul
echo ====================================
echo 악취 데이터 크롤러 시작
echo ====================================
echo.
echo 웹 서버를 시작합니다...
echo 브라우저에서 http://localhost:5000 을 열어주세요.
echo.
echo 종료하려면 Ctrl+C 를 누르세요.
echo ====================================
echo.
python app.py
pause
