const {test,expect}=require("@playwright/test");
test("connected cooperative creation",async({page})=>{
 await page.goto("http://127.0.0.1:8082/");
 await page.locator("#login [name=tenant_id]").fill("00000000-0000-0000-0000-000000000081");
 await page.locator("#login [name=email]").fill("browser@example.test");
 await page.locator("#login [name=password]").fill("Synthetic browser password");
 await page.locator("#login button").click();
 await expect(page.locator("#workspace")).toBeVisible();
 await page.locator("#cooperative [name=name]").fill("Coopérative CI");
 await page.locator("#cooperative [name=locality]").fill("Kindia");
 await page.locator("#cooperative button").click();
 await expect(page.locator("#cooperative-list")).toContainText("Coopérative CI");
 await page.locator("#logout").click();
 await expect(page.locator("#cooperative-list")).toBeEmpty();
});
