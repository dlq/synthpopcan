import { expect, test } from "@playwright/test";

async function openWorkbench(page) {
  await page.goto("/");
  await expect(page.locator("#workspace-location")).toHaveText(/\S/);
}

test("locale selection persists without changing server data", async ({ page }) => {
  await openWorkbench(page);
  const original = await page.evaluate(() => fetch("/api/app").then((r) => r.text()));
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#web-locale-label")).toHaveText("Langue");
  await expect(page.locator("html")).toHaveAttribute("lang", "fr-CA");
  expect(await page.evaluate(() => fetch("/api/app").then((r) => r.text()))).toBe(
    original,
  );
  await page.reload();
  await expect(page.locator("#web-locale")).toHaveValue("fr-CA");
  await expect(page.locator("#web-locale-label")).toHaveText("Langue");
});

test("language selector works with the keyboard and updates shared accessibility", async ({
  page,
}) => {
  await openWorkbench(page);
  await page.keyboard.press("Tab");
  await expect(page.locator("#web-locale")).toBeFocused();
  await page.keyboard.press("f");
  await expect(page.locator("#web-locale")).toHaveValue("fr-CA");
  await expect(page.locator("#web-locale")).toBeFocused();
  await expect(page.getByRole("heading", { name: "Exécutions" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Nouvelle exécution" })).toBeVisible();
  await expect(
    page.getByRole("region", { name: "Espace de travail des exécutions" }),
  ).toBeVisible();
  await expect(page.locator("#run-status")).toHaveText("Brouillon");
  await expect(page.locator("#web-locale-notice")).toContainText(
    "Version française provisoire",
  );
  await page.keyboard.press("Tab");
  await expect(page.locator("#new-run")).toBeFocused();
  await page.reload();
  await expect(page.locator("#web-locale")).toHaveValue("fr-CA");
  await expect(page.locator("#run-status")).toHaveText("Brouillon");
  await page.setViewportSize({ width: 375, height: 812 });
  const layout = await readHorizontalLayout(page);
  expect(layout.documentScrollWidth, JSON.stringify(layout)).toBeLessThanOrEqual(
    layout.viewportWidth,
  );
});

test("keyboard language changes update the visible label and preserve focus", async ({
  page,
}) => {
  await openWorkbench(page);
  const selector = page.locator("#web-locale");
  const label = page.locator("#web-locale-label");
  await page.keyboard.press("Tab");
  await expect(selector).toBeFocused();
  await expect(selector).toHaveValue("en-CA");

  await page.keyboard.press("f");
  await expect(selector).toHaveValue("fr-CA");
  await expect(label).toHaveText("Langue");
  await expect(label).toBeVisible();
  await expect(selector).toBeFocused();

  // Refocus to clear the native select's type-ahead buffer between choices.
  await page.keyboard.press("Tab");
  await page.keyboard.press("Shift+Tab");
  await expect(selector).toBeFocused();
  await page.keyboard.press("e");
  await expect(selector).toHaveValue("en-CA");
  await expect(label).toHaveText("Language");
  await expect(label).toBeVisible();
  await expect(selector).toBeFocused();
});

test("a missing French catalogue falls back to a usable English interface", async ({
  page,
}) => {
  await page.addInitScript(() => {
    localStorage.setItem("synthpopcan.web.locale.v1", "fr-CA");
  });
  await page.route("**/messages.fr-CA.json", (route) => route.fulfill({ status: 404 }));
  await openWorkbench(page);
  await expect(page.locator("#web-locale")).toHaveValue("en-CA");
  await expect(page.locator("#web-locale-label")).toHaveText("Language");
});

test("missing catalogues preserve the English shared navigation", async ({ page }) => {
  await page.route("**/messages.*.json", (route) => route.fulfill({ status: 404 }));
  await openWorkbench(page);
  await expect(page.getByRole("heading", { name: "Runs" })).toBeVisible();
  await expect(page.getByRole("button", { name: "New run" })).toBeVisible();
  await expect(page.getByRole("region", { name: "Runs workbench" })).toBeVisible();
  await expect(page.locator("#run-status")).toHaveText("Draft");
  await page.locator("#new-run").click();
  await page.locator("#use-demo-ipf").click();
  await expect(page.locator("#run-title")).toHaveText("IPF from margin tables");
  await expect(page.locator("#workbench-message")).toHaveText(
    "Demo files are ready to upload.",
  );
});

test("a displayed server error updates with locale while its response stays unchanged", async ({
  page,
}) => {
  const body = JSON.stringify({ error: "upload is invalid" });
  await page.route("**/api/uploads", (route) =>
    route.fulfill({ status: 400, contentType: "application/json", body }),
  );
  await openWorkbench(page);
  await page.getByRole("button", { name: /Use demo age\/sex files/ }).click();
  await page.getByRole("button", { name: "Upload and continue" }).click();
  await expect(page.locator("#workbench-message")).toContainText("Upload is invalid.");
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "Le fichier téléversé est invalide.",
  );
  expect(JSON.parse(body)).toEqual({ error: "upload is invalid" });
});

async function readHorizontalLayout(page) {
  return page.evaluate(() => {
    const elements = [
      document.documentElement,
      document.body,
      ...document.querySelectorAll("body *"),
    ];
    const describe = (element) => {
      const id = element.id ? `#${element.id}` : "";
      const classes = [...element.classList]
        .slice(0, 3)
        .map((name) => `.${name}`)
        .join("");
      return `${element.tagName.toLowerCase()}${id}${classes} (client=${element.clientWidth}; scroll=${element.scrollWidth})`;
    };
    return {
      viewportWidth: window.innerWidth,
      documentScrollWidth: document.documentElement.scrollWidth,
      scrollContainers: elements
        .filter((element) => element.scrollWidth > element.clientWidth)
        .slice(0, 10)
        .map(describe),
    };
  });
}

async function expectTextToFit(elements) {
  // Text can cross a neighbouring column even when the page itself fits.
  await expect(elements.first()).toBeVisible();
  const overflow = await elements.evaluateAll((nodes) =>
    nodes
      .filter((node) => node.scrollWidth > node.clientWidth)
      .map((node) => node.textContent.trim()),
  );
  expect(overflow).toEqual([]);
}

test("French step labels and model preflight cards fit beside run history", async ({
  page,
}) => {
  await page.setViewportSize({ width: 768, height: 1024 });
  await openWorkbench(page);
  await page.locator("#web-locale").selectOption("fr-CA");
  await page.locator("#new-run").press("Enter");
  await expect(page.locator("#run-steps")).toHaveAccessibleName(
    "Étapes de l’exécution IPF",
  );
  await expectTextToFit(page.locator("#run-steps li"));
  await page
    .getByRole("button", { name: /Utiliser les fichiers de démonstration/ })
    .press("Tab");
  await expect(page.locator("#start-model-workflow")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("#run-steps")).toHaveAccessibleName(
    "Étapes de l’exécution du modèle",
  );
  await page.locator("#run-model-select").selectOption("demo-linked-household-person");
  await page.getByRole("button", { name: /Vérifier le modèle/ }).press("Enter");
  await expect(page.locator("#preflight-results")).toContainText(
    "Examen de la confidentialité",
  );
  await expectTextToFit(page.locator("#preflight-results > div"));
});

test("French small-area controls and keyboard help fit a narrow screen", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 568 });
  await openWorkbench(page);
  await page.locator("#web-locale").press("f");
  await page.locator(".legacy-tools summary").press("Enter");
  await page.keyboard.press("Tab");
  const prepare = page.getByRole("button", {
    name: "Préparer une synthèse pour les petites régions",
  });
  await expect(prepare).toBeFocused();
  await page.keyboard.press("Enter");
  await expectTextToFit(
    page.locator('[data-workflow-panel="small-area"] > .panel-heading'),
  );
  await expectTextToFit(page.locator(".conditional-controls label"));
  await page.getByRole("button", { name: "Retour aux exécutions" }).press("Tab");
  const help = page.getByRole("note", { name: /Ce modèle publié relie les ménages/ });
  const popup = help.locator(".help-popup");
  await expect(help).toBeFocused();
  await expect(popup).toHaveCSS("opacity", "1");
  await expect(popup).toBeInViewport({ ratio: 1 });
  await expectTextToFit(popup);
  await page.keyboard.press("Tab");
  await expect(popup).toHaveCSS("opacity", "0");
  const model = page.locator("#small-area-premade-model");
  await expect(model).toBeFocused();
  await expect(model).toHaveAccessibleName(
    "Modèle préparé pour les ménages et les personnes",
  );
});

test("IPF presentation switches languages without changing the completed run", async ({
  page,
}) => {
  await openWorkbench(page);
  await page.locator("#new-run").click();
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#inputs-heading")).toHaveText(
    "Choisissez les deux fichiers d’entrée IPF",
  );
  await page.locator("#use-demo-ipf").click();
  await expect(page.locator("#workbench-message")).toContainText("démonstration");
  await page.locator("#upload-inputs").click();
  await expect(page.locator("#configure-heading")).toHaveText(
    "Configurer l’ajustement",
  );
  await page.locator("#check-preflight").click();
  await expect(page.locator("#preflight-results")).toContainText("Marges de contrôle");
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#preflight-results")).toContainText("Control margins");
  await page.locator("#start-run").click();
  await expect(page.locator("#results-heading")).toBeVisible({ timeout: 15000 });
  const before = await page.evaluate(() => fetch("/api/runs").then((r) => r.text()));
  const command = await page.locator("#reproduction-command").textContent();
  const artifactBytes = () =>
    page.locator("#run-artifacts a").evaluateAll(async (links) =>
      Promise.all(
        links.map(async (link) => ({
          href: link.getAttribute("href"),
          bytes: Array.from(
            new Uint8Array(await (await fetch(link.href)).arrayBuffer()),
          ),
        })),
      ),
    );
  const artifactsBefore = await artifactBytes();
  expect(artifactsBefore.length).toBeGreaterThan(0);
  const runPath = artifactsBefore[0].href.split("/artifacts/")[0];
  const runEvidence = () =>
    page.evaluate(async (path) => {
      const [run, events] = await Promise.all([
        fetch(path).then((response) => response.text()),
        fetch(`${path}/events`).then((response) => response.text()),
      ]);
      return { run, events };
    }, runPath);
  const evidenceBefore = await runEvidence();
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#fit-diagnostics")).toContainText("Convergence atteinte");
  await expect(page.locator("#progress-events")).toContainText(
    "Processus de calcul démarré",
  );
  await expect(page.locator("#progress-events")).toContainText("Exécution terminée");
  await expect(page.locator("#run-artifacts a").first()).toContainText("Télécharger");
  expect(await page.locator("#reproduction-command").textContent()).toBe(command);
  expect(await artifactBytes()).toEqual(artifactsBefore);
  expect(await runEvidence()).toEqual(evidenceBefore);
  expect(await page.evaluate(() => fetch("/api/runs").then((r) => r.text()))).toBe(
    before,
  );
});

test("the IPF demo produces equivalent weights in both locales", async ({ page }) => {
  await openWorkbench(page);
  const results = [];
  for (const locale of ["en-CA", "fr-CA"]) {
    await page.locator("#new-run").click();
    await page.locator("#web-locale").selectOption(locale);
    await page.locator("#use-demo-ipf").click();
    await page.locator("#upload-inputs").click();
    await expect(page.locator("#configure-heading")).toBeVisible();
    await page.locator("#check-preflight").click();
    await expect(page.locator("#start-run")).toBeEnabled();
    const request = page.waitForRequest(
      (item) =>
        item.method() === "POST" && new URL(item.url()).pathname === "/api/runs",
    );
    await page.locator("#start-run").click();
    const payload = (await request).postDataJSON();
    await expect(page.locator("#results-heading")).toBeVisible({ timeout: 15000 });
    const rows = await page.locator("#primary-preview tbody").textContent();
    const weights = await page
      .locator('#run-artifacts a[data-artifact-filename="weights.csv"]')
      .evaluate((link) => fetch(link.href).then((response) => response.text()));
    results.push({
      workflow: payload.workflow,
      options: payload.options,
      rows,
      weights,
    });
  }
  expect(results[1]).toEqual(results[0]);
});

test("SCN-WEB-001 runs durable demo IPF and recovers results after refresh", async ({
  page,
}) => {
  const consoleErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  await page.route("**/api/models", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: '{"models":[]}',
    }),
  );
  await openWorkbench(page);
  await expect(page).toHaveTitle("SynthPopCan");
  await expect(page.getByRole("heading", { name: "Runs" })).toBeVisible();
  await expect(page.getByRole("button", { name: "New run" })).toHaveCount(1);
  await page.getByRole("button", { name: "New run" }).click();
  await page.getByRole("button", { name: /Use demo age\/sex files/ }).click();
  await expect(page.locator("#seed-upload-status")).toContainText(
    "demo-age-sex-seed.csv",
  );
  await page.getByRole("button", { name: "Upload and continue" }).click();
  await expect(page.getByRole("heading", { name: "Configure the fit" })).toBeVisible();
  await expect(
    page.getByText("Compact fitted weights — one row per seed profile."),
  ).toBeVisible();
  await expect(page.locator("#ipf-max-iterations")).toBeHidden();
  await page.getByRole("button", { name: "Check inputs" }).click();
  await expect(page.getByRole("heading", { name: "Preflight" })).toBeVisible();
  await expect(page.locator("#preflight-results")).toContainText("4");
  await expect(page.locator("#preflight-results")).toContainText("age, sex");
  await page.getByRole("button", { name: "Start run" }).click();
  await expect(page.getByRole("heading", { name: "Results" })).toBeVisible({
    timeout: 15_000,
  });
  await expect(page.locator("#fit-diagnostics")).toContainText("Converged");
  await expect(page.locator("#progress-events")).toContainText(
    "Reading seed records and controls",
  );
  const originalRuns = await page.evaluate(() =>
    fetch("/api/runs").then((r) => r.text()),
  );
  await page.locator(".run-list-item").first().focus();
  await page.evaluate(() => {
    const select = document.querySelector("#web-locale");
    select.value = "fr-CA";
    select.dispatchEvent(new Event("change", { bubbles: true }));
  });
  await expect(page.locator(".run-list-item").first()).toBeFocused();
  expect(await page.evaluate(() => fetch("/api/runs").then((r) => r.text()))).toBe(
    originalRuns,
  );
  await expect(page.locator("#progress-events")).toContainText(
    "Lecture des enregistrements initiaux et des contrôles",
  );
  await expect(page.locator(".run-list-item").first()).toContainText("Réussie");
  await expect(page.locator("#run-status")).toHaveText("Réussie");
  await expect(page.locator("#primary-preview")).toContainText("weight");
  await expect(page.locator("#primary-preview tbody tr")).toHaveCount(4);
  await expect(
    page.getByRole("link", { name: "Télécharger weights.csv" }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Télécharger fit-report.json" }),
  ).toBeVisible();
  await expect(page.locator("#reproduction-command")).toContainText(
    "synthpopcan ipf fit",
  );
  await expect(page.locator(".run-list-item").first()).toBeVisible();

  await page.setViewportSize({ width: 375, height: 812 });
  await page.reload();
  await expect(
    page.getByRole("heading", { name: "Résultats", exact: true }),
  ).toBeVisible();
  await expect(page.locator("#primary-preview tbody tr")).toHaveCount(4);
  const layout = await readHorizontalLayout(page);
  expect(layout.documentScrollWidth, JSON.stringify(layout)).toBeLessThanOrEqual(
    layout.viewportWidth,
  );
  expect(consoleErrors).toEqual([]);
});

test("a new draft wins over a delayed initial run-history response", async ({
  page,
}) => {
  let detailRequested;
  const requestStarted = new Promise((resolve) => {
    detailRequested = resolve;
  });
  await page.route("**/api/runs/*", async (route) => {
    detailRequested();
    await new Promise((resolve) => setTimeout(resolve, 500));
    await route.continue();
  });
  await openWorkbench(page);
  await requestStarted;
  await page.getByRole("button", { name: "New run" }).click();
  await expect(page.locator("#ipf-seed-file")).toBeVisible();
  await page.waitForTimeout(750);
  await expect(page.locator("#ipf-seed-file")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Results" })).toBeHidden();
});

test("a legacy workflow wins over a delayed initial run detail", async ({ page }) => {
  let detailRequested;
  let releaseDetail;
  const requestStarted = new Promise((resolve) => {
    detailRequested = resolve;
  });
  const release = new Promise((resolve) => {
    releaseDetail = resolve;
  });
  await page.route("**/api/runs/*", async (route) => {
    detailRequested();
    await release;
    await route.continue();
  });

  await openWorkbench(page);
  await requestStarted;
  await page.getByText("Small-area workflow").click();
  await page.getByRole("button", { name: /Prepare a small-area synthesis/ }).click();
  releaseDetail();

  await expect(page.locator("#small-area-form")).toBeVisible();
  await page.waitForTimeout(250);
  await expect(page.locator("#small-area-form")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Results" })).toBeHidden();
});

test("a new draft preserves a delayed initial model catalogue", async ({ page }) => {
  let catalogueRequested;
  let releaseCatalogue;
  const requested = new Promise((resolve) => {
    catalogueRequested = resolve;
  });
  const release = new Promise((resolve) => {
    releaseCatalogue = resolve;
  });
  await page.route("**/api/models", async (route) => {
    catalogueRequested();
    await release;
    await route.continue();
  });

  await openWorkbench(page);
  await requested;
  await page.getByRole("button", { name: "New run" }).click();
  await page
    .getByRole("button", { name: "Generate from a prepared model", exact: true })
    .click();
  releaseCatalogue();

  await expect(
    page.locator('#run-model-select option[value="demo-linked-household-person"]'),
  ).toHaveCount(1);
  await page.locator("#run-model-select").selectOption("demo-linked-household-person");
  await expect(page.locator("#run-model-select")).toHaveValue(
    "demo-linked-household-person",
  );
});

test("edited files invalidate an upload even if its displayed text changes", async ({
  page,
}) => {
  let uploadStarted;
  let releaseUpload;
  const started = new Promise((resolve) => {
    uploadStarted = resolve;
  });
  const release = new Promise((resolve) => {
    releaseUpload = resolve;
  });
  await page.route("**/api/uploads", async (route) => {
    uploadStarted();
    await release;
    await route.continue();
  });
  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page.getByRole("button", { name: /Use demo age\/sex files/ }).click();
  await page.getByRole("button", { name: "Upload and continue" }).click();
  await started;
  await page.locator("#workbench-message").evaluate((element) => {
    element.textContent = "Téléversement en cours…";
  });
  await page.locator("#ipf-seed-file").setInputFiles({
    name: "replacement.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("age,sex\nyoung,F\n"),
  });
  await expect(page.locator("#workbench-message")).toContainText("Files changed");
  releaseUpload();
  await page.waitForTimeout(250);
  await expect(page.locator("#workbench-message")).toContainText("Files changed");
  await expect(
    page.getByRole("heading", { name: "Choose the two IPF input files" }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { name: "Configure the fit" })).toBeHidden();
});

test("edited IPF settings win over a delayed preflight response", async ({ page }) => {
  let preflightStarted;
  let releasePreflight;
  const started = new Promise((resolve) => {
    preflightStarted = resolve;
  });
  const release = new Promise((resolve) => {
    releasePreflight = resolve;
  });
  await page.route("**/api/preflight", async (route) => {
    preflightStarted();
    await release;
    await route.continue();
  });
  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page.getByRole("button", { name: /Use demo age\/sex files/ }).click();
  await page.getByRole("button", { name: "Upload and continue" }).click();
  await page.getByText("Advanced IPF settings").click();
  await page.getByRole("button", { name: "Check inputs" }).click();
  await started;
  await page.locator("#workbench-message").evaluate((element) => {
    element.textContent = "Vérification en cours…";
  });
  await page.locator("#ipf-weight-field").fill("WEIGHT");
  releasePreflight();

  await expect(page.locator("#workbench-message")).toContainText("Inputs changed");
  await page.waitForTimeout(250);
  await expect(page.getByRole("heading", { name: "Configure the fit" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Preflight" })).toBeHidden();
  await expect(page.locator("#start-run")).toBeDisabled();
});

test("edited model settings win over a delayed preflight response", async ({
  page,
}) => {
  await page.route("**/api/app", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 500));
    await route.continue();
  });
  let preflightStarted;
  let releasePreflight;
  const started = new Promise((resolve) => {
    preflightStarted = resolve;
  });
  const release = new Promise((resolve) => {
    releasePreflight = resolve;
  });
  await page.route("**/api/preflight", async (route) => {
    preflightStarted();
    await release;
    await route.continue();
  });
  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page
    .getByRole("button", { name: "Generate from a prepared model", exact: true })
    .click();
  await page.locator("#run-model-select").selectOption("demo-linked-household-person");
  await page.getByRole("button", { name: "Check model and scale" }).click();
  await started;
  await page.locator("#workbench-message").evaluate((element) => {
    element.textContent = "Vérification en cours…";
  });
  await page.locator("#run-model-households").fill("11");
  releasePreflight();

  await expect(page.locator("#workbench-message")).toContainText("Inputs changed");
  await page.waitForTimeout(250);
  await expect(page.locator("#model-inputs-heading")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Preflight" })).toBeHidden();
  await expect(page.locator("#start-run")).toBeDisabled();
  await expect(
    page.getByRole("button", { name: "Check model and scale" }),
  ).toBeEnabled();
});

test("durable IPF preflight blocks incompatible inputs", async ({ page }) => {
  await page.route("**/api/models", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: '{"models":[]}',
    }),
  );
  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page.locator("#ipf-seed-file").setInputFiles({
    name: "seed.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("id,age\n1,young\n"),
  });
  await page.locator("#ipf-controls-file").setInputFiles({
    name: "controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("margin,dimensions,age,count\nage,age,old,1\n"),
  });
  await page.getByRole("button", { name: "Upload and continue" }).click();
  const response = page.waitForResponse(
    (item) =>
      item.request().method() === "POST" && item.url().endsWith("/api/preflight"),
  );
  await page.getByRole("button", { name: "Check inputs" }).click();
  const serverReport = await (await response).json();
  await expect(page.locator("#workbench-message")).toContainText(
    "missing control categories",
  );
  await expect(page.getByRole("button", { name: "Start run" })).toBeDisabled();
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "catégories de contrôle absentes des données initiales : old",
  );
  await expect(page.locator("#workbench-message")).toContainText(
    "catégories des données initiales absentes des contrôles : young",
  );
  await expect(page.locator("#workbench-message")).toContainText(
    "aucun enregistrement initial correspondant à age=old",
  );
  expect(serverReport.input_diagnostics.dimensions[0].detail).toContain(
    "missing control categories: old",
  );
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "missing control categories",
  );
});

test("IPF preflight server errors switch languages without changing the response", async ({
  page,
}) => {
  const body = JSON.stringify({ error: "preflight request is invalid" });
  await page.route("**/api/preflight", (route) =>
    route.fulfill({ status: 400, contentType: "application/json", body }),
  );
  await openWorkbench(page);
  await page.locator("#new-run").click();
  await page.locator("#use-demo-ipf").click();
  await page.locator("#upload-inputs").click();
  await page.locator("#check-preflight").click();
  await expect(page.locator("#workbench-message")).toContainText(
    "preflight request is invalid",
  );
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "demande de vérification préalable est invalide",
  );
  expect(JSON.parse(body)).toEqual({ error: "preflight request is invalid" });
});

test("IPF diagnostics retain their original details when catalogues are unavailable", async ({
  page,
}) => {
  await page.route("**/messages.*.json", (route) => route.fulfill({ status: 404 }));
  await openWorkbench(page);
  await page.locator("#new-run").click();
  await page.locator("#ipf-seed-file").setInputFiles({
    name: "seed.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("id,age\n1,young\n"),
  });
  await page.locator("#ipf-controls-file").setInputFiles({
    name: "controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("margin,dimensions,age,count\nage,age,old,1\n"),
  });
  await page.locator("#upload-inputs").click();
  await page.locator("#check-preflight").click();
  await expect(page.locator("#workbench-message")).toContainText(
    "missing control categories: old",
  );
  await expect(page.locator("#workbench-message")).not.toContainText(
    "Message unavailable.",
  );
});

test("missing seed columns are explained without interpreting source labels as HTML", async ({
  page,
}) => {
  await openWorkbench(page);
  await page.locator("#new-run").click();
  await page.locator("#web-locale").selectOption("fr-CA");
  await page.locator("#ipf-seed-file").setInputFiles({
    name: "seed.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("id,age\n1,young\n"),
  });
  await page.locator("#ipf-controls-file").setInputFiles({
    name: "controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from('margin,dimensions,<img>,count\n"<test>",<img>,x,1\n'),
  });
  await page.locator("#upload-inputs").click();
  await page.locator("#check-preflight").click();
  await expect(page.locator("#workbench-message")).toContainText(
    "colonne de la dimension <img> manque dans les données initiales",
  );
  await expect(page.locator("#workbench-message img")).toHaveCount(0);
  await expect(page.locator("#start-run")).toBeDisabled();
  await page.locator('[data-go-step="configure"]').click();
  await page.locator(".advanced-options summary").click();
  await page.locator("#ipf-max-iterations").fill("99");
  await expect(page.locator("#workbench-message")).toContainText(
    "données d’entrée ont changé",
  );
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#workbench-message")).toContainText("Inputs changed");
});

test("active durable IPF run can be cancelled", async ({ page }) => {
  await page.route("**/api/models", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: '{"models":[]}',
    }),
  );
  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page.getByRole("button", { name: /Use demo age\/sex files/ }).click();
  await page.getByRole("button", { name: "Upload and continue" }).click();
  await page.getByRole("button", { name: "Check inputs" }).click();
  await page.getByRole("button", { name: "Start run" }).click();
  const cancel = page.getByRole("button", { name: "Cancel run" });
  await cancel.click();
  await expect(page.locator("#run-status")).toContainText(/Cancelled|Cancelling/, {
    timeout: 10_000,
  });
});

test("model generation switches locale while preserving model data and results", async ({
  page,
}) => {
  await openWorkbench(page);
  await page.locator("#new-run").click();
  await page.locator("#web-locale").selectOption("fr-CA");
  await page.locator("#start-model-workflow").click();
  await expect(page.locator("#run-subtitle")).toContainText(
    "ménages et les personnes qui les composent",
  );
  await expect(page.locator("#check-model-preflight")).toContainText(
    "Vérifier le modèle",
  );
  await page.locator("#check-model-preflight").click();
  await expect(page.locator("#workbench-message")).toContainText(
    "Choisissez un modèle du catalogue",
  );
  await page.locator("#run-model-select").selectOption("demo-linked-household-person");
  const selectedName = await page
    .locator("#run-model-select option:checked")
    .textContent();
  await page.locator("#run-model-households").fill("4");
  await page.locator("#run-model-conditions").fill("invalid");
  await page.locator("#check-model-preflight").click();
  await expect(page.locator("#workbench-message")).toContainText("paires nom=valeur");
  await page.locator("#run-model-conditions").fill("geo=Demo North");
  await page.locator("#check-model-preflight").click();
  await expect(page.locator("#preflight-results")).toContainText(
    "Modèle proposé pour publication",
  );
  await page.locator('[data-go-step="configure"]').click();
  await expect(page.locator("#run-model-select")).toBeVisible();
  await expect(page.locator("#run-model-select option:checked")).toHaveText(
    selectedName,
  );
  await page.locator("#check-model-preflight").click();
  await page.locator("#start-run").click();
  await expect(page.locator("#results-heading")).toBeVisible({ timeout: 15000 });
  await expect(page.locator("#fit-diagnostics")).toContainText("Ménages générés");
  await expect(page.locator("#run-kicker")).toContainText("Exécution ");
  await expect(page.locator("#preview-heading")).toHaveText("Aperçu des ménages");
  await expect(page.locator("#secondary-preview-heading")).toHaveText(
    "Aperçu des personnes",
  );
  const before = await page.evaluate(() => fetch("/api/runs").then((r) => r.text()));
  const command = await page.locator("#reproduction-command").textContent();
  const modelArtifacts = async () =>
    page
      .locator("#run-artifacts a")
      .evaluateAll(async (links) =>
        Promise.all(
          links
            .filter((link) =>
              ["households.csv", "persons.csv"].includes(link.dataset.artifactFilename),
            )
            .map((link) => fetch(link.href).then((response) => response.text())),
        ),
      );
  const firstArtifacts = await modelArtifacts();
  expect(firstArtifacts).toHaveLength(2);
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#fit-diagnostics")).toContainText("Generated households");
  await expect(page.locator("#run-kicker")).toContainText("Run ");
  expect(await page.locator("#reproduction-command").textContent()).toBe(command);
  expect(await page.evaluate(() => fetch("/api/runs").then((r) => r.text()))).toBe(
    before,
  );
  await page.locator("#new-run").click();
  await page.locator("#start-model-workflow").click();
  await page.locator("#run-model-select").selectOption("demo-linked-household-person");
  await page.locator("#run-model-households").fill("4");
  await page.locator("#run-model-conditions").fill("geo=Demo North");
  await page.locator("#check-model-preflight").click();
  await page.locator("#start-run").click();
  await expect(page.locator("#primary-preview tbody tr")).toHaveCount(4, {
    timeout: 15000,
  });
  expect(await modelArtifacts()).toEqual(firstArtifacts);
  await page.locator("#new-run").click();
  await page.locator("#use-demo-ipf").click();
  await page.locator("#upload-inputs").click();
  await page.locator("#check-preflight").click();
  await page.locator("#start-run").click();
  await expect(page.locator("#results-intro")).toHaveText(
    "The completed run and its artifacts are stored in the local workspace.",
    { timeout: 15000 },
  );
});

test("SCN-WEB-002 inspects and generates from a linked model package", async ({
  page,
}) => {
  const consoleErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page
    .getByRole("button", { name: "Generate from a prepared model", exact: true })
    .click();
  await page.locator("#run-model-select").selectOption("demo-linked-household-person");
  await page.locator("#run-model-households").fill("4");
  await page.locator("#run-model-conditions").fill("geo=Demo North");
  await page.getByRole("button", { name: "Check model and scale" }).click();
  await expect(page.getByRole("heading", { name: "Preflight" })).toBeVisible();
  await expect(page.locator("#preflight-results")).toContainText(
    "Publishable candidate",
  );
  await expect(page.locator("#preflight-results")).toContainText(
    /safe synthetic demo/i,
  );
  await page.getByRole("button", { name: "Start run" }).click();
  await expect(page.getByRole("heading", { name: "Results" })).toBeVisible({
    timeout: 15_000,
  });
  await expect(page.locator("#fit-diagnostics")).toContainText("Generated households");
  await expect(page.locator("#fit-diagnostics")).toContainText("Passed");
  await expect(page.locator("#primary-preview tbody tr")).toHaveCount(4);
  await expect(page.locator("#secondary-preview tbody tr")).not.toHaveCount(0);
  await expect(
    page.getByRole("link", { name: "Download households.csv" }),
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "Download persons.csv" })).toBeVisible();
  await expect(page.locator("#reproduction-command")).toContainText(
    "synthpopcan models generate",
  );
  expect(consoleErrors).toEqual([]);
});

test("downloadable catalogue models install without returning their payload", async ({
  page,
}) => {
  let installed = false;
  const model = () => ({
    id: "large-model",
    name: "Large model",
    geography: "Canada",
    distribution: "download",
    installed,
  });
  await page.route("**/api/models", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ models: [model()] }),
    }),
  );
  await page.route("**/api/models/large-model/install", (route) => {
    installed = true;
    return route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ model: model() }),
    });
  });

  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page
    .getByRole("button", { name: "Generate from a prepared model", exact: true })
    .click();
  await page.locator("#run-model-select").selectOption("large-model");
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#run-model-select option:checked")).toHaveText(
    "Large model · Canada · téléchargement requis",
  );
  await expect(page.locator("#install-run-model")).toHaveText(
    "Télécharger le modèle sélectionné",
  );
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(
    page.getByRole("button", { name: "Download selected model" }),
  ).toBeEnabled();
  await page.getByRole("button", { name: "Download selected model" }).click();
  await expect(page.locator("#run-model-catalogue-status")).toContainText(
    "downloaded, verified",
  );
  await expect(page.locator("#run-model-select")).toHaveValue("large-model");
  await expect(
    page.getByRole("button", { name: "Remove downloaded model" }),
  ).toBeEnabled();
});

test("model download failures switch language without changing the response", async ({
  page,
}) => {
  const body = JSON.stringify({ error: "model download failed" });
  await page.route("**/api/models", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        models: [
          {
            id: "fictional",
            name: "Source name",
            geography: "Source geography",
            distribution: "download",
            installed: false,
          },
        ],
      }),
    }),
  );
  await page.route("**/api/models/fictional/install", (route) =>
    route.fulfill({ status: 502, contentType: "application/json", body }),
  );
  await openWorkbench(page);
  await page.locator("#new-run").click();
  await page.locator("#start-model-workflow").click();
  await page.locator("#run-model-select").selectOption("fictional");
  await page.locator("#install-run-model").click();
  await expect(page.locator("#run-model-catalogue-status")).toContainText(
    "Check your connection",
  );
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#run-model-catalogue-status")).toContainText(
    "Vérifiez votre connexion",
  );
  await expect(page.locator("#run-model-select option:checked")).toContainText(
    "Source name · Source geography",
  );
  expect(JSON.parse(body)).toEqual({ error: "model download failed" });
});

test("small-area estimate and durable run switch languages without altering evidence", async ({
  page,
}) => {
  await openWorkbench(page);
  await page.locator("#web-locale").selectOption("fr-CA");
  await page.locator(".legacy-tools summary").click();
  await page.locator('[data-workflow-tab="small-area"]').click();
  await expect(page.locator(".workbench")).toBeHidden();
  await expect(page.locator("#small-area-back")).toHaveText("Retour aux exécutions");
  await page.locator("#small-area-back").click();
  await expect(page.locator(".workbench")).toBeVisible();
  await page.locator('[data-workflow-tab="small-area"]').click();
  await page.setViewportSize({ width: 375, height: 812 });
  const layout = await readHorizontalLayout(page);
  expect(layout.documentScrollWidth, JSON.stringify(layout)).toBeLessThanOrEqual(
    layout.viewportWidth,
  );
  const model = page.locator("#small-area-premade-model");
  await expect(
    model.locator('option[value="demo-linked-household-person"]'),
  ).toHaveCount(1);
  await model.selectOption("demo-linked-household-person");
  const selected = await model.locator("option:checked").textContent();
  await expect(page.locator("#small-area-geo-dimension")).toHaveAttribute(
    "aria-label",
    "Dimension géographique",
  );
  await expect(
    page.locator(".help-label[data-i18n-help] .help-popup").first(),
  ).toContainText("modèle publié");
  await page.locator("#small-area-controls-file").setInputFiles({
    name: "fictional-controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(
      'margin,dimensions,tract,tenure,count\ntenure,"tract,tenure",001,owner,2\ntenure,"tract,tenure",001,renter,1\ntenure,"tract,tenure",002,owner,2\ntenure,"tract,tenure",002,renter,1\n',
    ),
  });
  await page.locator("#small-area-geo-dimension").fill("tract");
  await page.locator("#small-area-candidate-households").fill("20");
  await page.locator("#small-area-pool-size").fill("20");
  await page.locator("#small-area-subsample-seed").fill("7");
  const response = page.waitForResponse(
    (item) =>
      item.url().endsWith("/api/preflight") && item.request().method() === "POST",
  );
  await page.locator('#small-area-form button[type="submit"]').click();
  const preflight = await (await response).json();
  const result = page.locator("#small-area-result");
  await expect(result).toContainText("Régions cibles2");
  await expect(result).toContainText("Ménages cibles6");
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(result).toContainText("Target geographies2");
  await expect(model.locator("option:checked")).toHaveText(selected);
  expect(preflight.request.options.geography_dimension).toBe("tract");
  await page.locator("#web-locale").selectOption("fr-CA");
  await result.locator("button").click();
  await expect(page.locator("#results-heading")).toBeVisible({ timeout: 20000 });
  await expect(page.locator("#fit-diagnostics")).toContainText("Ménages attribués");
  await expect(page.locator("#preview-heading")).toHaveText(
    "Aperçu des ménages attribués",
  );
  const command = await page.locator("#reproduction-command").textContent();
  const links = await page
    .locator("#run-artifacts a")
    .evaluateAll((items) => items.map((item) => item.getAttribute("href")));
  const runPath = links[0].split("/artifacts/")[0];
  const evidence = () =>
    page.evaluate(
      async ({ path, urls }) =>
        Promise.all(
          [path, `${path}/events`, ...urls].map((url) =>
            fetch(url).then((r) => r.text()),
          ),
        ),
      { path: runPath, urls: links },
    );
  const before = await evidence();
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#fit-diagnostics")).toContainText("Assigned households");
  expect(await evidence()).toEqual(before);
  expect(await page.locator("#reproduction-command").textContent()).toBe(command);
});

test("small-area conditional input errors update with language", async ({ page }) => {
  await openWorkbench(page);
  await page.locator("#web-locale").selectOption("fr-CA");
  await page.locator(".legacy-tools summary").click();
  await page.locator('[data-workflow-tab="small-area"]').click();
  await page
    .locator("#small-area-premade-model")
    .selectOption("demo-linked-household-person");
  await page.locator("#small-area-controls-file").setInputFiles({
    name: "c.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("margin,dimensions,age,count\nage,age,young,1\n"),
  });
  await page
    .locator("#small-area-education-pack")
    .selectOption("statcan-2021-education-ct-v1");
  await page.locator('#small-area-form button[type="submit"]').click();
  await expect(page.locator("#small-area-result")).toContainText(
    "ensemble sur la scolarité et son fichier source",
  );
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#small-area-result")).toContainText(
    "education pack and its source file",
  );
});

test("small-area server diagnostics preserve the response across locale changes", async ({
  page,
}) => {
  const original =
    "A required conditional source count is suppressed or unavailable. Choose an area with published controls or omit the affected pack.";
  const body = JSON.stringify({ error: original });
  await page.route("**/api/preflight", (route) =>
    route.fulfill({ status: 400, contentType: "application/json", body }),
  );
  await openWorkbench(page);
  await page.locator(".legacy-tools summary").click();
  await page.locator('[data-workflow-tab="small-area"]').click();
  await page
    .locator("#small-area-premade-model")
    .selectOption("demo-linked-household-person");
  await page.locator("#small-area-controls-file").setInputFiles({
    name: "controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("margin,dimensions,age,count\nage,age,young,1\n"),
  });
  await page.locator('#small-area-form button[type="submit"]').click();
  await expect(page.locator("#small-area-result")).toContainText(
    "suppressed or unavailable",
  );
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#small-area-result")).toContainText(
    "supprimé ou indisponible",
  );
  expect(JSON.parse(body)).toEqual({ error: original });
});

test("small-area run creation reports server compatibility failures in both languages", async ({
  page,
}) => {
  const original =
    "A required conditional source count is suppressed or unavailable. Choose an area with published controls or omit the affected pack.";
  await page.route("**/api/runs", (route) =>
    route.request().method() === "POST"
      ? route.fulfill({ status: 400, json: { error: original } })
      : route.continue(),
  );
  await openWorkbench(page);
  await page.locator(".legacy-tools summary").click();
  await page.locator('[data-workflow-tab="small-area"]').click();
  await page
    .locator("#small-area-premade-model")
    .selectOption("demo-linked-household-person");
  await page.locator("#small-area-controls-file").setInputFiles({
    name: "controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(
      'margin,dimensions,tract,tenure,count\ntenure,"tract,tenure",001,owner,2\ntenure,"tract,tenure",001,renter,1\n',
    ),
  });
  await page.locator("#small-area-geo-dimension").fill("tract");
  await page.locator("#small-area-candidate-households").fill("20");
  await page.locator('#small-area-form button[type="submit"]').click();
  await page.locator("#small-area-result button").click();
  await expect(page.locator("#small-area-result")).toContainText(
    "suppressed or unavailable",
  );
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#small-area-result")).toContainText(
    "supprimé ou indisponible",
  );
});

test("small-area non-convergence warnings rerender without changing summary data", async ({
  page,
}) => {
  const id = "20261114T000000Z-abcdefabcdef";
  const run = {
    run_id: id,
    workflow: "small_area",
    status: "succeeded",
    created_at: "2026-11-14T00:00:00Z",
    summary: {
      assigned_households: 6,
      assigned_persons: 12,
      total_geographies: 2,
      non_converged_count: 2,
      max_abs_error: 1,
      largest_residuals: [
        {
          abs_error: 0.0000123,
          geography: "001",
          margin: "age",
          categories: { group: "None" },
        },
      ],
      calibration_mode: "ipu",
    },
    artifacts: [],
    reproduction: { shell: "synthpopcan geo synthesize" },
  };
  await page.route("**/api/runs", (route) => route.fulfill({ json: { runs: [run] } }));
  await page.route(`**/api/runs/${id}`, (route) => route.fulfill({ json: run }));
  await openWorkbench(page);
  await expect(page.locator("#workbench-message")).toContainText(
    "2 geographies did not converge",
  );
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "2 régions n’ont pas convergé",
  );
  await expect(page.locator("#fit-diagnostics")).toContainText(
    "Régions sans convergence",
  );
  await expect(page.locator("#fit-diagnostics")).toContainText(
    "0,0000123 dans 001 · age · group=None",
  );
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#fit-diagnostics")).toContainText(
    "0.0000123 in 001 · age · group=None",
  );
  expect(run.summary.non_converged_count).toBe(2);
});

test("SCN-WEB-003 runs durable linked small-area synthesis", async ({ page }) => {
  const consoleErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  let firstPreflightStarted;
  let releaseFirstPreflight;
  let holdFirstPreflight = true;
  const preflightStarted = new Promise((resolve) => {
    firstPreflightStarted = resolve;
  });
  const releasePreflight = new Promise((resolve) => {
    releaseFirstPreflight = resolve;
  });
  await page.route("**/api/preflight", async (route) => {
    if (holdFirstPreflight) {
      holdFirstPreflight = false;
      firstPreflightStarted();
      await releasePreflight;
    }
    await route.continue();
  });
  await openWorkbench(page);
  await page.getByText("Small-area workflow").click();
  await page.getByRole("button", { name: /Prepare a small-area synthesis/ }).click();
  await expect(
    page.locator(
      '#small-area-premade-model option[value="demo-linked-household-person"]',
    ),
  ).toHaveCount(1);
  await page
    .locator("#small-area-premade-model")
    .selectOption("demo-linked-household-person");
  await page.locator("#small-area-controls-file").setInputFiles({
    name: "demo-tract-controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(
      "margin,dimensions,tract,tenure,count\n" +
        'tenure,"tract,tenure",001,owner,2\n' +
        'tenure,"tract,tenure",001,renter,1\n' +
        'tenure,"tract,tenure",002,owner,2\n' +
        'tenure,"tract,tenure",002,renter,1\n',
    ),
  });
  await page.locator("#small-area-geo-dimension").fill("tract");
  await page.locator("#small-area-candidate-households").fill("20");
  await page.locator("#small-area-pool-size").fill("20");
  await page.locator("#small-area-subsample-seed").fill("7");
  await page.getByRole("button", { name: "Estimate and prepare" }).click();
  await preflightStarted;
  await page.locator("#small-area-result").evaluate((element) => {
    element.textContent = "Vérification en cours…";
  });
  await page.locator("#small-area-candidate-households").fill("21");
  releaseFirstPreflight();
  await expect(page.locator("#small-area-result")).toContainText("Inputs changed");
  await expect(
    page.getByRole("button", { name: "Start durable small-area run" }),
  ).toHaveCount(0);
  await page.locator("#small-area-candidate-households").fill("20");
  await page.getByRole("button", { name: "Estimate and prepare" }).click();

  const result = page.locator("#small-area-result");
  await expect(result).toContainText("Target geographies2");
  let startRequested;
  let releaseStaleStart;
  let staleStartCompleted;
  const startPending = new Promise((resolve) => {
    startRequested = resolve;
  });
  const startRelease = new Promise((resolve) => {
    releaseStaleStart = resolve;
  });
  const startDone = new Promise((resolve) => {
    staleStartCompleted = resolve;
  });
  const interceptStaleStart = async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    startRequested();
    await startRelease;
    await route.fulfill({ json: { run_id: "fictional-stale-run" } });
    staleStartCompleted();
  };
  await page.route("**/api/runs", interceptStaleStart);
  await result.getByRole("button", { name: "Start durable small-area run" }).click();
  await startPending;
  await result.evaluate((element) => {
    element.textContent = "Démarrage en cours…";
  });
  await page.locator("#small-area-candidate-households").fill("21");
  await expect(result).toContainText("Inputs changed");
  releaseStaleStart();
  await startDone;
  await page.unroute("**/api/runs", interceptStaleStart);
  await page.locator("#small-area-candidate-households").fill("20");
  await page.getByRole("button", { name: "Estimate and prepare" }).click();
  await expect(result).toContainText("Target geographies2");
  await result.getByRole("button", { name: "Start durable small-area run" }).click();
  await expect(page.getByRole("heading", { name: "Results" })).toBeVisible({
    timeout: 15_000,
  });
  await expect(page.locator("#fit-diagnostics")).toContainText("Assigned households");
  await expect(page.locator("#fit-diagnostics")).toContainText("Non-converged");
  await expect(page.locator("#primary-preview tbody tr")).toHaveCount(6);
  await expect(page.locator("#secondary-preview tbody tr")).not.toHaveCount(0);
  await expect(page.getByRole("link", { name: "Download report.json" })).toBeVisible();
  await expect(page.locator("#reproduction-command")).toContainText(
    "synthpopcan geo synthesize",
  );
  expect(consoleErrors).toEqual([]);
});

test("reviewed control-pack selection requires bound evidence", async ({ page }) => {
  const consoleErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  await page.route("**/api/control-packs", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        control_packs: [
          {
            identifier: "statcan-2021-core-private-household-da-v1",
            census_vintage: 2021,
            geography_level: "da",
            label: "2021 core private-household DA controls",
          },
        ],
      }),
    }),
  );

  await openWorkbench(page);
  await page.getByText("Small-area workflow").click();
  await page.getByRole("button", { name: /Prepare a small-area synthesis/ }).click();
  const selector = page.locator("#small-area-control-pack");
  await expect(selector).toContainText("2021 DA");
  await selector.selectOption("statcan-2021-core-private-household-da-v1");

  const evidence = page.locator("#small-area-control-pack-evidence-file");
  await expect(evidence).toHaveJSProperty("required", true);
  await expect(page.locator("#small-area-geo-dimension")).toHaveValue("da");
  await expect(page.locator("#small-area-geo-column")).toHaveValue("da");
  expect(await evidence.evaluate((element) => element.checkValidity())).toBe(false);

  await selector.selectOption("");
  await expect(evidence).toHaveJSProperty("required", false);
  expect(consoleErrors).toEqual([]);
});

test("conditional control selections explain missing sources", async ({ page }) => {
  const consoleErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  await openWorkbench(page);
  await page.getByText("Small-area workflow").click();
  await page.getByRole("button", { name: /Prepare a small-area synthesis/ }).click();
  await expect(
    page.locator(
      '#small-area-premade-model option[value="demo-linked-household-person"]',
    ),
  ).toHaveCount(1);
  await page
    .locator("#small-area-premade-model")
    .selectOption("demo-linked-household-person");
  await page.locator("#small-area-controls-file").setInputFiles({
    name: "controls.csv",
    mimeType: "text/csv",
    buffer: Buffer.from('margin,dimensions,ct,group,count\nsize,"ct,group",1,a,1\n'),
  });
  await page
    .locator("#small-area-education-pack")
    .selectOption("statcan-2021-education-ct-v1");
  await page.locator("#small-area-integerization").selectOption("swap");
  await page.getByRole("button", { name: "Estimate and prepare" }).click();
  await expect(page.locator("#small-area-result")).toContainText(
    "Choose both the education pack",
  );
  await page
    .locator("#small-area-form")
    .screenshot({ path: "/tmp/synthpopcan-conditional-controls.png" });
  expect(consoleErrors).toEqual([]);
});

test("small-area interruption and restart failures switch languages", async ({
  page,
}) => {
  const id = "20261114T000000Z-abcdefabcdef";
  const run = {
    run_id: id,
    workflow: "small_area",
    status: "interrupted",
    created_at: "2026-11-14T00:00:00Z",
    error: { message: "Run interrupted." },
  };
  const body = JSON.stringify({
    error: "Not enough workspace capacity to restart this run.",
  });
  await page.route("**/api/runs", (route) => route.fulfill({ json: { runs: [run] } }));
  await page.route(`**/api/runs/${id}`, (route) => route.fulfill({ json: run }));
  await page.route(`**/api/runs/${id}/restart`, (route) =>
    route.fulfill({ status: 400, contentType: "application/json", body }),
  );
  await openWorkbench(page);
  await expect(page.locator("#restart-run")).toBeVisible();
  await page.locator("#web-locale").selectOption("fr-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "Exécution interrompue",
  );
  await page.locator("#restart-run").click();
  await expect(page.locator("#workbench-message")).toContainText(
    "espace disque disponible est insuffisant",
  );
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.locator("#workbench-message")).toContainText(
    "Not enough workspace capacity",
  );
  expect(JSON.parse(body)).toEqual({
    error: "Not enough workspace capacity to restart this run.",
  });
});

test("an interrupted small-area run can start a fresh restart", async ({ page }) => {
  const originalId = "20261114T000000Z-abcdefabcdef";
  const newId = "20261114T000001Z-abcdef123456";
  const original = {
    run_id: originalId,
    workflow: "small_area",
    status: "interrupted",
    created_at: "2026-11-14T00:00:00Z",
    error: { message: "Run interrupted." },
  };
  const restarted = {
    ...original,
    run_id: newId,
    status: "queued",
    error: null,
    restarted_from: originalId,
  };
  let posted = false;
  const errors = [];
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.route("**/api/runs", (route) =>
    route.fulfill({ json: { runs: posted ? [restarted, original] : [original] } }),
  );
  await page.route(`**/api/runs/${originalId}/restart`, (route) => {
    posted = route.request().method() === "POST";
    return route.fulfill({ status: 202, json: restarted });
  });
  await page.route(`**/api/runs/${originalId}`, (route) =>
    route.fulfill({ json: original }),
  );
  await page.route(`**/api/runs/${newId}`, (route) =>
    route.fulfill({ json: restarted }),
  );
  await page.route(`**/api/runs/${newId}/events`, (route) =>
    route.fulfill({ status: 200, contentType: "text/event-stream", body: "" }),
  );
  await openWorkbench(page);
  await expect(page.locator("#run-status")).toHaveText("Interrupted");
  await expect(
    page.getByRole("button", { name: "Restart from saved inputs" }),
  ).toBeVisible();
  await page.locator("#web-locale").selectOption("fr-CA");
  await page.locator("#restart-run").click();
  await expect(page.locator("#run-status")).toHaveText("En attente");
  await expect(page.locator("#run-kicker")).toContainText("abcdef123456");
  await page.locator("#web-locale").selectOption("en-CA");
  await expect(page.getByRole("button", { name: "Cancel run" })).toBeEnabled();
  expect(posted).toBe(true);
  expect(errors).toEqual([]);
  await page.screenshot({ path: "/tmp/synthpopcan-restart-run.png" });
  await page.locator(".run-list-item").filter({ hasText: "Interrupted" }).click();
  await expect(
    page.getByRole("button", { name: "Restart from saved inputs" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "New run" }).click();
  await expect(page.locator("#restart-run")).toHaveAttribute("hidden", "");
});

test("model catalogue failure leaves both workflows usable", async ({ page }) => {
  const consoleErrors = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  await page.route("**/api/models", (route) =>
    route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({ error: "catalogue unavailable" }),
    }),
  );

  await openWorkbench(page);
  await page.getByRole("button", { name: "New run" }).click();
  await page
    .getByRole("button", { name: "Generate from a prepared model", exact: true })
    .click();
  await expect(page.locator("#run-model-select")).toContainText(
    "Premade models unavailable",
  );
  await expect(page.locator("#small-area-premade-model")).toContainText(
    "Premade models unavailable",
  );
  expect(consoleErrors.filter((message) => message.includes("ReferenceError"))).toEqual(
    [],
  );
});
