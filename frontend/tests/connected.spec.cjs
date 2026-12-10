const {test,expect}=require("@playwright/test");
test("real connected producer creation and logout",async({page})=>{
  await page.goto("http://127.0.0.1:8082/");
  await page.locator("#login [name=tenant_id]").fill("00000000-0000-0000-0000-000000000081");
  await page.locator("#login [name=email]").fill("browser@example.test");
  await page.locator("#login [name=password]").fill("Synthetic browser password");
  await page.locator("#login button").click();
  await expect(page.locator("#workspace")).toBeVisible();
  await page.locator("#producer [name=name]").fill("Producteur CI navigateur");
  await page.locator("#producer button").click();
  await expect(page.locator("#producers")).toContainText("Producteur CI navigateur");
  await expect(page.locator("#count-producers")).toHaveText("1");
  await page.locator("#logout").click();
  await expect(page.locator("#login")).toBeVisible();
  await expect(page.locator("#producers")).toBeEmpty();
});
