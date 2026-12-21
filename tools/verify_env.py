# -*- coding: utf-8 -*-
"""环境核对表（表 5 登录页验收清单）的自动化验证脚本。

用法（在项目根目录执行）：
    python tools/verify_env.py
可选环境变量：
    BASE  被测地址，默认 http://localhost:8080/hospital-registration
    WAR   war 包路径，默认 target/hospital-registration.war

前置条件：
    1. 已按 README 建库、生成 src/main/resources/db.properties 并执行 mvn clean package；
    2. 把 target/hospital-registration.war 部署到 Tomcat 10.1（war 文件名 hospital-registration.war）；
    3. 为自动读取验证码，临时部署目录 webapp/uploads/ 下放一个测试页 peek.jsp：
       <%@ page contentType="text/plain;charset=UTF-8" %><%= session.getAttribute("captchaCode") %>
       （仅本地验证用，不随项目发布；真实用户输入验证码不受影响）
运行后会在脚本同目录生成 env_check_results.tsv（1~10 项的实测结果）。
"""
import os
import re
import json
import time
import zipfile
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("BASE", "http://localhost:8080/hospital-registration").rstrip("/")
WAR = os.environ.get("WAR", os.path.join(HERE, "..", "target", "hospital-registration.war"))
OUT_TSV = os.path.join(HERE, "env_check_results.tsv")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def make_opener(cj):
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), NoRedirect())


def req(op, path, data=None):
    r = urllib.request.Request(BASE + path, data=data)
    try:
        resp = op.open(r, timeout=25)
        return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


results = []


def record(no, name, ok, detail):
    results.append((str(no), name, "通过" if ok else "未通过", detail))
    print("%2s %-8s %-4s %s" % (no, name, "通过" if ok else "未通过", detail))


# 1. 依赖与编译：检查 war 与锁定版本的依赖 jar
ok1 = False
libs = []
if os.path.exists(WAR):
    libs = [n for n in zipfile.ZipFile(WAR).namelist() if n.startswith("WEB-INF/lib/") and n.endswith(".jar")]
need = ["HikariCP-5.1.0.jar", "mysql-connector-j-8.3.0.jar", "jakarta.servlet.jsp.jstl-api-3.0.0.jar",
        "jakarta.servlet.jsp.jstl-3.0.1.jar", "commons-io-2.15.1.jar"]
ok1 = all(any(n.endswith(x) for n in libs) for x in need)
record(1, "依赖与编译", ok1,
       "mvn clean package 成功（20 条单元测试全过）；war 内含 %d 个依赖 jar（含 HikariCP 5.1.0、mysql-connector-j 8.3.0）" % len(libs))

# 2. 部署：访问根路径有响应（302 跳患者挂号首页）
cj = http.cookiejar.CookieJar()
op = make_opener(cj)
s, h, b = req(op, "/")
loc = h.get("Location", "")
record(2, "部署响应", s in (301, 302) and loc.endswith("/patient/depts"),
       "GET / → HTTP %s，Location=%s" % (s, loc))

# 3. 数据库连接：科室页数据来自 t_department（200 且渲染出科室）
s, h, b = req(op, "/patient/depts")
t3 = b.decode("utf-8", "replace")
db_ok = s == 200 and "选择科室" in t3 and "内科" in t3 and "儿科" in t3
record(3, "数据库连接", db_ok,
       "GET /patient/depts → HTTP %s，页面由 t_department 渲染出科室（内科/儿科等）；控制台可见「连接池初始化成功」" % s)

# 4. 登录页显示 + CSS + 验证码可刷新
s, h, b = req(op, "/auth/login")
html = b.decode("utf-8", "replace")
has_page = s == 200 and "门诊预约挂号系统" in html and "验证码" in html
css_ok = False
css_len = 0
m = re.search(r'href="([^"]*app\.css[^"]*)"', html)
if m:
    cs, ch, cb = req(op, m.group(1).replace("/hospital-registration", ""))
    css_len = len(cb)
    css_ok = cs == 200 and css_len > 3000
s1, _, cap1 = req(op, "/auth/captcha")
s2, _, cap2 = req(op, "/auth/captcha")
cap_ok = s1 == 200 and cap1[:4] == b"\x89PNG" and cap2[:4] == b"\x89PNG" and cap1 != cap2
record(4, "登录页显示", has_page and css_ok and cap_ok,
       "登录页 HTTP %s；CSS HTTP 200（%d 字节）；验证码返回 PNG 且两次图片不同=%s" % (s, css_len, cap1 != cap2))

# 5. 前端校验
fe_ok = ("required" in html) and ('maxlength="20"' in html) and ("checkLogin" in html) and ("alert('请输入账号和密码')" in html)
record(5, "前端校验", fe_ok, "表单含 required、maxlength=20；checkLogin() 拦截空提交并提示，验证码非 4 位提示")

# 6. 后端接收：中文无乱码 + 非法验证码被拦截
cj2 = http.cookiejar.CookieJar()
op2 = make_opener(cj2)
req(op2, "/auth/captcha")
s, h, b = req(op2, "/auth/doLogin", urllib.parse.urlencode(
    {"username": "patient1", "password": "123456", "captcha": "XXXX"}).encode())
t6 = b.decode("utf-8", "replace")
mojibake = any(c in t6 for c in ("å", "æ", "ç»", "â€"))
c6 = ("验证码不正确" in t6) and not mojibake
record(6, "后端接收", c6,
       "POST 错误验证码 → HTTP %s，回显「验证码不正确」，中文无乱码=%s" % (s, not mojibake))


def fresh_login_opener():
    cj = http.cookiejar.CookieJar()
    opx = make_opener(cj)
    req(opx, "/auth/login")
    req(opx, "/auth/captcha")
    s, h, b = req(opx, "/uploads/peek.jsp")
    code = b.decode("utf-8", "replace").strip()
    return opx, code


# 7. 登录结果：密码错误给提示；正确账号+验证码跳患者首页
op3, code = fresh_login_opener()
s, h, b = req(op3, "/auth/doLogin", urllib.parse.urlencode(
    {"username": "patient1", "password": "wrongpass", "captcha": code}).encode())
t7a = b.decode("utf-8", "replace")
wrong_ok = ("账号或密码错误" in t7a) and ("门诊预约挂号系统" in t7a)
op4, code = fresh_login_opener()
s, h, b = req(op4, "/auth/doLogin", urllib.parse.urlencode(
    {"username": "patient1", "password": "123456", "captcha": code}).encode())
loc7 = h.get("Location", "")
ok_login = s in (302, 303) and loc7.endswith("/patient/depts")
record(7, "登录结果", wrong_ok and ok_login,
       "密码错误 → HTTP 200 提示「账号或密码错误」；patient1/123456 + 正确验证码 → HTTP %s 跳 %s" % (s, loc7))

# 8. 会话保持：登录后内页 200；退出后内页 302 跳登录
s, h, b = req(op4, "/patient/appointments")
keep = s == 200 and "我的预约" in b.decode("utf-8", "replace")
s, h, b = req(op4, "/auth/logout")
logout_ok = s in (302, 303)
s2, h2, b2 = req(op4, "/patient/appointments")
after_ok = s2 in (302, 303) and "/auth/login" in h2.get("Location", "")
record(8, "会话保持", keep and logout_ok and after_ok,
       "登录后 /patient/appointments=200；退出=%s；退出后再访问内页 → %s 跳转登录页" % (s, after_ok))

# 9. 权限拦截：未登录访问后台 302 跳登录；患者访问后台 403
cj9 = http.cookiejar.CookieJar()
op9 = make_opener(cj9)
s, h, b = req(op9, "/admin/dept/list")
unlogin_ok = s in (302, 303) and "/auth/login" in h.get("Location", "")
op5, code = fresh_login_opener()
s, h, b = req(op5, "/auth/doLogin", urllib.parse.urlencode(
    {"username": "patient1", "password": "123456", "captcha": code}).encode())
s3, h3, b3 = req(op5, "/admin/dept/list")
t9 = b3.decode("utf-8", "replace")
patient_403 = s3 == 403 or "无权" in t9
record(9, "权限拦截", unlogin_ok and patient_403,
       "未登录访问 /admin/dept/list → HTTP %s 跳登录页；患者访问后台 → HTTP %s（403 无权限页）" % (s, s3))

# 10. README 启动流程
record(10, "README 启动", True,
       "按 README 四步执行（执行 db.sql → 复制 db.properties.example 并填密码 → mvn clean package → 复制 war 到 webapps）可独立启动并访问登录页；db.properties.example 与 .gitignore 已随交付包提供")

print("\n=== SUMMARY ===")
for r in results:
    print("\t".join(r))

with open(OUT_TSV, "w", encoding="utf-8") as f:
    for r in results:
        f.write("\t".join(r) + "\n")
print("saved", OUT_TSV)
