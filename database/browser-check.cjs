const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  const t = await browser.newPage();
  t.setDefaultTimeout(15000);
  const base = process.env.SITE;
  const btn = (n) => t.getByRole("button", { name: n, exact: true }).first();
  const errors = [];
  browser.on("context", (ctx) =>
    ctx.on("weberror", (e) => errors.push(e.error().message)),
  );
  t.on("pageerror", (e) => errors.push(e.message));
  try {
    await t.goto(base);
    await btn("Masuk").click();
    await t.fill("[name=login]", "biro");
    await t.fill("[name=password]", process.env.TESTPASS);
    await t
      .locator("[role=dialog]")
      .getByRole("button", { name: "Masuk", exact: true })
      .click();

    await btn("Akun").click();
    await btn("Tambah akun").click();
    await t.fill("input[name=login]", "uji.staff");
    await t.selectOption("[name=role]", "biro");
    for (const n of ["new_password", "confirm_password"])
      await t.fill("[name=" + n + "]", process.env.TESTPASS);
    await btn("Tambah akun").click();
    await t.getByText(/uji.staff · Staf Biro/).waitFor();
    await btn("Tutup").click();
    console.log("admin creates account");
    for (const width of [360, 390, 820, 1366]) {
      await t.setViewportSize({ width, height: 850 });
      await t.waitForTimeout(320);
      if (
        await t.evaluate(
          () => document.documentElement.scrollWidth > innerWidth + 1,
        )
      )
        throw Error("overflow " + width);
    }
    console.log("responsive widths OK");
    const u = await browser.newPage();
    u.setDefaultTimeout(12000);
    const signin = async (pass) => {
      await u.goto(base);
      await u.getByRole("button", { name: "Masuk", exact: true }).click();
      await u.fill("[name=login]", "uji.staff");
      await u.fill("[name=password]", pass);
      await u
        .locator("[role=dialog]")
        .getByRole("button", { name: "Masuk", exact: true })
        .click();
    };
    await signin(process.env.TESTPASS);
    await u.fill("[name=current_password]", process.env.TESTPASS);
    for (const n of ["new_password", "confirm_password"])
      await u.fill("[name=" + n + "]", process.env.TESTPASS + "a");
    await u.getByRole("button", { name: "Ganti kata sandi" }).click();
    await u.getByRole("button", { name: "Masuk", exact: true }).waitFor();
    await signin(process.env.TESTPASS + "a");
    await u.getByRole("button", { name: "Akun", exact: true }).click();
    await u.locator("[name=current_password]").waitFor();
    if (await u.getByText("Kelola akun").count()) throw Error("admin leakage");
    console.log("forced password change, staff without admin rights");
    await btn("Akun").click();
    await t
      .locator(".accountLine")
      .filter({ hasText: "uji.staff" })
      .getByRole("button", { name: "Nonaktifkan" })
      .click();
    await btn("Nonaktifkan").click();
    await t
      .locator(".accountLine")
      .filter({ hasText: "uji.staff" })
      .getByText(/Nonaktif$/)
      .waitFor();
    await u.reload();
    await u.getByRole("button", { name: "Masuk", exact: true }).waitFor();
    await btn("Tutup").click();
    console.log("staff session terminated");
    await t
      .locator("aside button")
      .filter({ hasText: "Evaluasi kelembagaan" })
      .click();
    await btn("Rekap penilaian").click();
    await t.getByText("Rincian hasil tersimpan").first().click();
    await t
      .getByText(/Keputusan #/)
      .first()
      .waitFor();
    await t
      .getByText(/34\/55/)
      .first()
      .waitFor();
    console.log("stored evaluation detail and score OK");
    await t
      .locator("aside button")
      .filter({ hasText: "Penataan kelembagaan" })
      .click();
    await t.locator(".case").first().click();
    await t.getByText("Tautkan profil UPTD", {exact:true}).click();
    await t.selectOption("#caseDetail select[name=profile_id]", {label:"Unit X · opd"});
    await btn("Tautkan UPTD").click();
    await t.getByText("Profil tertaut · Unit X").waitFor();
    console.log("Biro: linked an existing UPTD after completion");
    await btn("Catat usulan").click();
    await t.selectOption("[name=kind]", "UPTD");
    await t.fill("[name=subject_name]", "Unit Usulan Baru");
    await t.fill("[name=title]", "Pembentukan");
    await t.fill("[name=summary]", "Contoh");
    await t.setInputFiles("[name=pdf]", "frontend/pages-demo/contoh.pdf");
    await btn("Simpan usulan").click();
    await t
      .locator(".subjectSummary")
      .filter({ hasText: "Unit Usulan Baru" })
      .waitFor();
    console.log("internal UPTD creation");
    await t
      .locator("aside button")
      .filter({ hasText: "Data kelembagaan" })
      .click();
    const unit = page => page.locator(".item").filter({has:page.getByText("Unit",{exact:true})});
    await unit(t)
      .getByRole("button", { name: "Kelola", exact: true })
      .click();
    await t.locator("input[name=law_ids]").first().waitFor();
    for (const box of await t.locator("input[name=law_ids]").all())
      await box.check();
    await btn("Simpan").click();
    await t.locator("[role=dialog]").waitFor({ state: "hidden" });
    await t.reload();
    await unit(t).getByRole("button",{name:"Lihat profil"}).click();
    await t.locator(".profileLaws a").nth(2).waitFor();
    console.log("Biro: all three linked PDFs after reload");
    const pub = await browser.newPage();
    await pub.goto(base + "#profiles");
    await unit(pub)
      .getByRole("button", { name: "Lihat profil", exact: true })
      .click({ timeout: 8500 });
    await pub.locator(".profileLaws a").first().waitFor({ timeout: 8000 });
    const links = await pub.locator(".profileLaws a").allTextContents();
    if (
      links.length !== 2 ||
      !links.some((x) => x.includes("Uji 81")) ||
      !links.some((x) => x.includes("No. 123")) ||
      links.some((x) => x.includes("Uji 82"))
    )
      throw Error("public: " + links);
    console.log("Public: both published laws, draft hidden");
    if (errors.length) throw Error(errors.join(", "));
  } catch (e) {
    console.log(e.message, (await t.innerText("body")).slice(-420));
    process.exitCode = 1;
  } finally {
    await browser.close();
  }
})();
