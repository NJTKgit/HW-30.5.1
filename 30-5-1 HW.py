import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@pytest.fixture(autouse=True)
def driver():
    # Устанавливаем последнюю версию драйвера для Хрома
    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    driver.set_window_size(1800, 1000)
    driver.implicitly_wait(3)
    # Переходим на страницу авторизации
    driver.get('https://petfriends.skillfactory.ru/login')
    # Вводим email
    driver.find_element(By.ID, 'email').send_keys('enjuteekey@gmail.com')
    # Вводим пароль
    driver.find_element(By.ID, 'pass').send_keys('_gwsSeKX-ap5xPs')
    # Нажимаем на кнопку входа в аккаунт
    driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
    # Проверяем, что мы оказались на главной странице пользователя
    assert driver.find_element(By.XPATH, '//div[@class="text-center"]').text == "Все питомцы наших пользователей"
    driver.find_element(By.CSS_SELECTOR, 'a[href="/my_pets"]').click()
    assert driver.find_element(By.TAG_NAME, 'h2').text == "Литовченко Артём Дмитриевич"
    yield driver
    driver.quit()
# Проверка что количество питомцев соответствует количеству строк таблицы
def test_check_pets_users(driver):
    pets_number = int(driver.find_element(By.XPATH, '//div[@class=".col-sm-4 left"]').text.split('\n')[1].split(': ')[1])
    rows_pets= WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div#all_my_pets table.table.table-hover tbody tr"))
    )
    assert pets_number == len(rows_pets)
# Проверка что хотя бы половина питомцев имет фото
def test_photos_of_users_pets(driver):
    images = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#all_my_pets table tbody tr img"))
    )
    no_photo = 0
    photo = 0
    images_list = []
    for i in range(len(images)):
        images_list.append(images[i])
        if images[i].get_attribute('src') != '':
            photo += 1
        else:
            no_photo += 1

    # Проверка: хотя бы у половины питомцев есть фото
    assert photo > len(images) / 2

# Проверка что у всех питомцев еесть имя, возраст и порода
def test_name_age_breed(driver):
    rows_pets = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div#all_my_pets table.table tbody tr"))
    )
    names, breeds, ages = [], [], []

    for row in rows_pets:
        cells = row.find_elements(By.TAG_NAME, "td")
        if len(cells) > 0 and cells[0].text.strip():
            names.append(cells[0].text.strip())
        if len(cells) > 1 and cells[1].text.strip():
            breeds.append(cells[1].text.strip())
        if len(cells) > 2 and cells[2].text.strip():
            ages.append(cells[2].text.strip())
    assert len(names) == len(rows_pets) and len(breeds) == len(rows_pets) and len(ages) == len(rows_pets)

#4.У всех питомцев разные имена.
def test_names_pets(driver):
    names_pets = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr/td[1]'))
    )
    #names_pets= driver.find_elements(By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr/td[1]')
    names = [name.text for name in names_pets]
    assert len(names) == len(set(names)), "Есть повторяющиеся имена питомцев!"




#----------------------------------------------------------------------------------------------------------------------#
#5.В списке нет повторяющихся питомцев.
def test_duplicates_pets(driver):
    pets = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr'))
    )
    #pets = driver.find_elements(By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr')
    pets_data = [pet.text for pet in pets if pet.text != ""]

    assert len(pets_data) == len(set(pets_data)), "Есть повторяющиеся карточки питомцев!"