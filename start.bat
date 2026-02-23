@echo off
echo ====================================
echo   محمل فيديوهات يوتيوب
echo   YouTube Downloader Server
echo ====================================
echo.

echo [1/3] فحص المتطلبات...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت!
    echo الرجاء تثبيت Python من: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python مثبت
echo.

echo [2/3] تثبيت المكتبات المطلوبة...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ⚠️ حدث خطأ في التثبيت، سأحاول مرة أخرى...
    pip install Flask flask-cors yt-dlp
)

echo ✅ المكتبات جاهزة
echo.

echo [3/3] تشغيل السيرفر...
echo.
echo ====================================
echo   السيرفر يعمل الآن على:
echo   http://localhost:5000
echo.
echo   افتح download-page.html في المتصفح
echo ====================================
echo.

python app.py

pause
