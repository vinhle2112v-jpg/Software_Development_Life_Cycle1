"""Optional local UI checks. Requires Playwright, Chromium. Does not submit credentials."""

from playwright.sync_api import sync_playwright
import json, shutil

PAGE = """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kiểm tra biểu mẫu</title>
<style>*{box-sizing:border-box}body{font:1rem/1.5 system-ui;color:#142841;margin:0;background:#f1f5fa}
main{max-width:25rem;padding:1.25rem;margin:auto}input,button{font:inherit;display:block;width:100%;padding:.65rem;margin:.3rem 0 1rem;border:1px solid #425d75;border-radius:.45rem}
button{background:#174b78;color:white} :focus-visible{outline:3px solid #a63608;outline-offset:3px}</style>
<main><h1>Đăng nhập</h1><form aria-label="Đăng nhập thử">
<label for="email">Email</label><input id="email" type="email" autocomplete="username" required>
<label for="pwd">Mật khẩu</label><input type="password" id="pwd" required autocomplete="current-password">
<button type="submit">Đăng nhập</button><p role="status"></p></form></main>
<script>document.querySelector('form').addEventListener('submit',e=>{e.preventDefault();document.querySelector('[role=status]').textContent='Đã kiểm tra form mẫu';});</script></html>"""


def run():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which("chromium"), headless=True)
        for width in [320, 768, 1440]:
            page = b.new_page(
                viewport=dict(width=width, height=760), reduced_motion="reduce"
            )
            page.set_content(PAGE)
            page.keyboard.press("Tab")
            email = page.get_by_label("Email")
            assert email.evaluate("el=>el===document.activeElement")
            page.keyboard.press("Enter")
            assert not page.get_by_role("status").inner_text()
            email.fill("demo@example.invalid")
            page.keyboard.press("Tab")
            pwd = page.get_by_label("Mật khẩu")
            assert pwd.evaluate("el=>el===document.activeElement")
            pwd.fill("synthetic-only")
            page.keyboard.press("Enter")
            assert page.get_by_role("status").inner_text() == "Đã kiểm tra form mẫu"
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            print(
                json.dumps(
                    dict(
                        browser="Chromium " + b.version,
                        width=width,
                        checks=["focus", "required", "Enter", "status", "overflow"],
                        result="PASS",
                    )
                )
            )
            page.close()
        b.close()


if __name__ == "__main__":
    run()
