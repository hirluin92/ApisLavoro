@echo off
echo Terminazione processi sulle porte 7071 e 7072...

for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7071') do (
    echo Terminando processo PID %%a sulla porta 7071...
    taskkill /PID %%a /F >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7072') do (
    echo Terminando processo PID %%a sulla porta 7072...
    taskkill /PID %%a /F >nul 2>&1
)

echo Processi terminati.
pause



