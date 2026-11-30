import allure

from common.connection import ConnectMySql
from common.recordlog import logs


class Assertions:
    @staticmethod
    def _check_fields(value):
        """检查字段断言的配置，例如：{'msg': '登录成功'}。"""
        if not isinstance(value, dict) or not value:
            raise ValueError("断言内容必须是非空字典")

        if any(not isinstance(key, str) or not key for key in value):
            raise ValueError("断言字段名必须是非空字符串")

    @staticmethod
    def _get_actual(response, key, status_code):
        """读取实际值；这里只读取，不修改响应。"""
        if key == "status_code":
            if status_code is None:
                raise ValueError("断言 HTTP 状态码时必须传入 status_code")
            return status_code

        if not isinstance(response, dict):
            raise TypeError("当前字段断言要求响应 JSON 为字典")

        if key not in response:
            raise AssertionError(f"响应缺少字段：{key}")

        return response[key]

    def equal_assert(self, value, response, status_code=None):
        """每个指定字段都必须等于预期值。"""
        self._check_fields(value)

        for key, expected in value.items():
            actual = self._get_actual(response, key, status_code)

            if actual != expected:
                raise AssertionError(
                    f"eq 失败，字段 {key}：预期 {expected!r}，实际 {actual!r}"
                )

        return 0

    def not_equal_assert(self, value, response, status_code=None):
        """每个指定字段都必须不等于对应的预期值。"""
        self._check_fields(value)

        for key, expected in value.items():
            actual = self._get_actual(response, key, status_code)

            if actual == expected:
                raise AssertionError(
                    f"ne 失败，字段 {key}：实际值不应为 {expected!r}"
                )

        return 0

    def contains_assert(self, value, response, status_code):
        """字符串检查子串；列表检查是否包含指定元素。"""
        self._check_fields(value)

        for key, expected in value.items():
            # 兼容已有 YAML：contains: {status_code: 200}
            if key == "status_code":
                self.equal_assert({key: expected}, response, status_code)
                continue

            actual = self._get_actual(response, key, status_code)

            if isinstance(actual, str) and isinstance(expected, str):
                matched = expected in actual
            elif isinstance(actual, list):
                matched = expected in actual
            else:
                raise TypeError(
                    f"contains 字段 {key} 必须是字符串或列表；"
                    "字符串包含断言的预期值也必须是字符串"
                )

            if not matched:
                raise AssertionError(
                    f"contains 失败，字段 {key}："
                    f"预期包含 {expected!r}，实际 {actual!r}"
                )

        return 0

    def assert_mysql(self, value):
        """将查询得到的所有记录与预期记录比较。"""
        if not isinstance(value, dict) or set(value) != {"sql", "expected"}:
            raise ValueError("db 必须包含且只包含 sql、expected")

        sql = value["sql"]
        expected = value["expected"]

        if not isinstance(sql, str) or not sql.strip():
            raise ValueError("db.sql 必须是非空 SQL 字符串")

        if not isinstance(expected, list) or any(
            not isinstance(row, dict) for row in expected
        ):
            raise ValueError("db.expected 必须是字典组成的列表，可为空列表")

        rows = ConnectMySql().query(sql)

        if rows is None:
            raise RuntimeError("数据库查询失败，请查看数据库日志")

        # 你的 fetchall() 返回元组，统一转为列表再比较。
        actual = list(rows)

        if actual != expected:
            raise AssertionError(
                f"db 失败：预期 {expected!r}，实际 {actual!r}"
            )

        return 0

    def assert_result(self, expected, response, status_code):
        """统一校验配置并执行断言。"""
        handlers = {
            "contains": self.contains_assert,
            "eq": self.equal_assert,
            "ne": self.not_equal_assert,
        }

        try:
            if not isinstance(expected, list) or not expected:
                raise ValueError("validation 必须是非空列表")

            # 先检查所有断言的名称，避免拼写错误被静默忽略。
            for rule in expected:
                if not isinstance(rule, dict) or len(rule) != 1:
                    raise ValueError("每条断言必须是只有一个操作符的字典")

                op = next(iter(rule))

                if op not in (*handlers, "db"):
                    raise ValueError(f"不支持的断言类型：{op!r}")

            for rule in expected:
                op, value = next(iter(rule.items()))

                if op == "db":
                    self.assert_mysql(value)
                else:
                    handlers[op](value, response, status_code)

            logs.info("全部断言通过")

        except Exception as exc:
            logs.error("断言失败或配置异常：%s", exc)
            allure.attach(
                str(exc),
                name="断言失败或配置异常",
                attachment_type=allure.attachment_type.TEXT,
            )
            raise