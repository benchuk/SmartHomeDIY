async (page) => {
 const panel=page.getByRole('tabpanel');const input=panel.getByRole('textbox');
 const wait=async text=>page.waitForFunction(text=>Array.from(document.querySelectorAll('[role="tabpanel"]')).some(e=>e.textContent.includes(text)),text,{timeout:15000});
 const send=async text=>{await input.fill(text);await input.press('Enter');};const checks=[];
 await wait('STATUS requestedPower=OFF temperature=24 rx=0 tx=0 rejected=0 captured=NO txIdle=YES');checks.push('TX idle low after sketch setup');
 await send('replay');await wait('REJECT no captured NEC frame');checks.push('Empty replay rejected');
 await send('temp 31');await send('status');await wait('STATUS requestedPower=OFF temperature=24 rx=0 tx=0 rejected=2');checks.push('Out-of-range temperature rejected without TX');
 await send('on');await wait('STATUS requestedPower=ON temperature=24 rx=0 tx=1');checks.push('Demo power on');
 await page.waitForTimeout(500);await send('temp 26');await wait('STATUS requestedPower=ON temperature=26 rx=0 tx=2');checks.push('Valid temperature sent');
 await send('temp 26oops');await send('status');await wait('STATUS requestedPower=ON temperature=26 rx=0 tx=2 rejected=3');checks.push('Malformed temperature rejected');
 await page.waitForTimeout(500);await send('tx');await send('tx');await wait('REJECT cooldown');await send('status');await wait('STATUS requestedPower=ON temperature=26 rx=0 tx=3 rejected=4');checks.push('Rate limit enforced');
 await page.waitForTimeout(500);await send('temp 16');await wait('STATUS requestedPower=ON temperature=16');await send('minus');await send('status');await wait('STATUS requestedPower=ON temperature=16 rx=0 tx=4 rejected=5');checks.push('Temperature lower bound preserved');
 await page.waitForTimeout(500);
 await page.locator('wokwi-ir-remote [data-btn="menu"]').click();await wait('RX protocol=NEC address=0x0000 command=0xE2 captured=YES');checks.push('Remote NEC decoded on GPIO3');
 await page.getByRole('button',{name:'REPLAY blue pushbutton'}).click({delay:100});await wait('TX_BEGIN source=REPLAY address=0x0000 command=0xE2');checks.push('Blue button replays capture');
 await page.waitForTimeout(500);await page.getByRole('button',{name:'SEND DEMO green pushbutton'}).click({delay:100});await wait('TX_BEGIN source=BUTTON');checks.push('Green button transmits demo');
 await page.waitForTimeout(500);await send('off');await wait('STATUS requestedPower=OFF temperature=16 rx=1 tx=7 rejected=5 captured=YES txIdle=YES');checks.push('Final state and TX idle verified');
 await page.waitForTimeout(250);
 const serial=await panel.innerText();
 if(serial.includes('FAIL TX'))throw new Error('TX duration failure');
 return {pass:true,checks,serial};
}
