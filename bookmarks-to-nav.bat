@echo off
cd /d "%~dp0"
chcp 65001 > nul
echo.
echo   ===================================================
echo   正在自动检测并转换书签...
echo   ===================================================
echo.
py convert_bookmarks.py
if errorlevel 1 (
    echo.
    echo   [错误] py 命令失败，尝试使用 python...
    python convert_bookmarks.py
)
echo.
echo   完成！输出文件：bookmarks_beautified.html
echo.
pause
