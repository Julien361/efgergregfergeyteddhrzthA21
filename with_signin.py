#!/usr/bin/env python3
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        print("🔐 [1] Opening Supabase login...\n")
        await page.goto("https://app.supabase.com/")
        await page.wait_for_timeout(2000)

        print("📧 [2] Filling email: julien.sikoutris@csde.fr")
        await page.fill('input[type="email"]', 'julien.sikoutris@csde.fr')

        print("🔑 [3] Filling password: ••••••••")
        await page.fill('input[type="password"]', '2mN4U8yU*e#$iZE')

        print("\n🖱️  [4] Clicking Sign In button...")
        # Find and click the login/signin button
        signin_clicked = await page.evaluate("""
            () => {
                const buttons = Array.from(document.querySelectorAll('button'));
                const signInBtn = buttons.find(b =>
                    b.innerText?.includes('Sign in') ||
                    b.innerText?.includes('Continue') ||
                    b.innerText?.includes('Login')
                );
                if (signInBtn) {
                    signInBtn.click();
                    return true;
                }
                return false;
            }
        """)

        if signin_clicked:
            print("   ✅ Clicked\n")
        else:
            print("   ⚠️  Button not found\n")

        print("⏳ [5] CAPTCHA + Selection - 30 secondes!\n")
        for i in range(30, 0, -1):
            print(f"   {i}s...", end=" ", flush=True)
            await page.wait_for_timeout(1000)

        print("\n\n🔍 [6] Looking for elements to click after CAPTCHA...\n")

        # Wait a bit more for page to settle
        await page.wait_for_timeout(3000)

        # Try to click any confirmation or proceed buttons
        elements_clicked = await page.evaluate("""
            () => {
                let clicked = 0;

                // Look for buttons like "Continue", "Proceed", "Confirm", "Next", "Accept"
                const buttons = Array.from(document.querySelectorAll('button, [role="button"]'));

                for (let btn of buttons) {
                    const text = btn.innerText?.toLowerCase() || '';
                    if (text.includes('confirm') || text.includes('proceed') ||
                        text.includes('continue') || text.includes('next') ||
                        text.includes('accept') || text.includes('verify')) {
                        console.log('Clicking:', btn.innerText);
                        btn.click();
                        clicked++;
                    }
                }

                // Also look for checkboxes or selection elements
                const checkboxes = Array.from(document.querySelectorAll('input[type="checkbox"]'));
                for (let cb of checkboxes) {
                    if (!cb.checked) {
                        cb.click();
                        clicked++;
                    }
                }

                return clicked;
            }
        """)

        print(f"   Clicked {elements_clicked} elements\n")

        print("🌐 [7] Navigating to SQL editor (15s wait)...")
        await page.goto("https://app.supabase.com/project/mxtlqbpbnnfarcmljykj/sql/new")
        await page.wait_for_timeout(15000)

        with open('/Users/juliensikoutris/Library/CloudStorage/Dropbox/METIS/master/PHASE-1-SUPABASE-SCHEMA.sql', 'r') as f:
            sql = f.read()

        print("📝 [8] Injecting SQL...")

        # Try to find editor and paste
        injection_success = await page.evaluate(f"""
            (sql) => {{
                // Try multiple selectors
                let editor = document.querySelector('.cm-editor') ||
                             document.querySelector('textarea') ||
                             document.querySelector('[contenteditable="true"]') ||
                             document.querySelector('.monaco-editor');

                if (!editor) return false;

                // Use different methods to set content
                if (editor.tagName === 'TEXTAREA') {{
                    editor.value = sql;
                    editor.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }} else {{
                    editor.innerText = sql;
                    editor.textContent = sql;
                }}

                editor.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return true;
            }}
        """, sql)

        if injection_success:
            print("   ✅ SQL injected\n")
        else:
            print("   ⚠️  Could not inject SQL\n")

        await page.wait_for_timeout(2000)

        print("🚀 [9] Clicking Run button...")
        run_clicked = await page.evaluate("""
            () => {
                const buttons = Array.from(document.querySelectorAll('button'));
                const runBtn = buttons.find(b => b.innerText?.includes('Run'));
                if (runBtn) {
                    runBtn.click();
                    return true;
                }
                return false;
            }
        """)

        if run_clicked:
            print("   ✅ Clicked\n")
        else:
            print("   ⚠️  Trying Ctrl+Enter...\n")
            await page.keyboard.press('Control+Enter')

        print("⏳ [10] Waiting for execution (15s)...\n")
        await page.wait_for_timeout(15000)

        print("✅ COMPLETE!\n")
        print("Browser stays open for 2 minutes...\n")
        await page.wait_for_timeout(120000)

        await browser.close()

asyncio.run(main())
