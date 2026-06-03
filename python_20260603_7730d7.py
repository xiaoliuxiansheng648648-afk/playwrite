import sys, os
from playwright.sync_api import sync_playwright, TimeoutError

def get_browser_path():
    """获取浏览器可执行文件路径（兼容开发环境和 PyInstaller 打包环境）"""
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    # 自动查找 browsers 目录下的 chromium 版本
    browsers_dir = os.path.join(base_path, 'browsers')
    if os.path.isdir(browsers_dir):
        for entry in os.listdir(browsers_dir):
            if entry.startswith('chromium-'):
                chromium_dir = os.path.join(browsers_dir, entry)
                # Windows 下的路径
                win_path = os.path.join(chromium_dir, 'chrome-win', 'chrome.exe')
                if os.path.exists(win_path):
                    return win_path
                # macOS 下的路径（开发环境回退）
                mac_path = os.path.join(chromium_dir, 'chrome-mac-arm64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing')
                if os.path.exists(mac_path):
                    return mac_path
    return None

def main():
    browser_path = get_browser_path()
    if not os.path.exists(browser_path):
        print(f"❌ 未找到浏览器文件：{browser_path}")
        input("请确认打包正确，按任意键退出...")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=browser_path, headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="zh-CN"
        )
        page = context.new_page()

        # ---------- 1. 打开网站 ----------
        print("正在打开网站...")
        page.goto("http://ld.heb.hsip.gov.cn/", wait_until="networkidle")

        # ---------- 2. 输入账号密码 ----------
        # 以下选择器请根据实际页面元素调整
        page.fill('input[name="username"]', "H13110100409_01")
        page.fill('input[name="password"]', "nwzwss@88")

        # ---------- 3. 等待用户手工输入图形验证码并登录（最长2分钟） ----------
        print("👉 请在浏览器中完成图形验证码并登录，等待最多 120 秒...")
        try:
            # 等待导航或登录后特有元素出现
            page.wait_for_url("**/*", timeout=120_000)  # 放宽条件
            page.wait_for_selector('text=免挂号门诊结算', timeout=120_000)
            print("✅ 登录成功，继续执行自动化操作...")
        except TimeoutError:
            print("❌ 登录超时（2分钟），程序退出")
            input("按任意键关闭...")
            browser.close()
            return

        # ---------- 4. 点击左侧导航 ----------
        page.click('text=免挂号门诊结算')
        page.wait_for_timeout(500)
        page.click('text=免挂号门诊结算（加减库存）')
        page.wait_for_load_state("networkidle")

        # ---------- 5. 就诊凭证类型选择“社会保障卡” ----------
        page.locator('.ant-select-selector, select').first.click()
        page.wait_for_timeout(300)
        page.click('text=社会保障卡')

        # ---------- 6. 点击“点击验证身份信息”按钮 ----------
        page.click('button:has-text("点击验证身份信息"), a:has-text("点击验证身份信息")')

        # ---------- 7. 科室列表输入并选择“全科医疗科” ----------
        page.fill('input[placeholder*="科室"], input[name="dept"]', "全科医疗科")
        page.wait_for_timeout(500)
        page.click('.dropdown-item:has-text("全科医疗科"), li:has-text("全科医疗科")')

        # ---------- 8. 科室名称输入并选择“周村镇南午照村卫生室” ----------
        page.fill('input[placeholder*="科室名称"], input[name="clinic"]', "周村镇南午照村卫生室")
        page.wait_for_timeout(500)
        page.click('.dropdown-item:has-text("周村镇南午照村卫生室"), li:has-text("周村镇南午照村卫生室")')

        print("🎉 所有操作完成，浏览器保持打开，检查后手动关闭即可。")
        input("按任意键退出程序并关闭浏览器...")
        browser.close()

if __name__ == "__main__":
    main()