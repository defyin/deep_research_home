from tavily import TavilyClient
import os
import json

def main():
    # 优先从环境变量读取；也可直接 TavilyClient(api_key="...") 传入
    api_key ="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"
    if not api_key:
        raise RuntimeError("缺少 TAVILY_API_KEY，请先设置环境变量或在 TavilyClient(api_key=...) 中传入。")

    t = TavilyClient(api_key=api_key)

    # 最小查询：只要一个简短答案（默认不返回网页列表）
    answer_only = t.search(query="capital of china", search_depth="basic")
    print("=== 简短答案 ===")
    print(answer_only["answer"])

    # 需要引用来源与更多细节：
    rich = t.search(
        query="北京天星医疗公司的最新消息",
        search_depth="advanced",     # 更深的检索
        include_answer=True,         # 包含总结
        include_images=False,
        include_raw_content=True,   # 不需要原文
        max_results=5
    )
    print("\n=== 结构化结果（含来源） ===")
    print(json.dumps({
        "answer": rich.get("answer"),
        "results": [
            {"url": r.get("url"), "title": r.get("title")}
            for r in rich.get("results", [])
        ]
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
