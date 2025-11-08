@echo off
echo ====================================
echo Cleaning PO Repository Folder
echo ====================================
echo.

cd data\po_repository

echo Creating backup folder...
mkdir ..\..\po_backup 2>nul

echo Moving large files to backup...
move "purchase_orders.csv" "..\..\po_backup\" 2>nul
move "purchase_orders_BACKUP.csv" "..\..\po_backup\" 2>nul
move "sample_pos.csv" "..\..\po_backup\" 2>nul

echo.
echo ====================================
echo CLEANUP COMPLETE!
echo ====================================
echo.
echo Remaining files in po_repository:
dir /b
echo.
echo Large files moved to: po_backup\
echo.
echo Now restart your backend:
echo   python api.py
echo.
pause
