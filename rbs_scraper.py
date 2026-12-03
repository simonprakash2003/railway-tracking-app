from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options



def scraper_rbs(src,dst):
    options = Options()
    options.add_argument("--headless=new")
    RBS_url="https://rbs.indianrail.gov.in/ShortPath/ShortPath.jsp"
    driver = webdriver.Chrome(options=options)
    driver.get(RBS_url)
    source=driver.find_element(By.XPATH,"/html/body/div/div[1]/table/tbody/tr[1]/td[1]/center/form/table/tbody/tr[1]/th[1]/input")
    source.send_keys("DMM")
    #source.send_keys(Keys.RETURN)
    destination=driver.find_element(By.XPATH,"/html/body/div/div[1]/table/tbody/tr[1]/td[1]/center/form/table/tbody/tr[2]/td[2]/input")
    destination.send_keys("DG")
    #destination.send_keys(Keys.RETURN)
    find_path=driver.find_element(By.XPATH,"/html/body/div/div[1]/table/tbody/tr[1]/td[1]/center/form/table/tbody/tr[2]/td[3]/button")
    find_path.click()
    destine_km=driver.find_element(By.XPATH,'//*[@id="routetbl"]/tbody/tr[18]/td[4]')
    km=destine_km.text
    driver.quit()
    return round(float(km))

