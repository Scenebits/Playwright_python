from playwright.sync_api import sync_playwright
import pytest
import uuid
from playwright.sync_api import Page, expect

def test_register(page: Page):
   # 1. Oldal betöltése
   page.goto("https://automationteststore.com/")

   page.get_by_role("link", name="Login or register").click()
   page.locator("div", has_text="I am a new customer.").get_by_role("button", name="Continue").click()

   #Regisztrációs userek megkülönöztethetősége miatt
   unique_id = str(uuid.uuid4())[:8]

   #Regisztrációs adatlap kitöltése sablon adatokkal
   page.locator("#AccountFrm_firstname").fill("Teszt")
   page.locator("#AccountFrm_lastname").fill("Elek")
   page.locator("#AccountFrm_email").fill(f"test_{unique_id}@example.com")
   page.locator("#AccountFrm_address_1").fill("Fő utca 1.")
   page.locator("#AccountFrm_city").fill("Szeged")
   page.locator("#AccountFrm_zone_id").select_option(label="Greater London") 
   page.locator("#AccountFrm_postcode").fill("12345")
      
   page.locator("#AccountFrm_loginname").fill(f"user_{unique_id}")
   page.locator("#AccountFrm_password").fill("qwert123!")
   page.locator("#AccountFrm_confirm").fill("qwert123!")
   page.locator("#AccountFrm_agree").check()


   page.get_by_role("button", name="Continue").click()

   # Ellenőrizzük a regisztrációt
   expect(page.locator(".maintext")).to_contain_text("Your Account Has Been Created!")

   #Visszatérünk a főoldalra modularitás miatt
   page.get_by_title("Automation Test Store").click()



def test_buy_expensive_tshirts(page: Page):

   page.goto("https://automationteststore.com/")
   # 3. Pólók (T-shirts) kategória navigáció
   page.get_by_role("link", name="Apparel & accessories").hover()
   page.get_by_role("link", name="T-shirts").click()

   prices_locator = page.locator('//div[@class="oneprice"]')

   # Végigiterálunk az összes elemen és kilogoljuk a szövegüket
   for price in prices_locator.all():
      print(price.inner_text())

   # 4.
   # Megkeressük a termék konténereket -> benne a képpel és az árukkal
   product_containers = page.locator(".col-md-3.col-sm-6.col-xs-12")
   
   products = []
   for i in range(product_containers.count()):
      #kikeressük hanyadik elemmel dolgozunk
      container = product_containers.nth(i)

      
      #price_value = float(price_text.replace('$', '').replace(',', '').strip())
      #kinyerjük az árukat -> oneprice alapján
      price_text = container.locator(".oneprice").inner_text()
      price_value = float(price_text.replace('$', '').strip())

      #legvégül eltároljuk ezeket az értékeket objektumként a tömbben
      products.append({"index": i, "price": price_value})

   # 4.1. Rendezés ár szerint csökkenő sorrendbe (a teljes listán)
   sorted_products = sorted(products, key=lambda x: x['price'], reverse=True)
   selected_price = 0

   # 4.2. Megkeressük a legdrágábbat, ami nincs 'nostock' állapotban
   for item in sorted_products:
      container = product_containers.nth(item['index'])
    
      # Ellenőrizzük a nostock elemet az adott konténeren belül
      is_out_of_stock = container.locator('.nostock').count() > 0
    
      if not is_out_of_stock:
        # Ha raktáron van, rákattintunk a kosár gombra
         cart_button = container.locator(".productcart")
        
         if cart_button.count() > 0:
            cart_button.click()
            selected_price = item['price']
            print(f"Siker: {item['price']} árú termék kosárba rakva.")                      
            break  # Kilépünk a ciklusból, mert megvan a legdrágább elem
      else:
         print(f"Átugorva (nostock): {item['price']}")



   # 5. Vásárlás befejezése
   #Leellenőrizzük hogy sikeresen hozzáadtuk a terméket a kosárhoz -> vásárlásnál ha fizetésre kattintunk már nem történik semmi
   page.locator('//ul[@class="productpagecart"]').click()
   page.locator("#cart_checkout1").click()
   

   total_locator = page.locator("span.cart_total")
   actual_total_text = total_locator.inner_text()
   actual_total_value = float(actual_total_text.replace('$', ''))

   assert actual_total_value == selected_price, f"Várt ár: {selected_price}, de {actual_total_value} szerepel a kosárban."