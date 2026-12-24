@echo off
chcp 65001 >nul
title 医院门诊预约挂号系统 - 一键启动

rem ============================================================
rem  不用 IDEA 的启动方式：直接丢给本机已装好的 Tomcat 10.1
rem  前提：已执行 sql\hospital_registration.sql 建库，
rem        并且改对了下面这个文件里的数据库密码
rem ============================================================

set "JAVA_HOME=E:\jdk_17"
set "CATALINA_HOME=E:\apache-tomcat10"
set "APP_DIR=%CATALINA_HOME%\webapps\hospital-registration"
set "URL=http://localhost:8080/hospital-registration/"

if not exist "%CATALINA_HOME%\bin\startup.bat" (
    echo [错误] 找不到 Tomcat：%CATALINA_HOME%
    echo        请修改本文件第 14 行的 CATALINA_HOME 为你自己的 Tomcat 10.1 路径
    pause
    exit /b 1
)

echo.
echo [1/3] 检查数据库配置：%APP_DIR%\WEB-INF\classes\db.properties
findstr /C:"jdbc.password=" "%APP_DIR%\WEB-INF\classes\db.properties" 2>nul
echo       如果是 123456 而你的 MySQL 密码不是它，请先改这个文件，否则启动会报
echo       Access denied for user 'root'@'localhost'
echo.

echo [2/3] 启动 Tomcat ...
call "%CATALINA_HOME%\bin\startup.bat"

echo [3/3] 等 8 秒后自动打开浏览器 ...
timeout /t 8 /nobreak >nul
start "" "%URL%"

echo.
echo 访问地址：%URL%
echo 演示账号：patient1 / zhaoyi / admin   密码均为 123456
echo 关闭服务：运行 %CATALINA_HOME%\bin\shutdown.bat
pause
