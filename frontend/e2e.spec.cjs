const { test, expect } = require('@playwright/test');

test('dashboard shell and generator cards render', async ({ page }) => {
  await page.goto('/');

  await expect(page.locator('h1')).toHaveText('Educational Video Pipeline');
  await expect(
    page.getByRole('heading', { name: 'Autonomous Video Studio' })
  ).toBeVisible();
  await expect(
    page.getByPlaceholder('e.g. The Circulatory System')
  ).toBeVisible();
  await expect(
    page.getByRole('button', { name: 'Generate Autonomous Video Pipeline' })
  ).toBeVisible();
  await expect(
    page.getByRole('heading', { name: 'Celery Task Execution Monitor' })
  ).toBeVisible();
  await expect(
    page.getByRole('heading', { name: 'Cross-Platform Analytics' })
  ).toBeVisible();
  await expect(
    page.getByRole('heading', { name: 'ERP Order Event Simulator' })
  ).toBeVisible();
});

test('phase-6 branching player advances on choice click', async ({ page }) => {
  await page.goto('/');

  await expect(
    page.getByRole('heading', { name: 'Interactive Story Branching Web Player' })
  ).toBeVisible();
  await expect(page.getByText('Playing Scene 1')).toBeVisible();

  const choice = page.getByRole('button', {
    name: 'Left Ventricle (Systemic Loop)',
  });
  await expect(choice).toBeVisible();
  await choice.click();

  await expect(page.getByText('Playing Scene 2')).toBeVisible();
  await expect(
    page.getByText('High-pressure oxygenated blood exits through the aorta')
  ).toBeVisible();
});
