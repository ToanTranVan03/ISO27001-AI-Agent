// Opt in only for generated accounts in the disposable suite.
export function captureTrial(test, dashboard = false) {
  if (process.env.ISO_TEST_SCREENSHOTS !== '1' || process.env.ISO_ISOLATED_TEST !== '1' ||
      !/^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME || '')) return
  test.beforeEach(async ({page}) => {
    page.on('pageerror', e => console.log('pageerror', e.name))
    page.on('console', m => {
      if (m.type() === 'error') console.log('console-error', /CORS/i.test(m.text()) ? 'CORS' : 'other')
    })
    page.on('requestfailed', r => console.log('failed', r.resourceType(), r.failure()?.errorText))
    page.on('response', r => {
      if (r.status() >= 400) console.log('response', r.request().resourceType(), r.status())
    })
  })
  test.afterEach(async ({page}, info) => {
    if (info.status !== 'passed') return
    if (dashboard) {
      await page.goto('/')
      await page.getByLabel('Tên đăng nhập',{exact:true}).fill('release_admin')
      await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD)
      await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click()
      await page.getByRole('button',{name:'Tổng quan 56 control',exact:true}).click()
      await page.getByText('Tư vấn & khắc phục · từ phát hiện đến xác minh',{exact:true}).click()
      await page.getByText('Tiến độ khắc phục theo bộ phận',{exact:true}).click()
    }
    await page.screenshot({path:info.outputPath('screen.png'),mask:[page.locator('input')]})
  })
}
