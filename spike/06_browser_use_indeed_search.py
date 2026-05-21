"""
Spike 06: browser-use Indeed Job Search PoC

直接测试 browser-use + Kimi (via ChatAnthropic) 在 Indeed 上搜索职位。
不需要登录，Indeed 的搜索页面是公开的。

目标：验证 browser-use 能否：
1. 打开 Indeed.ca
2. 搜索 "Full Stack Developer Saskatchewan"
3. 抓取前几个搜索结果的标题和链接
"""
import asyncio
import os
import sys
from dotenv import load_dotenv
from browser_use import Agent, Browser, ChatAnthropic

load_dotenv()

def get_llm():
    api_key = os.getenv("KIMI_API_KEY")
    base_url = os.getenv("KIMI_BASE_URL", "https://api.kimi.com/coding/")
    model_name = os.getenv("KIMI_MODEL", "kimi-k2.6")
    
    if not api_key:
        print("Error: KIMI_API_KEY not set.", file=sys.stderr)
        sys.exit(1)
        
    return ChatAnthropic(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=0.1,
        max_tokens=8192,
    )

async def main():
    print("=== Spike 06: browser-use Indeed Job Search PoC ===")
    print("Testing: Can browser-use + Kimi search for jobs on Indeed.ca?")
    
    browser = Browser(headless=False, disable_security=True)
    llm = get_llm()

    task = """
    1. Go to https://ca.indeed.com/
    2. In the job search box, type "Full Stack Developer"
    3. In the location box, type "Saskatchewan" 
    4. Click Search or press Enter
    5. Wait for results to load
    6. Extract the FIRST 5 job listings from the results page. For each, get:
       - Job Title
       - Company Name
       - Location
       - Whether it says "Remote" or "Hybrid" or on-site
    7. Return the extracted data as a structured summary.
    """

    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
        max_actions_per_step=3,
    )

    try:
        result = await agent.run(max_steps=20)
        print("\n=== Agent Result ===")
        print(result)
        
        # Keep browser open for manual inspection
        print("\nBrowser is open for inspection. Press Ctrl+C to close.")
        for _ in range(30):
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
    finally:
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
