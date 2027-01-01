import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  MessagesSquare,
  PanelLeft,
  CircleCheck,
  ArrowUpRight,
  ChevronRight,
  Files,
  Clock3,
  MessageSquareWarning,
  CalendarDays,
  Inbox,
  LogIn,
  LogOut,
  House,
  LayoutDashboard,
  RefreshCw,
  ArrowLeftRight,
  ClipboardList,
  Landmark,
  Scale,
  Search,
} from "lucide-react";
import {
  Form,
  Field,
  Modal,
  Badge,
  api,
  useData,
  type List,
  type RecordItem,
  type Queue,
  type Session,
} from "./ui";
import { Accounts, PasswordForm } from "./Accounts";
import { Catalog } from "./Catalog";
import { Tracking } from "./Tracking";
import { Evaluation } from "./Evaluation";
import "./tailwind.css";
import "./mockup.css";
import "./extra.css";
import "./finish.css";
import "@fontsource-variable/plus-jakarta-sans";
import "./portal.css";
import { code } from "./ui";
import { Quick } from "./Experience";
import { MotionConfig, motion } from "motion/react";
import "./experience.css";
import "./redesign.css";
import "./iteration.css";

import { canLeave, Notifications } from "./ui";
const menu = [
  ["home", "Beranda", House],
  ["tracking", "Penataan kelembagaan", ArrowLeftRight],
  ["eval", "Evaluasi kematangan", ClipboardList],
  ["profiles", "Data kelembagaan", Landmark],
  ["laws", "Perda & Pergub", Scale],
  ["search", "Chatbot & pencarian", Search],
] as const;
type Page = (typeof menu)[number][0];
const dataMenu = menu.slice(3);
const bureauMenu = [
  ["home", "Dashboard", LayoutDashboard],
  menu[3],
  menu[1],
  ["eval", "Evaluasi kelembagaan", ClipboardList],
] as const;
type Go = (page: Page, id?: number, owner?: string) => void;
function DataSummary({ go }: { go: Go }) {
  const profiles = useData<RecordItem[]>("profiles"),
    laws = useData<RecordItem[]>("arsip");
  const groups = [
    [
      "profiles",
      "Daftar instansi",
      Landmark,
      profiles,
      "Perangkat daerah",
      "UPTD",
    ],
    ["laws", "Perda & Pergub", Scale, laws, "Perda", "Pergub"],
  ] as const;
  return (
    <section
      className="sheet bureauOverview"
      aria-label="Ringkasan data kelembagaan"
    >
      <div className="sheetTop">
        <h2>Data kelembagaan</h2>
      </div>
      {groups.map(([key, label, Icon, { value, error }, first, second]) => {
        const published =
          value?.filter((x) => Number(x.public) === 1).length ?? 0;
        return (
          <button key={key} onClick={() => go(key)}>
            <Icon size={19} />
            <span>
              <strong>{label}</strong>
              {value ? (
                <>
                  <small>
                    {value.filter((x) => x.kind === first).length}{" "}
                    {first === "Perangkat daerah" ? "OPD" : first} ·{" "}
                    {value.filter((x) => x.kind === second).length} {second}
                  </small>
                  <small>
                    {published} terbit · {value.length - published}{" "}
                    {key === "laws" ? "draf" : "internal"}
                  </small>
                </>
              ) : (
                <small role="status">{error || "Memuat…"}</small>
              )}
            </span>
            <b>{value?.length ?? "—"}</b>
            <ChevronRight size={16} />
          </button>
        );
      })}
    </section>
  );
}
function Home({ s, go, reload }: { s: Session; go: Go; reload: () => void }) {
  const { value, error } = useData<List>("penataan"),
    queue = useData<Queue[]>("evaluasi");
  const [filter, select] = useState(-1);
  if (!value)
    return (
      <p role="status">
        {error || "Memuat…"}{" "}
        {error && (
          <button className="btn" onClick={reload}>
            Coba lagi
          </button>
        )}
      </p>
    );
  const biro = s.user?.role === "biro";
  const year = s.today.slice(0, 4);
  const items = queue.value || [];
  const verified = items.filter((x) => x.status === "Terverifikasi").length;
  const pending = items.filter((x) => x.status === "Menunggu verifikasi");
  const active = value.rows.filter(
    (c) =>
      ![
        "Selesai",
        "Tidak dilanjutkan",
        ...(biro ? [] : ["Draf disetujui"]),
      ].includes(c.status),
  );
  const stats = [
    { title: "Pengajuan aktif", rows: active, Icon: Files },
    {
      title: "Menunggu pemeriksaan",
      rows: active.filter((x) => x.status === "Menunggu pemeriksaan"),
      Icon: Clock3,
    },
    {
      title: "Perlu perbaikan",
      rows: active.filter((x) => x.status === "Perlu perbaikan"),
      Icon: MessageSquareWarning,
    },
    {
      title: biro ? "Selesai" : "Draf disetujui",
      rows: value.rows.filter((x) =>
        biro
          ? x.status === "Selesai"
          : ["Selesai", "Draf disetujui"].includes(x.status),
      ),
      Icon: CircleCheck,
    },
  ];
  const visible = stats[filter]?.rows || value.rows.slice(0, 6);
  const next = biro
    ? active.find(
        (x) =>
          x.status === "Menunggu pemeriksaan" ||
          (x.internal && x.status === "Perlu perbaikan"),
      )
    : stats[2].rows[0];
  return (
    <>
      <header className="deskHead">
        <div>
          <span className="deskDate">
            <CalendarDays size={15} />
            {new Date(s.today + "T12:00:00").toLocaleDateString("id-ID", {
              weekday: "long",
              day: "numeric",
              month: "long",
              year: "numeric",
            })}
          </span>
          <h1>{biro ? "Dashboard Biro Organisasi" : s.user?.org}</h1>
        </div>
        <div className="row">
          {biro && (
            <button className="btn" onClick={reload}>
              <RefreshCw size={15} /> Perbarui data
            </button>
          )}
          <button
            className="btn primary"
            onClick={() =>
              next
                ? go("tracking", next.id)
                : go("eval", 0, biro ? pending[0]?.owner : undefined)
            }
          >
            {next
              ? next.status === "Perlu perbaikan"
                ? "Tinjau perbaikan"
                : "Periksa pengajuan"
              : "Tinjau evaluasi"}
            <ArrowUpRight size={16} />
          </button>
        </div>
      </header>
      <section className="deskStats" aria-label="Ringkasan pengajuan">
        {stats.map(({ title, rows, Icon }, i) => (
          <button
            key={title}
            className="statCard"
            aria-pressed={filter === i}
            onClick={() => select(i === filter ? -1 : i)}
          >
            <span>
              <Icon size={17} />
              {title}
            </span>
            <b>{rows.length}</b>
          </button>
        ))}
      </section>
      <div className="deskColumns">
        <div className="deskRight">
          <section className="sheet">
            <div className="sheetTop">
              <h2>{stats[filter]?.title || "Pengajuan terbaru"}</h2>
              {filter >= 0 ? (
                <button className="quiet" onClick={() => select(-1)}>
                  Hapus filter
                </button>
              ) : (
                <button className="quiet" onClick={() => go("tracking")}>
                  Lihat semua <ChevronRight size={16} />
                </button>
              )}
            </div>
            {visible.length ? (
              <>
                <div className="recordLine recordHead">
                  <span>Usulan</span>
                  <span>Status</span>
                  <span />
                </div>
                {visible.map((c) => (
                  <button
                    key={c.id}
                    className="recordLine"
                    onClick={() => go("tracking", c.id)}
                  >
                    <span>
                      <b>{c.title}</b>
                      <small>
                        {code(c)}
                        {biro ? "  ·  " + c.org : ""}
                      </small>
                    </span>
                    <Badge s={c.status} />
                    <ChevronRight size={17} />
                  </button>
                ))}
              </>
            ) : (
              <div className="blank">
                <Inbox size={31} />
                <h3>
                  {filter < 0
                    ? "Belum ada pengajuan"
                    : "Tidak ada pengajuan dengan status ini"}
                </h3>
                <button className="btn" onClick={() => go("tracking")}>
                  Buka penataan <ChevronRight size={15} />
                </button>
              </div>
            )}
          </section>
          {biro && <DataSummary go={go} />}
        </div>
        <div className="deskRight">
          <section className="sheet">
            <div className="sheetTop">
              <h2>Evaluasi kematangan</h2>
              <span>{year}</span>
            </div>
            {!queue.value ? (
              <p role="status">{queue.error || "Memuat…"}</p>
            ) : biro ? (
              <>
                {!items.length ? (
                  <p className="bureauEmpty">
                    Belum ada penilaian yang dikirim pada {year}.
                  </p>
                ) : (
                  <div className="donutWrap">
                    <div
                      className="donut"
                      style={{
                        background:
                          "conic-gradient(#007860 " +
                          (100 * verified) / (items.length || 1) +
                          "%, #e6eceb 0)",
                      }}
                    >
                      <b>
                        {verified}/{items.length}
                      </b>
                    </div>
                    <div>
                      <strong>Terverifikasi dari yang masuk</strong>
                      <small>{pending.length} menunggu verifikasi</small>
                      <small>
                        {
                          items.filter((v) => v.status === "Perlu perbaikan")
                            .length
                        }{" "}
                        perlu perbaikan
                      </small>
                    </div>
                  </div>
                )}
                {pending.slice(0, 3).map((v) => (
                  <button
                    className="pendingOrg"
                    key={v.owner}
                    onClick={() => go("eval", 0, v.owner)}
                  >
                    <span className="bureauPending">
                      {v.org}
                      {v.progress && (
                        <small>
                          {v.progress.accepted} sesuai · {v.progress.flagged}{" "}
                          perlu perbaikan ·{" "}
                          {v.progress.total -
                            v.progress.accepted -
                            v.progress.flagged}{" "}
                          belum diperiksa
                        </small>
                      )}
                    </span>
                    <ChevronRight size={16} />
                  </button>
                ))}
              </>
            ) : (
              <div className="ownStatus">
                <ClipboardList size={24} />
                Penilaian mandiri <Badge s={items[0]?.status || "Draf"} />
              </div>
            )}
            <button className="sheetLink" onClick={() => go("eval")}>
              Buka evaluasi <ArrowUpRight size={16} />
            </button>
          </section>
          {!biro && (
            <section className="sheet shortcuts">
              <h2>Akses langsung</h2>
              {menu
                .filter(([k]) => ["tracking", "eval"].includes(k))
                .map(([key, label, Icon]) => (
                  <button key={key} onClick={() => go(key)}>
                    <Icon size={17} />
                    {label}
                    <ChevronRight size={16} />
                  </button>
                ))}
            </section>
          )}
        </div>
      </div>
    </>
  );
}
function Shell({ s }: { s: Session }) {
  const [dashboardRevision, reloadDashboard] = useState(0);
  const [compact, collapse] = useState(false);
  const user = s.user,
    internal = !!user,
    biro = user?.role === "biro";
  const dataOpen = (key: Page) => dataMenu.some(([id]) => id === key);
  const startPage = (): Page =>
    menu.find(
      ([k], i) =>
        "#" + k === location.hash && (i < 3 ? internal : !internal || biro),
    )?.[0] ?? (internal ? "home" : "profiles");
  const [page, setPage] = useState<Page>(startPage),
    [focus, setFocus] = useState(0),
    [login, open] = useState(false),
    [error, set] = useState("");
  const [revision, refresh] = useState(0);
  const [showAccounts, setAccounts] = useState(false);
  const [target, setTarget] = useState("");
  const go: Go = (p, id = 0, owner = "") => {
    if ((p === page && !id) || !canLeave()) return;
    setTarget(owner);
    if (p === page) {
      refresh((v) => v + 1);
      setFocus(id);
      window.scrollTo(0, 0);
      return;
    }
    setFocus(id);
    setPage(p);
    history.pushState(null, "", "#" + p);
    window.scrollTo(0, 0);
  };
  useEffect(() => {
    function back() {
      if (!canLeave()) {
        history.pushState(null, "", "#" + page);
        return;
      }
      setTarget("");
      setPage(startPage());
      setFocus(0);
    }
    window.addEventListener("popstate", back);
    return () => window.removeEventListener("popstate", back);
  }, [page]);
  async function logout() {
    if (!canLeave()) return;
    const f = new FormData();
    f.set("csrf", s.csrf);
    try {
      await api("keluar", f);
      location.reload();
    } catch (e) {
      set((e as Error).message);
    }
  }
  useEffect(() => {
    document.title =
      (biro && page === "home"
        ? "Dashboard"
        : menu.find(([k]) => page === k)?.[1] || "SITAKEL") +
      " · SITAKEL Sumatera Barat";
  }, [page, biro]);
  return (
    <>
      <div
        className={internal ? "internal workspace" : "public portal"}
        data-compact={compact}
      >
        <Notifications />
        <header className="top">
          <button
            className="brand"
            onClick={() => go(internal ? "home" : "profiles")}
            aria-label="Beranda SITAKEL"
          >
            <div className="logo">
              <svg
                viewBox="0 0 40 40"
                width="35"
                height="35"
                aria-hidden="true"
              >
                <path d="M2 8Q12 19 20 4Q28 19 38 8L33 21H7Z" fill="#ffcf79" />
                <path
                  d="M9 24h5v8H9zm9 0h4v8h-4zm8 0h5v8h-5zM6 34h28v2H6z"
                  fill="white"
                />
              </svg>
            </div>
            <div>
              <div className="word">SITAKEL</div>
              <div className="tiny muted">Sistem Tata Kelola Kelembagaan</div>
            </div>
          </button>
          {internal && (
            <div className="deskBar">
              <button
                title={compact ? "Perluas menu" : "Ringkas menu"}
                aria-expanded={!compact}
                aria-label="Ubah lebar menu"
                onClick={() => collapse(!compact)}
              >
                <PanelLeft size={19} />
              </button>
              <button onClick={() => go("home")} title="Beranda">
                {biro ? "Dashboard" : "Beranda"}
              </button>
              {page !== "home" && (
                <>
                  <ChevronRight size={14} />
                  <b>
                    {biro && dataOpen(page)
                      ? "Data kelembagaan"
                      : biro && page === "eval"
                        ? "Evaluasi kelembagaan"
                        : menu.find((m) => m[0] === page)?.[1]}
                  </b>
                </>
              )}
            </div>
          )}
          {!internal && (
            <nav aria-label="Informasi publik">
              {menu.slice(3).map(([key, label, Icon]) => {
                const Symbol = key === "search" ? MessagesSquare : Icon;
                return (
                  <button
                    key={key}
                    aria-current={page === key ? "page" : undefined}
                    onClick={() => go(key)}
                  >
                    <Symbol size={18} />
                    {key === "profiles"
                      ? "Direktori"
                      : key === "search"
                        ? "Tanya SITAKEL"
                        : label}
                  </button>
                );
              })}
            </nav>
          )}
          <div className="rolebox">
            <Quick
              s={s}
              nav={menu.filter((_, i) =>
                i < 3 ? internal : !internal || biro,
              )}
              pick={(k, id) => go(k as Page, id)}
            />
            {internal && (
              <span className="identity">
                <b>{biro ? "BO" : "OP"}</b>
                {biro ? "Biro Organisasi" : "Operator OPD"}
              </span>
            )}
            {internal && (
              <button
                className="btn"
                onClick={() => {
                  if (canLeave()) setAccounts(true);
                }}
              >
                Akun
              </button>
            )}
            <button
              className={internal ? "btn" : "btn primary"}
              onClick={() => (internal ? logout() : open(true))}
            >
              {internal ? <LogOut size={16} /> : <LogIn size={16} />}{" "}
              {internal ? "Keluar" : "Masuk"}
            </button>
          </div>
        </header>
        <div className="shell">
          {internal && (
            <aside aria-label="Menu utama" data-bureau={biro}>
              <div className="orgInfo">
                <Landmark size={20} />
                <span>
                  <strong>{user.org}</strong>
                  <small>Sumatera Barat</small>
                </span>
              </div>
              <div className="group">Ruang kerja</div>
              {(biro ? bureauMenu : menu.slice(0, 3)).map(
                ([key, label, Icon]) => {
                  const active =
                    page === key || (key === "profiles" && dataOpen(page));
                  return (
                    <div key={key}>
                      <button
                        aria-current={active ? "page" : undefined}
                        title={label}
                        aria-label={label}
                        className={"nav " + (active ? "on" : "")}
                        onClick={() => go(key)}
                      >
                        <Icon className="ic" size={17} />
                        <span className="longLabel">{label}</span>
                        <span className="shortLabel">
                          {
                            {
                              home: biro ? "Dashboard" : "Beranda",
                              profiles: "Data",
                              tracking: "Penataan",
                              eval: "Evaluasi",
                              laws: "Arsip",
                              search: "Cari",
                            }[key]
                          }
                        </span>
                      </button>
                    </div>
                  );
                },
              )}
            </aside>
          )}
          <motion.main
            key={page + revision}
            initial={{ opacity: 0.75, y: 5 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.22 }}
            className={"main screen-" + page}
          >
            {error && <p role="alert">{error}</p>}
            {biro && dataOpen(page) && (
              <nav className="bureauData" aria-label="Data kelembagaan">
                {dataMenu.map(([id, , Icon], i) => (
                  <button
                    key={id}
                    aria-current={id === page ? "page" : undefined}
                    onClick={() => go(id)}
                  >
                    <Icon size={16} />
                    {["Daftar instansi", "Perda & Pergub", "Tanya SITAKEL"][i]}
                  </button>
                ))}
              </nav>
            )}
            {page === "home" ? (
              <Home
                key={dashboardRevision}
                s={s}
                go={go}
                reload={() => reloadDashboard((n) => n + 1)}
              />
            ) : page === "tracking" ? (
              <Tracking s={s} focus={focus} archive={(id) => go("laws", id)} />
            ) : page === "eval" ? (
              <Evaluation s={s} initialOwner={target} />
            ) : (
              <Catalog key={page} s={s} page={page} focus={focus} />
            )}
          </motion.main>
        </div>
        {!internal && (
          <footer>
            <b>SITAKEL</b>
            <span>
              Biro Organisasi · Sekretariat Daerah Provinsi Sumatera Barat
            </span>
          </footer>
        )}
      </div>
      {showAccounts && <Accounts s={s} close={() => setAccounts(false)} />}
      {login && (
        <Modal title="Masuk SITAKEL" close={() => open(false)}>
          <div className="loginScene">
            <Landmark size={28} />
            <strong>Ruang kerja kelembagaan</strong>
          </div>
          <p className="muted">
            Gunakan akun Biro Organisasi atau operator perangkat daerah.
          </p>
          <Form
            url="masuk"
            csrf={s.csrf}
            submit="Masuk"
            done={() => {
              if (location.hash !== "#laws")
                history.replaceState(null, "", location.pathname);
              location.reload();
            }}
          >
            <Field name="login" label="Nama akun" />
            <Field name="password" type="password" label="Kata sandi" />
          </Form>
        </Modal>
      )}
    </>
  );
}
function App() {
  const { value, error } = useData<Session>("session");
  if (value?.user?.must_change)
    return (
      <main className="passwordScreen">
        <h1>Ganti sandi sementara</h1>
        <p>
          {value.user.login} · {value.user.org}
        </p>
        <PasswordForm s={value} />
        <button
          className="btn"
          onClick={async () => {
            const data = new FormData();
            data.set("csrf", value.csrf);
            await api("keluar", data);
            location.replace(location.pathname);
          }}
        >
          Keluar
        </button>
      </main>
    );
  return value ? (
    <Shell s={value} />
  ) : (
    <p className="p-6">{error || "Memuat SITAKEL…"}</p>
  );
}
createRoot(document.getElementById("root")!).render(
  <MotionConfig reducedMotion="user">
    <App />
  </MotionConfig>,
);
