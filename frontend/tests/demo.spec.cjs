const {test, expect}=require('@playwright/test');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const url=pathToFileURL(path.resolve(__dirname,'../premium.html')).href;
for(const width of [390,1280]){
 test('demo navigation '+width,async({page})=>{
  await page.setViewportSize({width,height:900});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url);
  await expect(page.getByRole('heading',{name:'Bienvenue sur Agri360 Africa'})).toBeVisible();
  await page.locator('#profile').selectOption({label:'Coopérative'});
  await page.locator('#enter').click();
  await expect(page.locator('#role')).toHaveText('Coopérative');
  for(const name of ['Exploitations','Récoltes','Coopératives','Marketplace','Traçabilité']){
   await page.getByRole('button',{name,exact:true}).click();
   await expect(page.locator('#page-title')).toHaveText(name);
   await expect(page.locator('tbody tr')).toHaveCount(3);
  }
  await page.locator('#exit').click();
  await expect(page.locator('#welcome')).toBeVisible();
  expect(errors).toEqual([]);
 });
}
