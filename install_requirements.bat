@echo off
echo Installing CMMS System Requirements...
echo.

REM Activate virtual environment
call cmms_env\Scripts\activate

REM Install requirements
pip install -r requirements.txt

echo.
echo Installation complete!
echo.
echo To start the server, run:
echo   cmms_env\Scripts\activate
echo   python manage.py runserver
echo.
pause
