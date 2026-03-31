## 安全保卫智慧管理平台（Django 原型）

### 运行环境
- Python 3.12+

### 初始化与启动
在 `safety_platform/` 目录下执行：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py bootstrap_admin
.venv/bin/python manage.py runserver
```

### 访问地址
- **前台页面**：`http://127.0.0.1:8000/`
- **后台管理**：`http://127.0.0.1:8000/admin/`

### 默认管理员账号
- **用户名**：`admin`
- **密码**：`admin123456`

> 登录后请尽快修改密码。

### 已实现（第一版骨架）
- **基础数据**：分支行（内置 11 个）、网点（内置示例 3 个）、通用附件上传（可挂接在建工程/改造计划等）
- **安防建设**：
  - 在建工程：列表/新增/详情 + 附件上传
  - 改造计划明细：列表/新增
  - 摄像头明细：列表（预留探头查看 `stream_url`）
  - 报警测试：概况（按分支行自动算覆盖数/覆盖率）、明细（带搜索）
- 其它模块：已预留菜单入口与占位页

