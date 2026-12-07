## 用户故事

作为一门课的学员，我希望用课程码注册并登录，这样只有本课程的人能进入课程空间。

## 验收标准（Given-When-Then）

- Given 我没有账号且持有课程码 `BRIDGE2026`，When 我提交姓名、课程码和密码，Then 系统创建账号并跳转到登录页。
- Given 我输入错误课程码，When 我提交注册，Then 系统提示课程码错误，且不创建账号。
- Given 我已注册，When 我用正确的课程码、姓名和密码登录，Then 系统创建 Session 并进入工作台。
- Given 我没有登录，When 我访问 `/portfolio`，Then 系统跳转到登录页并保留 `next` 参数。
- Given 我已登录，When 我提交缺少 CSRF token 的 POST，Then 系统返回 403。

## 不做什么

- 不做短信/邮箱验证，不做找回密码，不做管理员审批。
- 不开放注册；课程码由任课老师提供。

## 测试

- `tests/test_auth.py`
- `tests/test_helpers.py`
- `tests/smoke_test.py` 登录与退出流程

## AI 协作说明

AI 生成认证、Session、Cookie 的初稿；人类确认课程码规则、Cookie 属性和 CSRF 覆盖范围。
