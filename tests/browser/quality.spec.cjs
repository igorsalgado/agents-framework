const { test, expect } = require('@playwright/test');

for (const broken of [false, true]) {
  test(broken ? 'detecta regressão' : 'salva dados válidos', async ({ page }) => {
    await page.setContent(`
      <form><label>Nome<input required></label><button>Salvar</button></form>
      <output role="status"></output>
      <script>
        document.querySelector('form').onsubmit = e => {
          e.preventDefault();
          document.querySelector('output').textContent = '${broken ? 'Erro' : 'Salvo'}';
        };
      </script>`);
    const save = page.getByRole('button', { name: 'Salvar' });
    const status = page.getByRole('status');
    await save.click();
    await expect(status).toBeEmpty();
    await page.getByLabel('Nome').fill('Dado sintético');
    await save.click();
    await expect(status).not.toBeEmpty();
    if (broken) await expect(status).toHaveText('Erro');
    test.fail(broken, 'A asserção de aceite deve detectar a regressão');
    await expect(status).toHaveText('Salvo', { timeout: 1000 });
  });
}
