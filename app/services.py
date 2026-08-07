def build_insight(summary: dict) -> str:
    if not summary["by_category"]:
        return "No expense data available yet."

    return f"Your highest spending category is {summary['top_category']}."