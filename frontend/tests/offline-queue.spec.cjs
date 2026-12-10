const {test,expect}=require("@playwright/test");
test("IndexedDB persists through reload and scopes acknowledged operations",async({page})=>{
  await page.goto("http://127.0.0.1:8083/");
  const scope={tenant_id:"tenant-a",user_id:"user-a"};
  const id=await page.evaluate(async s=>{
    const q=await import("/offline-queue.js");
    return q.enqueueProducer(s,"Synthetic producer");
  },scope);
  await page.reload();
  const result=await page.evaluate(async ({scope,id})=>{
    const q=await import("/offline-queue.js");
    const rows=await q.pending(scope);
    const other=await q.pending({...scope,tenant_id:"tenant-b"});
    const otherUser=await q.pending({...scope,user_id:"user-b"});
    await q.removeAcknowledged(scope,id);
    return {rows,other,otherUser,remaining:await q.pending(scope)};
  },{scope,id});
  expect(result.rows).toHaveLength(1);
  expect(result.rows[0].operation_id).toBe(id);
  expect(result.rows[0].payload.name).toBe("Synthetic producer");
  expect(result.other).toEqual([]);
  expect(result.otherUser).toEqual([]);
  expect(result.remaining).toEqual([]);
});
