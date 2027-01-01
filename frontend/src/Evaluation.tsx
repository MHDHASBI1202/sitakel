import {
  AlertCircle,
  ArrowRight,
  Check,
  ChevronLeft,
  ChevronRight,
  Files,
  ListChecks,
  ExternalLink,
  LockKeyhole,
  Save,
} from "lucide-react";
import "./workflow.css";
import { canLeave, notify } from "./ui";
import { ResultsPanel } from "./Results";
import { useState, useEffect, useRef } from "react";
import {
  Head,
  Badge,
  Modal,
  useData,
  api,
  type Session,
  type Queue,
} from "./ui";
type Answer = {
  level: string;
  note: string;
  link: string;
  correction: string;
  checked?: string;
  reviewer?: string;
  reviewed_at?: string;
};
type Assessment = {
  reviewSaved: boolean;
  org: string;
  rev: number;
  status: string;
  answers: Answer[];
  items: {
    name: string;
    levels: { indicator: string; evidence: string; requires_link: boolean }[];
  }[];
  history: {
    day: string;
    status: string;
    actor: string;
    corrections?: { index: number; note: string }[];
  }[];
};
const levels = ["I", "II", "III", "IV", "V"];
export function Evaluation({
  s,
  initialOwner = "",
}: {
  s: Session;
  initialOwner?: string;
}) {
  const [owner, choose] = useState(
      s.user?.role === "opd" ? s.user.login : initialOwner,
    ),
    [results, toggle] = useState(false),
    [v, refresh] = useState(0);
  const [filter, filterBy] = useState(""),
    [query, search] = useState("");
  const { value: rows, error } = useData<Queue[]>("evaluasi?v=" + v);
  const visible = rows?.filter(
    (r) =>
      (!filter || r.status === filter) &&
      r.org.toLowerCase().includes(query.trim().toLowerCase()),
  );
  return (
    <>
      <Head
        title={
          s.user?.role === "biro"
            ? "Evaluasi kelembagaan"
            : "Evaluasi kematangan organisasi"
        }
      >
        <button className="btn" onClick={() => toggle(!results)}>
          {results ? "Kembali ke penilaian" : "Rekap penilaian"}
        </button>
      </Head>
      {results && (
        <div className="card">
          <ResultsPanel s={s} />
        </div>
      )}
      <div hidden={!!owner || results} className="card reviewDesk">
        <h2>
          {results
            ? "Rekap " + s.today.slice(0, 4)
            : "Verifikasi tim · Penilaian kematangan OPD"}
        </h2>
        <div className="reviewFilters">
          {["", "Menunggu verifikasi", "Perlu perbaikan", "Terverifikasi"].map(
            (label) => (
              <button
                key={label}
                aria-pressed={label === filter}
                onClick={() => filterBy(label)}
              >
                {label || "Semua"}{" "}
                <b>
                  {rows?.filter((x) => !label || x.status === label).length ||
                    0}
                </b>
              </button>
            ),
          )}
        </div>
        <div className="search queueSearch">
          <input
            aria-label="Cari OPD"
            placeholder="Cari nama OPD"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          <select
            aria-label="Status penilaian"
            value={filter}
            onChange={(e) => filterBy(e.target.value)}
          >
            <option value="">Semua status</option>
            {["Menunggu verifikasi", "Perlu perbaikan", "Terverifikasi"].map(
              (t) => (
                <option key={t}>{t}</option>
              ),
            )}
          </select>
        </div>
        {rows && rows.length > 0 && !visible?.length && (
          <p>Tidak ada penilaian yang cocok.</p>
        )}
        {error ||
          visible?.map((r) => (
            <div key={r.owner} className="item row between orgRecord">
              <b>
                {r.org}
                {r.progress && (
                  <span className="queueProgress">
                    {r.progress.accepted} sesuai · {r.progress.flagged} perlu
                    perbaikan ·{" "}
                    {r.progress.total -
                      r.progress.flagged -
                      r.progress.accepted}{" "}
                    belum diperiksa
                  </span>
                )}
              </b>
              <Badge s={r.status} />
              {!results && (
                <button className="btn" onClick={() => choose(r.owner)}>
                  {r.progress
                    ? r.progress.accepted + r.progress.flagged
                      ? "Lanjutkan verifikasi"
                      : "Mulai verifikasi"
                    : "Buka penilaian"}
                </button>
              )}
            </div>
          ))}
        {rows && !rows.length && <p>Belum ada penilaian yang dikirim.</p>}
      </div>
      {owner && (
        <div hidden={results}>
          {s.user?.role === "biro" && (
            <button
              className="btn mb-3"
              onClick={() => {
                if (canLeave()) {
                  choose("");
                  refresh(v + 1);
                }
              }}
            >
              ← Daftar penilaian
            </button>
          )}
          <Load
            key={owner + ":" + v}
            s={s}
            owner={owner}
            reload={() => refresh(v + 1)}
          />
        </div>
      )}
    </>
  );
}
type Props = { s: Session; owner: string; reload: () => void };
function Load(props: Props) {
  const { value, error } = useData<Assessment>("evaluasi/" + props.owner);
  return value ? (
    <Editor {...props} data={value} />
  ) : (
    <p>{error || "Memuat…"}</p>
  );
}
function validLink(raw: string) {
  if (!/^https?:\/\/[^\s/]/i.test(raw) || /\s/.test(raw)) return false;
  try {
    return !!new URL(raw).hostname;
  } catch {
    return false;
  }
}
function Editor({ s, owner, data, reload }: Props & { data: Assessment }) {
  const { status, org, history } = data;
  const items = data.items.map((item) => ({
    ...item,
    name: item.name
      .replace("Perangda", "Perangkat Daerah")
      .replace("(Sop)", "(SOP)")
      .replace("Resiko", "Risiko")
      .replace(/ Dan /g, " dan ")
      .replace(" Yang ", " yang "),
  }));
  const biro = s.user?.role === "biro",
    teamView = biro && status !== "Terverifikasi",
    checking = biro && status === "Menunggu verifikasi",
    fixing = status === "Perlu perbaikan",
    writable = !biro && (fixing || status === "Draf");
  const [answers, set] = useState(data.answers),
    [revision, revise] = useState(data.rev),
    [saved, save] = useState(data.answers),
    [i, index] = useState(() =>
      Math.max(
        0,
        data.answers.findIndex((x) =>
          fixing
            ? !!x.correction
            : checking
              ? x.checked !== "yes" && !x.correction
              : !x.level,
        ),
      ),
    ),
    [modal, open] = useState(""),
    [text, write] = useState(""),
    [err, error] = useState(""),
    [busy, wait] = useState(false);
  const dirty = answers !== saved;
  useEffect(() => {
    if (!dirty) return;
    function warn(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = true;
    }
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);
  const panel = useRef<HTMLDivElement>(null);
  const a = answers[i],
    item = items[i],
    level = item.levels[Number(a.level) - 1];
  const edit = writable && (!fixing || !!a.correction);
  const marked = answers.flatMap((x, j) => (x.correction ? [j] : []));
  const optional = (j: number) =>
    items[j].levels[+answers[j].level - 1]?.requires_link === false;
  function complete(x: Answer, j: number) {
    return (
      !!x.level && (x.link.trim() ? validLink(x.link.trim()) : optional(j))
    );
  }
  const ready = answers.map((x, j) =>
    teamView ? x.checked === "yes" || !!x.correction : complete(x, j),
  );
  const count = ready.filter(Boolean).length;
  const decision = checking
    ? marked.length
      ? "Minta perbaikan"
      : "Verifikasi"
    : fixing
      ? "Kirim ulang"
      : "Kirim penilaian";
  function jump(n: number) {
    index(n);
    error("");
    open("");
    requestAnimationFrame(() => {
      panel.current?.focus({ preventScroll: true });
      if (
        panel.current &&
        (innerWidth <= 950 || panel.current.getBoundingClientRect().top < 65)
      )
        panel.current.scrollIntoView({ block: "start" });
    });
  }
  function update(v: Partial<Answer>) {
    if (busy) return;
    error("");
    set(answers.map((old, j) => (i === j ? { ...old, ...v } : old)));
  }
  function review() {
    const missing = ready.indexOf(false);
    if (missing >= 0 && decision !== "Minta perbaikan") {
      jump(missing);
      error(
        checking
          ? "Periksa bukti dan tandai variabel ini terlebih dahulu."
          : "Lengkapi tingkat dan tautan bukti yang diperlukan.",
      );
      return;
    }
    open("confirm");
  }
  async function send(action: string) {
    if (busy) return;
    if (writable) {
      const bad = answers.findIndex(
        (x) => !!x.link.trim() && !validLink(x.link.trim()),
      );
      if (bad >= 0) {
        jump(bad);
        error("Periksa format tautan bukti.");
        return;
      }
    }
    wait(true);
    error("");
    const body = new FormData();
    body.set("csrf", s.csrf);
    body.set("rev", String(revision));
    body.set("action", action);
    answers.forEach((x, j) =>
      Object.entries(x).forEach(([k, v]) => body.set(k + j, v)),
    );
    try {
      const r = await api<{ rev: number; answers?: Answer[] }>("evaluasi/" + owner, body);
      if (action === "Simpan draf" || action === "Simpan pemeriksaan") {
        if (r.answers) set(r.answers);
        save(r.answers ?? answers);
        revise(r.rev ?? revision + 1);
        notify(
          checking
            ? "Pemeriksaan tersimpan. Keputusan belum dikirim."
            : "Draf penilaian tersimpan.",
        );
        return;
      }
      notify(
        checking
          ? marked.length
            ? "Catatan perbaikan dikirim ke OPD."
            : "Penilaian terverifikasi."
          : "Penilaian dikirim ke Biro Organisasi.",
      );
      reload();
    } catch (e) {
      error((e as Error).message);
      open("");
    } finally {
      wait(false);
    }
  }
  const lastReturn = history.find((h) => h.status === "Perlu perbaikan");
  const previous = checking
    ? lastReturn?.corrections?.find((c) => c.index === i)
    : null;
  const pct = Math.round((count / items.length) * 100);
  const label = (x: Answer, j: number) =>
    x.correction
      ? "Perlu perbaikan"
      : status === "Terverifikasi"
        ? "Terverifikasi"
        : teamView
          ? x.checked === "yes"
            ? "Diperiksa · sesuai"
            : "Belum diperiksa"
          : ready[j]
            ? "Lengkap"
            : x.level
              ? "Bukti belum lengkap"
              : "Belum diisi";
  return (
    <div className="assessment" data-unsaved={dirty}>
      <section className="card summaryBar">
        <div>
          <div className="eyebrow">
            Periode {s.today.slice(0, 4)} ·{" "}
            {biro ? "Verifikasi tim Biro" : "Penilaian mandiri"}
          </div>
          <div className="row">
            <h2>{org}</h2>
            <Badge s={status} />
          </div>
        </div>
        <div className="meter">
          <div className="row between">
            <span>
              {fixing
                ? `Perlu koreksi pada ${marked.length} variabel`
                : `${count} dari ${items.length} variabel ${checking ? "ditinjau" : "lengkap"}`}
            </span>
            {!fixing && <b>{pct}%</b>}
          </div>
          {!fixing && (
            <progress
              aria-label={
                checking ? "Progres pemeriksaan" : "Kelengkapan penilaian"
              }
              value={count}
              max={items.length}
            />
          )}
        </div>
      </section>
      {checking && (
        <section className="teamReview" aria-label="Progres verifikasi tim">
          <div role="status">
            <strong>{count - marked.length} sesuai</strong>
            <span>{marked.length} perlu perbaikan</span>
            <span>{items.length - count} belum diperiksa</span>
          </div>
          {count < items.length && (
            <button
              className="quiet"
              onClick={() => {
                const next = ready.indexOf(false, i + 1);
                jump(next < 0 ? ready.indexOf(false) : next);
              }}
            >
              Ke yang belum diperiksa <ArrowRight size={15} />
            </button>
          )}
        </section>
      )}
      <div className="stepsNav" aria-label="Navigasi cepat variabel">
        {items.map((v, j) => (
          <button
            key={j}
            type="button"
            onClick={() => jump(j)}
            aria-current={i === j ? "step" : undefined}
            title={v.name + " · " + label(answers[j], j)}
            aria-label={
              "Ke variabel " +
              (j + 1) +
              " " +
              v.name +
              ", " +
              label(answers[j], j)
            }
            data-state={
              answers[j].correction ? "fix" : ready[j] ? "done" : "todo"
            }
          >
            {answers[j].correction ? "! " : ""}
            {j + 1}
          </button>
        ))}
      </div>
      <div className="workGrid">
        <section className="card variableNav">
          <div className="row between">
            <h2>Daftar variabel</h2>
            {ready.includes(false) && (writable || checking) && (
              <button
                className="quiet"
                onClick={() => jump(ready.indexOf(false))}
              >
                {checking ? "Belum diperiksa" : "Belum lengkap"}{" "}
                <ArrowRight size={14} />
              </button>
            )}
          </div>
          <div className="variables">
            {items.map((x, j) => (
              <button
                key={j}
                aria-current={j === i ? "step" : undefined}
                data-state={
                  answers[j].correction ? "fix" : ready[j] ? "done" : "todo"
                }
                onClick={() => jump(j)}
              >
                <span className="num">
                  {answers[j].correction ? (
                    <AlertCircle size={17} />
                  ) : ready[j] ? (
                    <Check size={16} />
                  ) : (
                    j + 1
                  )}
                </span>
                <span>
                  {x.name}
                  <small>
                    {label(answers[j], j)}
                    {answers[j].level
                      ? " · Tingkat " + levels[+answers[j].level - 1]
                      : ""}
                  </small>
                </span>
              </button>
            ))}
          </div>
        </section>
        <section className="card variableBody" tabIndex={-1} ref={panel}>
          <div className="row between">
            <div className="eyebrow">
              Variabel {i + 1} / {items.length}
            </div>
            <div className="row">
              <button
                className="btn move"
                aria-label="Sebelumnya"
                disabled={i === 0}
                onClick={() => jump(i - 1)}
              >
                <ChevronLeft size={16} />
              </button>
              <button
                className="btn move"
                aria-label="Berikutnya"
                disabled={i === items.length - 1}
                onClick={() => jump(i + 1)}
              >
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
          <h2>{item.name}</h2>
          {biro && (
            <span
              className="teamMark"
              data-result={a.correction ? "fix" : ready[i] ? "ok" : "pending"}
            >
              {label(a, i)}
            </span>
          )}
          {fixing && (
            <div className="workHint warn">
              {writable
                ? "Hanya variabel bertanda yang dapat diperbaiki."
                : "Menunggu perbaikan OPD."}
              <div className="row">
                {marked.map((j) => (
                  <button className="quiet" key={j} onClick={() => jump(j)}>
                    Variabel {j + 1} ↗
                  </button>
                ))}
              </div>
            </div>
          )}
          {(a.correction || previous) && (
            <div
              className={
                a.correction ? "workHint correctionNotice" : "workHint warn"
              }
            >
              <b>
                {a.correction
                  ? "Catatan perbaikan"
                  : "Catatan pada pengembalian terakhir"}
              </b>
              <div>{a.correction || previous?.note}</div>
            </div>
          )}
          {!edit && !checking && (
            <p className="lockText">
              <LockKeyhole size={15} />{" "}
              {fixing
                ? "Variabel ini terkunci."
                : status === "Terverifikasi"
                  ? "Penilaian telah diverifikasi."
                  : "Isian terkunci selama pemeriksaan Biro."}
            </p>
          )}
          {edit ? (
            <fieldset className="levelPicker" disabled={busy}>
              <legend>Tingkat kematangan</legend>
              <p>
                Pilih satu tingkat yang sesuai dengan kondisi OPD. Periksa
                indikator dan bukti di bawahnya.
              </p>
              <div>
                {item.levels.map((_, j) => (
                  <label key={j}>
                    <input
                      type="radio"
                      name="level"
                      value={j + 1}
                      checked={a.level === String(j + 1)}
                      onChange={(e) => update({ level: e.target.value })}
                    />
                    <span>
                      <small>Tingkat</small>
                      {levels[j]}
                    </span>
                  </label>
                ))}
              </div>
            </fieldset>
          ) : (
            <b>Tingkat {levels[+a.level - 1] || "belum dipilih"}</b>
          )}
          {level && (
            <div className="guidance" aria-live="polite">
              <b>
                <ListChecks size={17} /> Indikator tingkat{" "}
                {levels[+a.level - 1]}
              </b>
              <p>{level.indicator}</p>
              <b>
                <Files size={16} /> Bukti dukung
              </b>
              <p>{level.evidence.replace(/^SDA\s*(?=[A-Z])/, "SDA · ")}</p>
            </div>
          )}
          {edit ? (
            <>
              <label className="field">
                Tautan bukti dukung{" "}
                {level && (optional(i) ? "(opsional)" : "(wajib)")}
                <input
                  disabled={busy}
                  type="url"
                  maxLength={3000}
                  placeholder="https://…"
                  value={a.link}
                  onChange={(e) => update({ link: e.target.value })}
                />
                <small className="muted">
                  {a.link.trim() && !validLink(a.link.trim())
                    ? "Gunakan alamat lengkap http:// atau https:// tanpa spasi."
                    : "Pastikan pemeriksa Biro dapat membuka tautan ini."}
                </small>
              </label>
              <label className="field">
                Catatan OPD (opsional)
                <textarea
                  disabled={busy}
                  maxLength={3000}
                  rows={2}
                  value={a.note}
                  onChange={(e) => update({ note: e.target.value })}
                  placeholder="Keterangan tambahan tentang bukti atau kondisi OPD"
                />
              </label>
            </>
          ) : (
            <div className="proofRead">
              {a.link && validLink(a.link) ? (
                <a
                  className="btn link"
                  href={a.link}
                  target="_blank"
                  rel="noreferrer"
                >
                  Buka bukti dukung <ExternalLink size={15} />
                </a>
              ) : (
                <p>Tidak ada tautan bukti.</p>
              )}
              {a.note && (
                <p>
                  <b>Catatan OPD</b>
                  <br />
                  {a.note}
                </p>
              )}
            </div>
          )}
          {biro && saved[i]?.reviewer && (
            <p className="muted">
              Pemeriksa terakhir variabel ini · {saved[i].reviewer}
              {saved[i].reviewed_at && " · " + saved[i].reviewed_at + " WIB"}
            </p>
          )}
          {checking && !a.correction && (
            <label className="checkEvidence">
              <input
                disabled={busy}
                type="checkbox"
                checked={a.checked === "yes"}
                onChange={(e) =>
                  update({ checked: e.target.checked ? "yes" : "" })
                }
              />
              Indikator dan bukti sudah saya periksa dan sesuai.
            </label>
          )}
          <div className="row between">
            <small className="muted" role="status">
              {dirty
                ? checking
                  ? "Pemeriksaan belum tersimpan"
                  : "Perubahan belum tersimpan"
                : checking && (data.reviewSaved || revision > data.rev)
                  ? "Pemeriksaan tim tersimpan · keputusan belum dikirim"
                  : writable && revision
                    ? "Draf tersimpan"
                    : ""}
            </small>
            {i < items.length - 1 && (
              <button className="quiet" onClick={() => jump(i + 1)}>
                Variabel berikutnya <ArrowRight size={15} />
              </button>
            )}
          </div>
          {(writable || checking) && (
            <div className="workActions">
              {err && <p role="alert">{err}</p>}
              {checking && (
                <button
                  className="btn"
                  disabled={busy || !dirty}
                  onClick={() => send("Simpan pemeriksaan")}
                >
                  <Save size={16} />
                  Simpan pemeriksaan
                </button>
              )}
              {checking ? (
                <button
                  className="btn"
                  disabled={busy}
                  onClick={() => {
                    write(a.correction);
                    open("note");
                  }}
                >
                  {a.correction ? "Ubah catatan" : "Catat perbaikan variabel"}
                </button>
              ) : (
                <button
                  className="btn"
                  disabled={busy}
                  onClick={() => send("Simpan draf")}
                >
                  <Save size={16} />
                  Simpan draf
                </button>
              )}
              {writable && count < items.length ? (
                <button
                  className="btn"
                  disabled={busy}
                  onClick={() => jump(ready.indexOf(false))}
                >
                  Lengkapi {items.length - count} variabel{" "}
                  <ArrowRight size={15} />
                </button>
              ) : (
                <button
                  disabled={busy}
                  className="btn primary"
                  onClick={review}
                >
                  {checking
                    ? marked.length
                      ? "Kembalikan ke OPD"
                      : "Putuskan verifikasi"
                    : decision}
                  <ArrowRight size={15} />
                </button>
              )}
            </div>
          )}
          <details className="workHistory">
            <summary>Riwayat penilaian ({history.length})</summary>
            {!history.length && <p>Belum ada pengiriman.</p>}
            {history.map((h, j) => (
              <div className="item" key={j}>
                <b>{h.status}</b> · {h.day} · {h.actor}
                {h.corrections?.map((c) => (
                  <div key={c.index}>
                    {items[c.index]?.name} — {c.note}
                  </div>
                ))}
              </div>
            ))}
          </details>
        </section>
      </div>
      {modal === "note" && (
        <Modal title="Catat perbaikan variabel" close={() => open("")}>
          <div className="row">
            {[
              "Tautan tidak bisa dibuka. Periksa alamat tautan dan kirim ulang.",
              "Akses terkunci. Berikan izin baca kepada pemeriksa Biro.",
            ].map((reason, j) => (
              <button
                className="btn"
                key={reason}
                onClick={() =>
                  write((t) =>
                    t.includes(reason)
                      ? t
                      : [t, reason].filter(Boolean).join(" "),
                  )
                }
              >
                {j ? "Akses terkunci" : "Tautan bermasalah"}
              </button>
            ))}
          </div>
          <label className="field">
            {item.name}
            <textarea
              maxLength={3000}
              placeholder="Sebutkan bukti atau isian yang perlu diperbaiki."
              value={text}
              onChange={(e) => write(e.target.value)}
            />
          </label>
          <button
            className="btn primary"
            disabled={!text.trim() && !a.correction}
            onClick={() => {
              update({ correction: text.trim(), checked: "" });
              open("");
            }}
          >
            {text.trim() ? "Simpan catatan" : "Hapus tanda"}
          </button>
        </Modal>
      )}
      {modal === "confirm" && (
        <Modal
          title={decision}
          close={() => {
            if (!busy) open("");
          }}
        >
          <p>
            <b>{org}</b> · {s.today.slice(0, 4)}
          </p>
          <p>
            {checking
              ? marked.length
                ? "OPD hanya dapat mengubah variabel yang ditandai."
                : "Seluruh variabel sudah diperiksa. Penilaian akan dikunci sebagai terverifikasi."
              : "Setelah dikirim, isian dikunci sampai Biro meminta perbaikan."}
          </p>
          <div className="checkSummary">
            {answers.map((x, j) =>
              checking && marked.length && !x.correction ? null : (
                <button key={j} disabled={busy} onClick={() => jump(j)}>
                  <b>
                    {j + 1}. {items[j].name}
                  </b>
                  <span>
                    {checking && x.correction
                      ? x.correction
                      : "Tingkat " + levels[+x.level - 1]}
                  </span>
                </button>
              ),
            )}
          </div>
          <button
            className="btn primary"
            disabled={busy}
            onClick={() => send(decision)}
          >
            {busy ? "Memproses…" : "Konfirmasi " + decision.toLowerCase()}
          </button>
        </Modal>
      )}
    </div>
  );
}
