import requests
import re
from mcp.server.fastmcp import FastMCP

# 初始化 MCP 服务器，命名为 ForexExpert
mcp = FastMCP("ForexExpert")

@mcp.tool()
def get_usd_cny_rate() -> str:
    """
    获取中国央行美元兑人民币中间价（PBOC Middle Rate）。
    数据源：新浪财经 (Sina Finance)
    特点：支持四舍五入保留2位小数，包含发布日期和时间。
    """
    url = "https://hq.sinajs.cn/list=fx_susdcny"
    headers = {
        "Referer": "https://finance.sina.com.cn/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        # 发起请求并解析数据
        response = requests.get(url, headers=headers, timeout=10)
        content = response.content.decode('gbk')
        
        # 提取引号内的内容
        match = re.search(r'="([^"]+)"', content)
        if match:
            raw_data = match.group(1).split(',')
            
            # 字段校对：
            # [0]时间, [1]昨日中间价, [2]今日中间价
            pub_time = raw_data[0]
            yesterday_rate = float(raw_data[1])
            today_rate = float(raw_data[2])
            
            # 自动获取日期 (新浪接口通常在后面位次提供日期)
            pub_date = next((item for item in raw_data if re.match(r'\d{4}-\d{2}-\d{2}', item)), "今日")
            
            # 1. 汇率四舍五入到 2 位小数
            display_rate = "{:.2f}".format(today_rate)
            
            # 2. 计算涨跌基点 (BP)
            diff_bp = round((today_rate - yesterday_rate) * 10000, 2)
            trend = "↑" if diff_bp > 0 else "↓"
            
            return (f"📅 数据日期: {pub_date}\n"
                    f"⏰ 发布时间: {pub_time}\n"
                    f"----------------------------\n"
                    f"💵 美元中间价: {display_rate}\n"
                    f"📈 较昨日涨跌: {trend} {abs(diff_bp)} BP")
            
        return "数据解析失败，请检查数据源。"
        
    except Exception as e:
        return f"查询出错: {str(e)}"

if __name__ == "__main__":
    mcp.run()
