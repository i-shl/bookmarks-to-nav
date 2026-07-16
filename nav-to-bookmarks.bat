@echo off
cd /d "%~dp0"
chcp 65001 > nul
echo.
echo   ===================================================
echo   正在将美化后的 HTML 还原为浏览器书签格式...
echo   ===================================================
echo.
py restore_bookmarks.py bookmarks_beautified.html bookmarks_restored.html
if errorlevel 1 (
    echo.
    echo   [错误] py 命令失败，尝试使用 python...
    python restore_bookmarks.py bookmarks_beautified.html bookmarks_restored.html
)
echo.
echo   完成！输出文件：bookmarks_restored.html
echo   你可以将此文件导入到 Chrome/Edge/浏览器中。
echo.
pause
