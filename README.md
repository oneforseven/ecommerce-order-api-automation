# 电商与订单场景接口自动化测试

基于 Python、pytest、Requests 和 YAML 的接口自动化测试项目，包含登录、商品查询、用户管理和物流下单等场景，实现数据驱动、接口关联、统一断言及 Allure 报告输出。

## 技术栈

Python · pytest · Requests · PyYAML · JSONPath · Allure · logging

依赖版本见 [requirements.txt](requirements.txt)。

## 核心功能

- **数据驱动**：使用 YAML 管理接口信息、测试数据及预期结果，通过 pytest 参数化执行。
- **请求封装**：统一处理 HTTP 请求，支持查询参数、表单和 JSON 请求体。
- **接口关联**：使用 JSONPath 提取响应字段或列表，通过动态表达式在后续请求中引用。
- **认证信息传递**：支持提取 token、Cookie，并在后续接口中使用。
- **统一断言**：支持相等、不相等、包含关系及 HTTP 状态码校验。
- **报告与日志**：通过 Allure 展示执行结果，附加请求、响应、断言异常及执行日志。

## 测试范围

| 模块 | 接口范围 | 用例数 |
| --- | --- | ---: |
| 登录 | 用户名与密码登录 | 1 |
| 商品管理 | 商品列表、商品详情 | 2 |
| 用户管理 | 新增、修改、查询、删除用户 | 7 |
| 物流订单 | 获取物料、货主创建订单 | 2 |
| 合计 | 9 个接口 | 12 |

当前包含正常流程和部分异常参数场景，尚未覆盖完整订单生命周期。

## 测试报告

### 执行总览

以下为 2026-12-01 一次测试执行的 Allure 报告：

| 用例总数 | 通过 | 失败 / 异常 | 跳过 | 通过率 | 总耗时 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 12 | 0 | 0 | 100% | 6.432 秒 |

![Allure 执行总览](doc/images/allureReport-main.png)

以上统计仅对应截图中的该次执行，通过率不代表需求覆盖率。

### 场景组织与用例详情

按 Feature、Story 和用例标题组织测试，支持查看接口请求、响应、状态码和执行日志。

![Allure 场景组织与用例详情](doc/images/allureReport-successExm.png)

### 失败定位示例

下图来自另一次测试执行。登录接口返回 HTTP 200，但业务响应为“登录失败，用户名或密码错误”，与预期不符，触发业务字段断言失败。

![Allure 断言失败详情](doc/images/allureReport-failExm.png)

报告展示失败字段、预期值、实际值及相关附件，便于进一步核对测试数据、环境与接口行为。该结果本身不能直接认定为后端缺陷。

## 项目结构

```text
ecommerce-order-api-automation/
├── base/
│   ├── apiutil.py             # 用例解析、变量替换及执行编排
│   └── generateId.py          # Allure 展示编号
├── common/
│   ├── sendrequest.py         # HTTP 请求封装
│   ├── assertions.py          # 统一断言
│   ├── readyaml.py            # YAML 加载与关联数据读写
│   ├── debugtalk.py           # 动态参数辅助方法
│   └── recordlog.py           # 日志封装
├── conf/                     # 环境配置与配置读取
├── data/                     # 测试数据
├── doc/images/               # 报告截图
├── testcase/
│   ├── Login/                # 登录
│   ├── productManager/       # 商品查询
│   ├── publicApi/            # 用户管理等接口
│   └── logistic/             # 物料与物流订单
├── conftest.py               # 公共 fixture
├── extract.yaml              # 运行时关联变量
├── pytest.ini                # pytest 配置
├── requirements.txt          # Python 依赖
└── run.py                    # 本地执行与报告预览入口
```

## 快速开始

以下命令以 Windows PowerShell 为例，在项目根目录执行。

### 1. 安装依赖

```powershell
git clone https://github.com/oneforseven/ecommerce-order-api-automation.git
cd ecommerce-order-api-automation

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

浏览报告还需单独安装 Allure CLI 及其所需运行环境，确保 `allure --version` 可执行。

### 2. 配置环境

修改 `conf/config.ini` 中的测试服务地址：

```ini
[api_envi]
host = http://your-test-server
```

仓库不包含配套后端服务。执行前需准备可用的测试服务、账号、认证信息和基础业务数据，并调整 YAML 中的业务 ID、日期等参数。

当前模块共用一个 `host`；接口来自不同系统时，需要分别配置并选择执行范围。

### 3. 执行测试

仅检查用例加载，不发送请求：

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q -o addopts=
```

执行全部用例：

```powershell
.\.venv\Scripts\python.exe -m pytest
```

执行登录模块：

```powershell
.\.venv\Scripts\python.exe -m pytest testcase/Login/test_login.py
```

全量测试包含新增、修改、删除用户及创建订单等操作。存在接口关联的用例需要先执行对应前置接口。

### 4. 查看报告

```powershell
allure serve ./report/temp
```

生成静态报告：

```powershell
allure generate ./report/temp -o ./report/html --clean
allure open ./report/html
```

## 用例编写

以下展示登录用例的 YAML 结构，账号及预期结果需根据实际环境填写：

```yaml
- baseInfo:
    api_name: 用户登录
    url: /dar/user/login
    method: post
    header:
      Content-Type: application/x-www-form-urlencoded;charset=UTF-8

  testCase:
    - case_name: 用户名和密码正确登录验证
      data:
        user_name: your_test_username
        passwd: your_test_password
      validation:
        - eq: {status_code: 200}
        - eq: {msg: 登录成功}
      extract:
        token: $.token
```

- `baseInfo`：接口公共信息。
- `testCase`：测试数据与预期结果。
- `params` / `data` / `json`：查询参数、表单或 JSON 请求体。
- `validation`：断言规则。
- `extract` / `extract_list`：提取单个值或匹配结果列表。

后续用例通过动态表达式引用关联变量：

```yaml
token: ${get_extract_data(token)}
```

新增 YAML 后，需在 Python 测试方法中加载并参数化。

## 后续计划

- 完善订单创建、查询、状态变化及数据一致性校验。
- 补充边界值、必填参数、鉴权和异常业务场景。
- 改进测试数据准备与清理，减少固定数据及执行顺序依赖。
- 完善框架异常处理、重复执行验证及 CI 配置。
