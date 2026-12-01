Set-Location C:\Users\User\Desktop\cleanup-sample
Clear-Host
Write-Host "SAMPLE PROJECT - fictional data only" -ForegroundColor Yellow
Write-Host "Order list cleanup: before and after"
Write-Host ""
Start-Sleep 3
Write-Host "BEFORE  (orders_messy.csv, first 8 rows)" -ForegroundColor Cyan
Import-Csv orders_messy.csv | Select-Object -First 8 order_date,customer,email,country,qty,amount,status | Format-Table -AutoSize
Start-Sleep 9
Write-Host "Running the cleanup..." -ForegroundColor Cyan
python clean_orders.py
Start-Sleep 7
Write-Host ""
Write-Host "AFTER  (orders_clean.csv, first 8 rows)" -ForegroundColor Green
Import-Csv orders_clean.csv | Select-Object -First 8 order_date,customer,email,country,qty,amount,currency,status | Format-Table -AutoSize
Start-Sleep 9
Write-Host "NEEDS A HUMAN DECISION  (needs_review.csv, first 8 rows)" -ForegroundColor Yellow
Import-Csv needs_review.csv | Select-Object -First 8 row,order_id,column,value,reason | Format-Table -AutoSize
Start-Sleep 9
Write-Host "EVERY CHANGE IS LOGGED  (change_log.csv, first 6 rows)" -ForegroundColor Cyan
Import-Csv change_log.csv | Select-Object -First 6 | Format-Table -AutoSize
Start-Sleep 7