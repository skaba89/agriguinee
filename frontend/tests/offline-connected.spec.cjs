const {test,expect}=require("@playwright/test");
test("offline capture and real replay after reconnect",async({page,context})=>{
 await page.goto("http://127.0.0.1:8082/");
 await page.locator("#login [name=tenant_id]").fill("00000000-0000-0000-0000-000000000081");
 await page.locator("#login [name=email]").fill("browser@example.test");
 await page.locator("#login [name=password]").fill("Synthetic browser password");
 await page.locator("#login button").click();
 await expect(page.locator("#offline-panel")).toBeVisible();
 await context.setOffline(true);
 await page.locator("#offline-producer [name=name]").fill("Producteur hors connexion CI");
 await page.locator("#offline-producer button").click();
 await expect(page.locator("#offline-message")).toContainText("Opération locale enregistrée");
 await context.setOffline(false);
 await page.locator("#offline-send").click();
 await expect(page.locator("#offline-message")).toContainText("1 opération(s)");
 await expect(page.locator("#producers")).toContainText("Producteur hors connexion CI");
 await page.locator("#offline-send").click();
 await expect(page.locator("#offline-message")).toContainText("0 opération(s)");
});
