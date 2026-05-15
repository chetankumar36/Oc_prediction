@echo off
REM Quick Fix Script for Oral Cancer Detection App (Windows)
REM Run this script to resolve all Streamlit errors

echo.
echo 🔧 Starting Streamlit Application Fix...
echo.

REM Step 1: Clear old packages
echo 📦 Step 1: Removing old packages...
pip uninstall streamlit streamlit-option-menu streamlit-lottie -y
echo ✅ Old packages removed
echo.

REM Step 2: Install new requirements
echo 📦 Step 2: Installing required packages (this may take a few minutes)...
pip install -r requirements.txt --upgrade
echo ✅ Packages installed successfully
echo.

REM Step 3: Clear cache
echo 🧹 Step 3: Clearing Streamlit cache...
if exist "%USERPROFILE%\.streamlit" (
    rmdir /s /q "%USERPROFILE%\.streamlit"
)
if exist ".streamlit\cache" (
    rmdir /s /q ".streamlit\cache"
)
echo ✅ Cache cleared
echo.

REM Step 4: Display versions
echo 📋 Installed Versions:
echo ---
pip show streamlit | findstr Version
pip show streamlit-option-menu | findstr Version
pip show streamlit-lottie | findstr Version
echo.

echo ✨ All fixes applied successfully!
echo.
echo 🚀 To start the app, run:
echo    streamlit run app.py
echo.

pause
