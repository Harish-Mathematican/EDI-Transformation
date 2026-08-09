@echo off
title Upload to GitHub - Harish Dhakal
color 0A
echo ============================================================
echo         UPLOADING YOUR PROJECTS TO GITHUB
echo ============================================================
echo.
cd /d "c:\Users\Administrator\Desktop\Project Gemine"
git remote set-url origin https://github.com/Harish-Mathematican/EDI-Transformation.git
git push -u origin main
echo.
echo ============================================================
echo  IF A BROWSER WINDOW POPPED UP, LOG IN TO GITHUB!
echo  ONCE DONE, YOUR PROJECTS ARE LIVE ON GITHUB!
echo ============================================================
echo.
pause
