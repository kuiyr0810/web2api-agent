import datetime

class AgentTools:

    @staticmethod
    def search_web(query):
        mock_results = {
            "旅行目的地推荐": "巴黎、东京、马尔代夫、云南丽江...",
            "北京天气": "明天晴，气温 15-25°C，微风。",
            "Python 教程": "推荐菜鸟教程等网站。"
        }
        for key, value in mock_results.items():
            if key in query:
                return f"[网络搜索] 关于 '{query}' 的结果：{value}"
        return f"[网络搜索] 未找到 '{query}' 的明确信息。"

    @staticmethod
    def make_schedule(steps):
        schedule = "生成的日程计划：\n"
        for i, step in enumerate(steps, 1):
            schedule += f"{i}. {step}\n"
        return schedule

    @staticmethod
    def get_current_time():
        now = datetime.datetime.now()
        return f"[系统时间] 现在是：{now.strftime('%Y-%m-%d %H:%M:%S')}"

    @staticmethod
    def calculate(expression):
        try:
            allowed_chars = set("0123456789+-*/(). ")
            if not all(c in allowed_chars for c in expression):
                return "[计算器] 表达式包含非法字符，拒绝计算。"

            clean_expr = expression.strip().replace(" ", "")
            if not clean_expr:
                return "[计算器] 表达式不能为空。"

            safe_globals = {
                '__builtins__': {},
                'pow': pow,
                'abs': abs
            }
            result = eval(clean_expr, safe_globals)
            return f"[计算器] {expression} = {result}"

        except ZeroDivisionError:
            return "[计算器] 错误：除数不能为零。"
        except SyntaxError:
            return "[计算器] 表达式语法错误（如括号不匹配、运算符错误）。"
        except Exception as e:
            return f"[计算器] 计算错误: {str(e)}"

    @staticmethod
    def show_image(keyword):
        images = {
            "风景": "https://picsum.photos/400/300?random=1",
            "动物": "https://picsum.photos/400/300?random=2",
            "美食": "https://picsum.photos/400/300?random=3",
            "旅行": "https://picsum.photos/400/300?random=4",
            "城市": "https://picsum.photos/400/300?random=5",
        }
        for key, url in images.items():
            if key in keyword:
                return f"[图片工具] 这是 '{keyword}' 相关的图片：\n![{keyword}]({url})"
        return f"[图片工具] 未找到 '{keyword}' 的图片，这里是一张随机图片：\n![随机图片](https://picsum.photos/400/300)"

if __name__ == "__main__":
    print(AgentTools.search_web("北京天气"))
    print(AgentTools.get_current_time())
    print(AgentTools.calculate("3 + 5 * 2"))
    print(AgentTools.show_image("风景"))