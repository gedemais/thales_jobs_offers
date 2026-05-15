from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException
import time
import pandas as pd
import os

class SeleniumBot:
    def __init__(self, driver_path=None, headless=False):
        chrome_options = Options()

        if headless:
            chrome_options.add_argument("--headless=new")

        self.driver = webdriver.Chrome(
            service=Service(driver_path) if driver_path else Service(),
            options=chrome_options
        )

    # ========================
    # Navigation
    # ========================

    def open_url(self, url):
        self.driver.get(url)

    def refresh(self):
        self.driver.refresh()

    def go_back(self):
        self.driver.back()

    def go_forward(self):
        self.driver.forward()

    # ========================
    # Actions sur éléments
    # ========================

    def click(self, by, value):
        element = self.driver.find_element(by, value)
        element.click()

    def write(self, by, value, text, clear=True):
        element = self.driver.find_element(by, value)
        if clear:
            element.clear()
        element.send_keys(text)

    def press_enter(self, by, value):
        element = self.driver.find_element(by, value)
        element.send_keys(Keys.ENTER)

    def get_text(self, by, value):
        return self.driver.find_element(by, value).text

    # ========================
    # Gestion des onglets
    # ========================

    def open_new_tab(self, url=None):
        self.driver.switch_to.new_window('tab')
        if url:
            self.driver.get(url)

    def switch_to_tab(self, index):
        tabs = self.driver.window_handles
        self.driver.switch_to.window(tabs[index])

    def close_current_tab(self):
        self.driver.close()
        self.switch_to_tab(0)

    # ========================
    # Attentes simples
    # ========================

    def wait(self, seconds):
        time.sleep(seconds)

    # ========================
    # Fermeture
    # ========================

    def quit(self):
        self.driver.quit()



def clean_description(text):
    blacklist_phrases = [
        "leader mondial",
        "haut de gamme",
        "Nos engagements, vos avantages",
        "package de rémunération",
        "développement des compétences",
        "environnement inclusif",
        "engagement sociétal",
        "groupe compte",
        "investit",
        "Recherche & Développement"
    ]

    lines = text.split("\n")
    cleaned_lines = []

    for line in lines:
        if not any(phrase.lower() in line.lower() for phrase in blacklist_phrases):
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


def save_csv_incremental(data, filename="thales_jobs.csv"):
    df = pd.DataFrame(data)

    df.to_csv(filename, index=False, encoding="utf-8")
    print(f"[SAVE] {len(df)} jobs sauvegardés")


def settings(bot, url):
    bot.open_url(url)
    bot.wait(3)

    clicks_xpaths = [
        "/html/body/div[2]/section[1]/div/div/div/div[2]/button[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[1]/div[2]/div/div/div[2]/ul/li[7]/label/span[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[1]/div[2]/div/div/div[2]/ul/li[8]/label/span[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[1]/div[2]/div/div/div[2]/ul/li[14]/label/span[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[1]/div[2]/div/div/div[2]/ul/li[15]/label/span[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[1]/div[2]/div/div/div[2]/ul/li[17]/label/span[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[1]/div[2]/div/div/div[2]/ul/li[18]/label/span[2]",
        "//*[@id=\"PaysAccordion\"]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[2]/div[2]/div/div/div[2]/ul/li[6]/label/span[2]",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[6]/div[1]/div/span/button",
        "/html/body/div[2]/div[2]/div/div/div/div[1]/section[2]/div/div/div[1]/div[3]/div[6]/div[2]/div/div/div[2]/ul/li[4]/label/span[2]"
    ]

    for xpath in clicks_xpaths:
        print(xpath)
        bot.click(By.XPATH, xpath)
        bot.wait(1)

# ========================
# Exemple d'utilisation
# ========================

if __name__ == "__main__":
    bot = SeleniumBot(headless=False)
    jobs_data = []

    # Filters applied, let's scrap jobs on the page
    page_count = 0

    settings(bot, f"https://careers.thalesgroup.com/fr/fr/search-results")

    while True:

        offers = bot.driver.find_elements(By.CSS_SELECTOR, "li.jobs-list-item")

        print(f"{len(offers)} offres trouvées sur cette page")

        for i, offer in enumerate(offers, 1):
            try:
                print(f"Traitement de l'offre {i}/{len(offers)}")

                # lien direct depuis l'élément (beaucoup plus stable)
                link_element = offer.find_element(By.CSS_SELECTOR, "a")
                offer_url = link_element.get_attribute("href")

                print("URL:", offer_url)

                bot.driver.execute_script("window.open(arguments[0]);", offer_url)
                bot.driver.switch_to.window(bot.driver.window_handles[-1])

                bot.wait(2)

                try:
                    title = bot.driver.find_element(By.CSS_SELECTOR, "h1.job-title").text
                    location = bot.driver.find_element(By.CSS_SELECTOR, "span.au-target.job-location").text
                    date_pub = bot.driver.find_element(By.CSS_SELECTOR, "span.au-target.job-postedDate").text

                    description_block = bot.driver.find_element(By.CSS_SELECTOR, "div.jd-info.au-target")
                    description = clean_description(description_block.text)

                    url = bot.driver.current_url

                    jobs_data.append({
                        "title": title,
                        "location": location,
                        "date": date_pub,
                        "url": url,
                        "description": description
                    })

                except Exception as e:
                    print("Erreur extraction:", e)

                bot.driver.close()
                bot.driver.switch_to.window(bot.driver.window_handles[0])

            except Exception as e:
                print(f"Erreur offre {i}: {e}")
        page_count += 1

        save_csv_incremental(jobs_data)

        print(f"Page {page_count} sauvegardée")

        # 👉 Cliquer sur "page suivante"
        bot.click(By.CSS_SELECTOR, "a.next-btn.au-target")
        bot.wait(2)



    print("FINISHED SCRAPING")
    bot.wait(1)

    # Revenir au premier onglet
    bot.switch_to_tab(0)

    bot.quit()


    df = pd.DataFrame(jobs_data)

    df.to_csv("thales_jobs.csv", index=False, encoding="utf-8")

    print(f"{len(df)} offres exportées dans thales_jobs.csv")