import {
  Check,
  Clock3,
  Layers,
  History,
  Route,
  Plus,
  CalendarDays,
} from "lucide-react";
import { useState } from "react";
import {
  Badge,
  Head,
  Form,
  Modal,
  Field,
  Pdf,
  code,
  useData,
  matches,
  type Case,
  type List,
  type Session,
} from "./ui";
import { Edit } from "./Catalog";
type Event = {
  sender: string;
  recorded?: string;
  id: number;
  action: string;
  day: string;
  note: string;
  pdf?: number;
  extra?: number;
};
import { Meter } from "./Experience";
type Detail = {
  linked?: string;
  links?: { id: number; title: string; parent: string }[];
  c: Case;
  stages: string[];
  choices: Record<string, string[]>;
  events: Event[];
  law?: { id: number };
};
const status = [
  "Menunggu pemeriksaan",
  "Perlu perbaikan",
  "Draf disetujui",
  "Siap diteruskan",
  "Dalam proses",
  "Selesai",
  "Tidak dilanjutkan",
];
function Subject({ list, s }: { list: List; s: Session }) {
  const biro = s.user?.role === "biro";
  const [kind, setKind] = useState("Perangkat daerah");
  const [choice, pick] = useState(biro ? "" : String(s.user?.profile_id || ""));
  const targets = list.targets.filter((t) => t.kind === kind);
  return (
    <>
      <p>
        {biro
          ? "Register internal Biro · hanya terlihat oleh Biro"
          : "OPD pengaju · " + s.user?.org}
      </p>
      <label className="field">
        Jenis usulan
        <select
          name="kind"
          value={kind}
          onChange={(e) => {
            setKind(e.target.value);
            pick("");
          }}
        >
          {Object.keys(list.flows).map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
      </label>
      <label className="field">
        Objek penataan
        <select
          name="profile_id"
          value={choice}
          onChange={(e) => pick(e.target.value)}
        >
          <option value="">Unit baru atau belum terdaftar</option>
          {targets.map((t) => (
            <option key={t.id} value={t.id}>
              {t.title}
            </option>
          ))}
        </select>
      </label>
      {!choice && (
        <Field name="subject_name" label="Nama objek yang diusulkan" />
      )}
    </>
  );
}

export function Tracking({
  s,
  focus,
  archive,
}: {
  s: Session;
  focus: number;
  archive: (id: number) => void;
}) {
  const [selected, select] = useState(focus),
    [q, query] = useState(""),
    [filter, set] = useState(""),
    [version, bump] = useState(0),
    [newCase, open] = useState(false);
  const { value: list, error } = useData<List>("penataan?v=" + version);
  const biro = s.user?.role === "biro";
  if (!list) return <p>{error || "Memuat…"}</p>;
  const rows = list.rows.filter(
    (c) =>
      (!filter || filter === c.status) &&
      matches(q, c.org, c.title, code(c), c.kind, c.subject_name || ""),
  );
  const current = rows.find((c) => c.id === selected) || rows[0];
  function refresh(id: number) {
    open(false);
    select(id);
    set("");
    query("");
    bump(version + 1);
  }
  const title = biro ? "Catat usulan" : "Buat pengajuan";
  return (
    <>
      <Head title="Penataan kelembagaan">
        <button className="btn primary" onClick={() => open(true)}>
          <Plus size={17} />
          {title}
        </button>
      </Head>
      <div className="casegrid trackGrid">
        <div className="card list">
          <div className="inboxTitle">
            <h2>Daftar pengajuan</h2>
            <span>{list.rows.length}</span>
          </div>
          <div className="filter">
            <div className="search">
              <input
                aria-label="Cari pengajuan"
                placeholder="Cari kode, judul, instansi, jenis atau objek"
                value={q}
                onChange={(e) => query(e.target.value)}
              />
            </div>
            <label className="field">
              Status
              <select value={filter} onChange={(e) => set(e.target.value)}>
                <option value="">Semua status</option>
                {(biro ? status : [...status.slice(0, 3), status[6]]).map(
                  (x) => (
                    <option key={x}>{x}</option>
                  ),
                )}
              </select>
            </label>
          </div>
          <div className="caseCount">
            {rows.length} dari {list.rows.length} pengajuan
          </div>
          {!rows.length && (
            <p className="muted">Tidak ada pengajuan yang cocok.</p>
          )}
          {rows.map((c) => (
            <button
              key={c.id}
              className={"case " + (c.id === current.id ? "sel" : "")}
              aria-current={current.id === c.id ? "true" : undefined}
              onClick={() => {
                select(c.id);
                if (innerWidth <= 1050)
                  document
                    .getElementById("caseDetail")
                    ?.scrollIntoView({ block: "start" });
              }}
            >
              <span className="row between">
                <b>{code(c)}</b>
                <Badge s={c.status} />
              </span>
              <strong>{c.title}</strong>
              <span className="small muted">
                {c.org}
                {c.internal ? " · Internal Biro" : ""}
              </span>
            </button>
          ))}
        </div>
        <div className="card trackDetail" id="caseDetail">
          {current ? (
            <CaseDetail
              key={current.id}
              id={current.id}
              s={s}
              refresh={refresh}
              archive={archive}
            />
          ) : (
            <div className="emptyState">
              <b>
                {q || filter
                  ? "Tidak ada pengajuan yang cocok"
                  : "Belum ada pengajuan"}
              </b>
              <p>
                {q || filter
                  ? "Coba hapus filter status atau ubah kata kunci."
                  : "Siapkan draf PDF dan ringkasan usulan untuk memulai."}
              </p>
              {q || filter ? (
                <button
                  className="btn"
                  onClick={() => {
                    query("");
                    set("");
                  }}
                >
                  Hapus filter
                </button>
              ) : (
                <button className="btn primary" onClick={() => open(true)}>
                  {title}
                </button>
              )}
            </div>
          )}
        </div>
      </div>
      {newCase && (
        <Modal title={title} close={() => open(false)}>
          <Form
            url="penataan"
            csrf={s.csrf}
            submit={biro ? "Simpan usulan" : "Kirim pengajuan"}
            done={refresh}
          >
            <Subject list={list} s={s} />
            <Field label="Judul usulan" name="title" />
            <Field type="textarea" label="Ringkasan" name="summary" />
            <Field type="file" label="Draf usulan (PDF)" name="pdf" />
            <Field
              type="file"
              label="Lampiran tambahan (opsional, PDF)"
              name="extra"
              required={false}
            />
          </Form>
        </Modal>
      )}
    </>
  );
}
function CaseDetail({
  id,
  s,
  refresh,
  archive,
}: {
  id: number;
  s: Session;
  refresh: (id: number) => void;
  archive: (id: number) => void;
}) {
  const [complete, finish] = useState(false),
    [action, act] = useState(""),
    [route, setRoute] = useState("");
  const { value: d, error } = useData<Detail>("penataan/" + id);
  if (!d) return <p>{error || "Memuat…"}</p>;
  const { c, stages, events, law, choices } = d;
  const biro = s.user?.role === "biro",
    i = status.indexOf(c.status);
  const versions = events.filter((e) =>
    ["Draf awal", "Kirim revisi"].includes(e.action),
  );
  const note =
    i === 0
      ? undefined
      : events.find(
          (e) => e.action === (i === 1 ? "Minta perbaikan" : "Setujui draf"),
        );
  const fmt = (day: string) =>
    new Date(day + "T00:00:00").toLocaleDateString("id-ID", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  const next = stages[c.step];
  const last = events[0];
  const steps = [
    "Draf masuk",
    i === 1 ? "Perbaikan" : "Pemeriksaan",
    "Disetujui",
    ...(biro ? ["Dicetak", "Proses lanjutan", "Selesai"] : []),
  ];
  const active = i < 2 ? 1 : i === 2 ? 2 : i === 3 ? 3 : i === 4 ? 4 : 5;
  const hint =
    i === 6
      ? "Usulan tidak dilanjutkan"
      : i === 1 && c.internal
        ? "Perbaiki draf internal"
        : i === 0
          ? biro
            ? "Periksa draf versi " + versions.length
            : "Menunggu pemeriksaan Biro"
          : i === 1
            ? biro
              ? "Menunggu revisi OPD"
              : "Perbaiki draf sesuai catatan Biro"
            : i === 2
              ? biro
                ? "Cetak draf final dan catat pencetakan"
                : "Draf final telah disetujui"
              : i === 5
                ? "Seluruh tahap selesai"
                : "Tahap " +
                  (c.step + 1) +
                  " dari " +
                  stages.length +
                  " · " +
                  next;
  const actions = biro
    ? [
        ["Minta perbaikan", "Setujui draf"],
        c.internal ? ["Kirim versi perbaikan"] : [],
        ["Catat pencetakan"],
        ["Catat perkembangan"],
        ["Catat perkembangan"],
        [],
        [],
      ][i]
    : i === 1
      ? ["Kirim versi perbaikan"]
      : [];
  const stop = action === "Tidak dilanjutkan";
  const stage = action === "Catat perkembangan",
    print = action === "Catat pencetakan",
    rev = action === "Kirim versi perbaikan";
  const submit = stage
    ? complete
      ? "Selesaikan tahap"
      : "Simpan catatan"
    : action === "Minta perbaikan"
      ? "Kirim catatan"
      : action;
  return (
    <>
      <div className="row between">
        <span className="eyebrow">
          {code(c)} · {c.kind}
        </span>
        <Badge s={c.status} />
      </div>
      <h2>{c.title}</h2>
      <button
        className="archiveJump"
        onClick={() =>
          document
            .getElementById("caseArchive")
            ?.scrollIntoView({ block: "start" })
        }
      >
        <History size={15} />
        Versi dan riwayat
      </button>
      <div className="caseMeta">
        {c.org}
        <span>
          <CalendarDays size={14} />
          {c.internal ? "Dicatat" : "Diajukan"} {fmt(c.created)}
        </span>
      </div>
      <div className="subjectSummary">
        <strong>Objek penataan</strong> {c.subject_name || c.title}
        {biro && (
          <small>
            Dicatat oleh {c.created_by || "Biro"} ·{" "}
            {c.internal ? "Register internal" : "Pengajuan OPD"}
          </small>
        )}
      </div>
      {biro && d.linked && <p>Profil tertaut · {d.linked}</p>}
      {biro && i === 5 && c.kind === "UPTD" && !c.profile_id && d.links && (
        d.links.length ? (
          <details className="card">
            <summary>Tautkan profil UPTD</summary>
            <Form url={"penataan/" + id} csrf={s.csrf} done={refresh} submit="Tautkan UPTD">
              <input type="hidden" name="action" value="Tautkan UPTD" />
              <input type="hidden" name="rev" value={c.rev} />
              <label className="field">Profil resmi dan OPD induk
                <select required name="profile_id" defaultValue="">
                  <option value="">Pilih profil UPTD</option>
                  {d.links.map(x => <option key={x.id} value={x.id}>{x.title} · {x.parent}</option>)}
                </select>
              </label>
              <small>Periksa nama dan induk sebelum menyimpan. Nama usulan awal tetap tersimpan. Tautan hanya dapat dibuat sekali.</small>
            </Form>
          </details>
        ) : <p>Tambahkan profil UPTD dan OPD induknya melalui Data kelembagaan sebelum menautkan.</p>
      )}
      <p className="summaryText">{c.summary}</p>
      {i !== 6 && (
        <ol className="journey" aria-label="Status pengajuan">
          {steps.map((name, j) => {
            const done = j < active || (j === active && ![0, 1, 4].includes(i));
            return (
              <li
                key={name}
                data-state={
                  done
                    ? "done"
                    : j === active
                      ? i === 1
                        ? "fix"
                        : "current"
                      : "later"
                }
                aria-current={j === active ? "step" : undefined}
              >
                <span>
                  {done ? (
                    <Check size={15} />
                  ) : j === active ? (
                    <Clock3 size={16} />
                  ) : (
                    j + 1
                  )}
                </span>
                {name}
              </li>
            );
          })}
        </ol>
      )}
      <div className={"actionBox" + (i === 1 ? " warn" : "")}>
        <b>{hint}</b>
        {i === 6 && <p>{last.note}</p>}
        {i === 1 && note?.note && <p>{note.note}</p>}
        {i === 0 && versions[0]?.note && (
          <p>Catatan revisi · {versions[0].note}</p>
        )}
        {biro && i >= 3 && i < 5 && (
          <p>
            {c.step === stages.length - 1
              ? "Lampirkan PDF hasil akhir untuk menyelesaikan pengajuan."
              : "Simpan catatan selama proses berjalan. Tandai selesai untuk membuka tahap berikutnya."}
          </p>
        )}
        {i === 5 && (
          <p>
            {fmt(last.day)} · {last.action}
          </p>
        )}
        <div className="row">
          {biro && i === 0 && versions[0]?.pdf && (
            <Pdf id={versions[0].pdf} label="Periksa draf" />
          )}
          {biro && i === 0 && versions[0]?.extra && (
            <Pdf id={versions[0].extra} label="Lampiran" />
          )}
          {actions.map((a) => (
            <button
              key={a}
              className={"btn " + (a === "Minta perbaikan" ? "red" : "primary")}
              onClick={() => {
                finish(false);
                setRoute(Object.keys(choices)[0] || "");
                act(a);
              }}
            >
              {a}
            </button>
          ))}
          {biro && i < 5 && (
            <button
              className="btn red"
              onClick={() => act("Tidak dilanjutkan")}
            >
              Tidak dilanjutkan
            </button>
          )}
          {c.approved && (
            <Pdf id={c.approved} label="Buka dan cetak draf final" />
          )}
          {c.approved && (
            <a
              className="btn"
              href={"/pdf/" + c.approved}
              download={"Final-" + code(c) + ".pdf"}
            >
              Unduh final
            </a>
          )}
          {c.result && <Pdf id={c.result} label="Buka dokumen hasil" />}
          {biro && c.result && c.flow !== "Persetujuan Mendagri" && (
            <button
              className="btn primary"
              onClick={() => (law ? archive(law.id) : act("archive"))}
            >
              {law ? "Lihat di Perda/Pergub" : "Arsipkan ke Perda/Pergub"}
            </button>
          )}
        </div>
      </div>
      {biro && stages.length > 0 && (
        <section className="routePanel">
          <div className="row between">
            <h3>
              <Route size={19} />
              Perjalanan dokumen
            </h3>
            <b>
              {c.step} / {stages.length} tahap selesai
            </b>
          </div>
          <p className="muted small">{c.flow}</p>
          <Meter value={c.step} total={stages.length} />
          <ol className="routeSteps">
            {stages.map((name, j) => {
              const e = events.find((ev) => ev.action === name),
                done = j < c.step,
                pending = j === c.step && (i === 3 || i === 4);
              const [title, desc] = name.split(" · ");
              const notes = events.filter(
                (ev) =>
                  ev.action === "Proses · " + name && !(pending && ev === last),
              );
              const start = events.find(
                (ev) => ev.action === (j ? stages[j - 1] : "Catat pencetakan"),
              )?.day;
              const days = start
                ? Math.max(
                    0,
                    Math.round(
                      (Date.parse(e?.day || s.today) - Date.parse(start)) /
                        86400000,
                    ),
                  )
                : null;
              return (
                <li
                  key={name}
                  data-state={done ? "done" : pending ? "current" : "later"}
                  aria-current={pending ? "step" : undefined}
                >
                  <span className="num">
                    {done ? <Check size={17} /> : j + 1}
                  </span>
                  <div>
                    <div className="row between">
                      <b>{title}</b>
                      {done && e ? (
                        <time dateTime={e.day}>{fmt(e.day)}</time>
                      ) : pending ? (
                        <span className="nextTag">Sedang diproses</span>
                      ) : (
                        <small>Terkunci</small>
                      )}
                    </div>
                    {desc && <small>{desc}</small>}
                    {(done || pending) && days !== null && (
                      <small className="elapsed">
                        {days === 0
                          ? "Hari yang sama"
                          : days + " hari kalender"}
                      </small>
                    )}
                    {notes.length > 0 && (
                      <details className="stageLog">
                        <summary>Riwayat catatan</summary>
                        {notes.map((ev) => (
                          <div key={ev.id}>
                            <b>{fmt(ev.day)}</b> {ev.note}
                            {ev.pdf && (
                              <Pdf id={ev.pdf} label="Bukti catatan" />
                            )}
                          </div>
                        ))}
                      </details>
                    )}
                    {pending && last.action === "Proses · " + name && (
                      <p>
                        {fmt(last.day)} · {last.note}
                      </p>
                    )}
                    {done && e?.note && <p>{e.note}</p>}
                    {done && e?.pdf && (
                      <Pdf
                        id={e.pdf}
                        label={
                          j === stages.length - 1
                            ? "Hasil akhir"
                            : "Bukti tahap"
                        }
                      />
                    )}
                  </div>
                </li>
              );
            })}
          </ol>
        </section>
      )}
      <div className="grid trackArchive" id="caseArchive">
        <div className="s6">
          <h3>
            <Layers size={17} />
            Versi dokumen
          </h3>
          {versions.map((v, j) => (
            <div className="item row" key={v.id}>
              <Pdf id={v.pdf!} label={"Draf versi " + (versions.length - j)} />
              <small>
                {v.sender} · {v.recorded ? v.recorded + " WIB" : fmt(v.day)}
              </small>
              {v.pdf === c.approved && <Badge s="Disetujui final" />}
              {v.extra && <Pdf id={v.extra} label="Lampiran" />}
            </div>
          ))}
        </div>
        <div className="s6">
          <h3>
            <History size={17} />
            Riwayat
          </h3>
          <details className="eventFold" open>
            <summary>{events.length} aktivitas tercatat</summary>
            <div className="history">
              {events.map((e) => (
                <div key={e.id} className="event">
                  <b>
                    {e.action === "Draf awal"
                      ? "Draf diajukan"
                      : e.action === "Kirim revisi"
                        ? "Revisi dikirim"
                        : e.action}
                  </b>
                  <div className="muted small">
                    {e.sender} · {fmt(e.day)}
                  </div>
                  {e.recorded && (
                    <div className="muted small">Dicatat {e.recorded} WIB</div>
                  )}
                  <p>{e.note}</p>
                  {e.pdf && !versions.includes(e) && (
                    <Pdf id={e.pdf} label="Buka bukti tahap" />
                  )}
                </div>
              ))}
            </div>
          </details>
        </div>
      </div>
      {action === "archive" ? (
        <Edit s={s} origin={c} law close={() => act("")} done={archive} />
      ) : (
        action && (
          <Modal title={action} close={() => act("")}>
            <Form
              url={"penataan/" + id}
              csrf={s.csrf}
              done={refresh}
              submit={submit}
            >
              <input type="hidden" name="rev" value={c.rev} />
              <input
                type="hidden"
                name="action"
                value={
                  rev
                    ? "Kirim revisi"
                    : stage
                      ? complete
                        ? "Simpan perkembangan"
                        : "Simpan catatan tahap"
                      : action
                }
              />
              {action === "Setujui draf" && (
                <>
                  <label className="checkEvidence">
                    <input
                      type="checkbox"
                      required
                      name="confirmed"
                      value="yes"
                    />
                    Saya sudah memeriksa dan menyetujui draf versi{" "}
                    {versions.length} sebagai versi final.
                  </label>
                  <label className="field">
                    Proses lanjutan
                    <select
                      name="flow"
                      required
                      value={route}
                      onChange={(e) => setRoute(e.target.value)}
                    >
                      {Object.keys(choices).map((k) => (
                        <option key={k}>{k}</option>
                      ))}
                    </select>
                  </label>
                  <div className="workHint">
                    <b>Setelah pencetakan</b>
                    <ol>
                      {choices[route]?.map((x) => (
                        <li key={x}>{x}</li>
                      ))}
                    </ol>
                  </div>
                </>
              )}
              {stage && (
                <div className="workHint">
                  <span className="eyebrow">
                    Tahap {c.step + 1} dari {stages.length}
                  </span>
                  <br />
                  <b>{next}</b>
                  <input type="hidden" name="stage" value={next} />
                  <label className="checkEvidence">
                    <input
                      type="checkbox"
                      checked={complete}
                      onChange={(e) => finish(e.target.checked)}
                    />
                    Tahap ini sudah selesai
                  </label>
                  <small role="status">
                    {!complete
                      ? "Catatan disimpan tanpa berpindah tahap."
                      : stages[c.step + 1]
                        ? "Sesudah disimpan, lanjut ke " +
                          stages[c.step + 1] +
                          "."
                        : "Lampirkan PDF hasil akhir untuk menutup pengajuan."}
                  </small>
                </div>
              )}
              {stop && (
                <label className="checkEvidence">
                  <input
                    type="checkbox"
                    required
                    name="confirmed"
                    value="yes"
                  />
                  Hentikan usulan ini. Riwayat tetap tersimpan dan tahap
                  berikutnya tidak bisa dibuka.
                </label>
              )}
              {rev && (
                <div className="workHint warn">
                  <b>Catatan perbaikan</b>
                  <p>{note?.note}</p>Unggah draf versi {versions.length + 1}.
                  Versi sebelumnya tetap tersimpan.
                </div>
              )}
              {(print || stage) && (
                <label className="field">
                  {print ? "Tanggal pencetakan" : "Tanggal tahap"}
                  <input
                    type="date"
                    required
                    name="day"
                    defaultValue={s.today}
                    min={last.day}
                    max={s.today}
                  />
                  <small className="muted">
                    Pilih tanggal antara {fmt(last.day)} dan {fmt(s.today)}.
                  </small>
                </label>
              )}
              {!print && (
                <Field
                  name="note"
                  label={
                    stop
                      ? "Alasan penghentian"
                      : stage
                        ? "Catatan tahap"
                        : action === "Minta perbaikan"
                          ? "Catatan perbaikan"
                          : "Catatan (opsional)"
                  }
                  type="textarea"
                  required={stop || stage || action === "Minta perbaikan"}
                />
              )}
              {(stage || rev) && (
                <Field
                  key={
                    stage && complete && c.step + 1 === stages.length
                      ? "result"
                      : "evidence"
                  }
                  name="pdf"
                  type="file"
                  label={
                    rev
                      ? "Draf revisi (PDF)"
                      : complete && c.step + 1 === stages.length
                        ? "Dokumen hasil akhir (PDF)"
                        : "Bukti tahap (opsional, PDF)"
                  }
                  required={rev || (complete && c.step + 1 === stages.length)}
                />
              )}
            </Form>
          </Modal>
        )
      )}
    </>
  );
}
