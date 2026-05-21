"""
Spike 00: Detect local Chrome Profiles
列出本地 Chrome 所有 profile 路径和名字，便于我们精确指定使用哪个进行登录测试。
"""
from browser_use import Browser

def main():
    print("=== Chrome Profiles on your Mac ===")
    try:
        profiles = Browser.list_chrome_profiles()
        if not profiles:
            print("No profiles found. Maybe Chrome is not installed at the default path or you need to specify user_data_dir.")
            return
            
        print(f"Found {len(profiles)} profiles:")
        for idx, p in enumerate(profiles):
            print(f"[{idx}] Name: {p['name']} | Directory: {p['directory']}")
    except Exception as e:
        print(f"Error detecting profiles: {e}")

if __name__ == "__main__":
    main()
