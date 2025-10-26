# ------------------ 手动把项目根目录塞进路径 ------------------
import sys, os
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, BASE_DIR)
# -----------------------------------------------------------

from settings import LOGGING
# 下面是你原来的 import
from selenium import webdriver
"""
微博登录 - 桌面版 Chrome
获取登录后 Cookie
"""
import warnings
warnings.filterwarnings("ignore", category=SyntaxWarning)

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class WeiboLogin:
    def __init__(self, username, password):
        self.url = 'https://passport.weibo.cn/signin/login?entry=mweibo&r=https://weibo.cn/'
        self.username = username
        self.password = password

        options = webdriver.ChromeOptions()
        options.add_argument('--no-sandbox')
        # 如需无头模式，等调试成功后再加：
        # options.add_argument('--headless')

        self.driver = webdriver.Chrome(
            executable_path=r'C:\Users\hzs\AppData\Local\Google\Chrome\Application\chromedriver.exe',
            options=options
        )

    def login(self):
        """打开登录页并完成登录"""
        self.driver.get(self.url)
        wait = WebDriverWait(self.driver, 100)
        username = wait.until(EC.presence_of_element_located((By.ID, 'loginName')))
        password = wait.until(EC.presence_of_element_located((By.ID, 'loginPassword')))
        submit = wait.until(EC.element_to_be_clickable((By.ID, 'loginAction')))
        username.send_keys(self.username)
        password.send_keys(self.password)
        submit.click()

    def run(self):
        try:
            self.login()
            # 等待跳转（标题变了说明登录成功）
            WebDriverWait(self.driver, 50).until(EC.title_contains('我的首页'))
            cookies = self.driver.get_cookies()
            cookie_str = '; '.join(f"{c['name']}={c['value']}" for c in cookies)
            return cookie_str
        except Exception as e:
            # 失败截图
            self.driver.save_screenshot('login_failed.png')
            print('登录失败，已截图 login_failed.png ：', e)
            return None
        finally:
            self.driver.quit()


if __name__ == '__main__':
    username = '13423632931'
    password = 'Yu318206'
    cookie_str = WeiboLogin(username, password).run()
    print('Cookie:', cookie_str)