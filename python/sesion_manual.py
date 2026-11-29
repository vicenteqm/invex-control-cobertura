"""Sesiones temporales y cierre explícito; no lee ni escribe contraseñas."""
import logging
from urllib.parse import urlsplit

def close_selenium(driver,system):
    from selenium.webdriver.support.ui import WebDriverWait
    error=None
    try:
        if system=='maat':
            driver.get('https://invex.maatai.com/admin/')
            if '/login' not in driver.current_url:
                forms=driver.find_elements('css selector','form[action*="logout"]')
                if forms:driver.execute_script('arguments[0].requestSubmit()',forms[0])
                else:
                    links=driver.find_elements('css selector','a[href*="/logout"]')
                    if not links:raise RuntimeError('No se encontró Salir en MAAT')
                    driver.get(links[0].get_attribute('href'))
                WebDriverWait(driver,25).until(lambda d:any(p in urlsplit(d.current_url).path for p in ('/logout','/login')))
                driver.get('https://invex.maatai.com/admin/')
                WebDriverWait(driver,25).until(lambda d:'/login' in d.current_url and bool(d.find_elements('name','username')))
        else:
            driver.get('https://betterlatinoamericano.holmeshr.com/Desconectar')
            forms=driver.find_elements('css selector','form[action*="Logout"],form[action*="logout"]')
            if forms:driver.execute_script('arguments[0].requestSubmit()',forms[0])
            WebDriverWait(driver,25).until(lambda d:urlsplit(d.current_url).hostname in {'login.pandape.com','secure.holmeshr.com'} and any(e.is_displayed() for e in d.find_elements('css selector','input[type="password"],#Username')))
        logging.info('%s: cierre de sesión confirmado',system.upper())
    except Exception as exc:
        error=RuntimeError('No se pudo confirmar el cierre de sesión de '+system.upper()+'. Se cerró el navegador temporal; revisa la sesión en el sitio.')
        logging.error('%s: cierre no confirmado (%s)',system,type(exc).__name__)
    finally:
        try:driver.execute_cdp_cmd('Network.clearBrowserCookies',{})
        except Exception:pass
        try:driver.quit()
        except Exception:pass
    if error:raise error

def close_playwright(context,page):
    error=None
    try:
        page.goto('https://invex.maatai.com/admin/',wait_until='domcontentloaded',timeout=30000)
        if '/login' not in page.url:
            forms=page.locator('form[action*="logout"]')
            if forms.count():
                with page.expect_navigation(wait_until='domcontentloaded',timeout=30000):
                    forms.first.evaluate('(form)=>form.requestSubmit()')
            else:
                links=page.locator('a[href*="/logout"]')
                if not links.count():raise RuntimeError('No se encontró Salir en MAAT')
                links.first.click()
            page.goto('https://invex.maatai.com/admin/',wait_until='domcontentloaded',timeout=30000)
            page.locator('input[name="username"]').wait_for(state='visible',timeout=25000)
            if '/login' not in page.url:raise RuntimeError('MAAT no confirmó la salida')
        logging.info('MAAT: cierre de sesión confirmado')
    except Exception:
        error=RuntimeError('No se pudo confirmar el cierre de sesión MAAT. Se cerró el navegador temporal; revisa la sesión en el sitio.')
    finally:
        try:context.clear_cookies()
        finally:context.close()
    if error:raise error
