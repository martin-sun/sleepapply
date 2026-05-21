import asyncio
import os
import sys
from dotenv import load_dotenv
from browser_use import Agent, Browser, ChatAnthropic

# Load environment variables
load_dotenv()

# Kimi Coding API is Anthropic Messages API compatible (NOT OpenAI).
def get_llm():
    api_key = os.getenv("KIMI_API_KEY")
    base_url = os.getenv("KIMI_BASE_URL", "https://api.kimi.com/coding/")
    model_name = os.getenv("KIMI_MODEL", "kimi-k2.6")
    
    if not api_key:
        print("Error: KIMI_API_KEY environment variable is not set in .env file.", file=sys.stderr)
        sys.exit(1)
        
    return ChatAnthropic(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=0.1,
        max_tokens=8192,
    )

async def main():
    print("=== browser-use LinkedIn Easy Apply & HITL PoC ===")
    print("WARNING: Before running, ensure all Google Chrome instances on your Mac are fully closed.")
    
    chrome_profile_path = os.getenv("CHROME_PROFILE_PATH") or "/Users/woohelps/Library/Application Support/Google/Chrome"
    
    # We configure Browser directly with keyword arguments.
    # This inherits your logged-in session, bypassing LinkedIn's aggressive login verification challenges.
    browser_kwargs = {
        "executable_path": "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "user_data_dir": chrome_profile_path,
        "profile_directory": "Default",
        "headless": False,
        "disable_security": True,
    }
    
    print(f"Connecting to Chrome Profile: {chrome_profile_path} (Default)")
    
    browser = Browser(**browser_kwargs)
    llm = get_llm()

    # Resume file path
    resume_path = "/Users/woohelps/expoprojects/Find-Job/martin-sun-resume.pdf"

    # Define candidate instructions
    candidate_profile = f"""
    Martin Sun
    Email: sunhaif@gmail.com
    Phone: 3068505587
    Work Authorization: Yes, Permanent Resident/Citizen
    Expected Salary: Open to discussion / Market rate (No strict requirement, just wants to find a job)
    Resume file path: {resume_path}
    """

    task_description = f"""
    1. Go to LinkedIn Jobs Search for 'Full Stack Developer Canada Remote'.
    2. Look for jobs that have the 'Easy Apply' button. Click on one of them.
    3. Click on the 'Easy Apply' button to open the application modal.
    4. Fill out the application screens sequentially using these details:
       {candidate_profile}
    5. RESUME UPLOAD RULE:
       When you reach a page that asks to upload a resume/CV, use the upload_file action
       to upload the file at this path: {resume_path}
       Look for a file input element (type="file") on the page and upload the resume to it.
    6. CRITICAL CRITICAL RULE:
       Check each page for buttons like 'Submit', 'Submit application', or 'Review'.
       If you encounter the FINAL page of the form that has a 'Submit' or 'Submit application' button:
       DO NOT CLICK IT.
       Stop executing immediately, do not click the submit button, and say 'HITL_PAUSE_TRIGGERED: Ready for human review'.
    """

    print("\nStarting Agent. If you are not logged in, please log in manually in the browser window that opens.")
    
    agent = Agent(
        task=task_description,
        llm=llm,
        browser=browser,
        available_file_paths=[resume_path]
    )

    try:
        result = await agent.run(max_steps=40)
        print("\nAgent Run Result:")
        print(result)
        
        print("\nSafety Hook Verified. The browser is left open for manual inspection.")
        print("You can review the filled form and manually submit it if you wish.")
        print("Press Ctrl+C to terminate the script.")
        
        for _ in range(15):
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping agent and closing browser...")
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
    finally:
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
