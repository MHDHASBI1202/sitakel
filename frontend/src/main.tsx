import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  MessagesSquare,
  ChevronRight,
  Files,
  Clock3,
  MessageSquareWarning,
  CalendarDays,
  Inbox,
  LogIn,
  LogOut,
  House,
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
  type Queue,
  type Session,
} from "./ui";
import { Catalog } from "./Catalog";
import { Tracking } from "./Tracking";
import { Evaluation } from "./Evaluation";
import "./tailwind.css";
import "./mockup.css";
import "./extra.css";
import "./finish.css";
import "@fontsource-variable/plus-jakarta-sans";
import "./portal.css";
import { Landscape } from "./Landscape";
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
type Go = (page: Page, id?: number) => void;
function Home({ s, go }: { s: Session; go: Go }) {
  const { value, error } = useData<List>("penataan"),
    queue = useData<Queue[]>("evaluasi");
  if (!value) return <p>{error || "Memuat…"}</p>;
  const rows = value.rows;
  const cards = [
    [
      "Pengajuan aktif",
      rows.filter(
        (r) =>
          ![
            "Selesai",
            "Tidak dilanjutkan",
            ...(s.user?.role === "biro" ? [] : ["Draf disetujui"]),
          ].includes(r.status),
      ).length,
    ],
    ...["Menunggu pemeriksaan", "Perlu perbaikan"].map((t) => [
      t,
      rows.filter((r) => r.status === t).length,
    ]),
    ["Periode evaluasi", s.today.slice(0, 4)],
  ];
  return (
    <>
      <div className="hero">
        <Landscape />
        <small>Ruang kerja · {s.today.slice(0, 4)}</small>
        <h1>{s.user?.org}</h1>
        <p>
          {s.user?.role === "biro"
            ? "Pantau usulan perangkat daerah dan verifikasi penilaian yang masuk."
            : "Ajukan dokumen, ikuti perkembangannya, dan lengkapi evaluasi mandiri."}
        </p>
      </div>
      <div className="grid">
        {cards.map(([title, n], i) => {
          const Icon = [Files, Clock3, MessageSquareWarning, CalendarDays][i];
          return (
            <div key={title} className="card s3 statCard">
              <div className="kpi">
                <div>
                  <b>{n}</b>
                  <br />
                  <span>{title}</span>
                </div>
                <div className="metric">
                  <Icon size={21} />
                </div>
              </div>
            </div>
          );
        })}
        <div className="card s8">
          <div className="row between">
            <h2>Pengajuan terbaru</h2>
            <button className="btn" onClick={() => go("tracking")}>
              Lihat semua
            </button>
          </div>
          {rows.slice(0, 4).map((c) => (
            <div className="item row between" key={c.id}>
              <div>
                <b>{c.title}</b>
                <div className="small muted">{c.org}</div>
              </div>
              <Badge s={c.status} />
              <button className="btn" onClick={() => go("tracking", c.id)}>
                Detail
              </button>
            </div>
          ))}
          {!rows.length && (
            <div className="emptyState">
              <Inbox size={34} />
              <b>Belum ada pengajuan</b>
              <p>Pengajuan terbaru dan statusnya akan muncul di sini.</p>
              <button className="btn primary" onClick={() => go("tracking")}>
                Buka penataan
              </button>
            </div>
          )}
        </div>
        <div className="card s4 evaluationCard">
          <ClipboardList size={25} />
          <h2>Evaluasi kematangan</h2>
          <p>
            {queue.error || (
              <Badge
                s={
                  s.user?.role === "biro"
                    ? (queue.value?.filter(
                        (r) => r.status === "Menunggu verifikasi",
                      ).length || 0) + " Menunggu verifikasi"
                    : queue.value?.[0]?.status || "Draf"
                }
              />
            )}
          </p>
          <button className="btn" onClick={() => go("eval")}>
            Buka evaluasi <ChevronRight size={15} />
          </button>
        </div>
      </div>
    </>
  );
}
function Shell({ s }: { s: Session }) {
  const user = s.user,
    internal = !!user,
    biro = user?.role === "biro";
  const startPage = (): Page =>
    menu.find(
      ([k], i) =>
        "#" + k === location.hash && (i < 3 ? internal : !internal || biro),
    )?.[0] ?? (internal ? "home" : "profiles");
  const [page, setPage] = useState<Page>(startPage),
    [focus, setFocus] = useState(0),
    [login, open] = useState(false),
    [error, set] = useState("");
  const go: Go = (p, id = 0) => {
    if (p === page || !canLeave()) return;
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
      (menu.find(([k]) => page === k)?.[1] || "SITAKEL") +
      " · SITAKEL Sumatera Barat";
  }, [page]);
  return (
    <>
      <div className={internal ? "internal" : "public"}>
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
            {internal && (
              <span className="pill">
                {biro ? "Biro Organisasi" : "Operator OPD"}
              </span>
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
            <aside aria-label="Menu utama">
              {menu.map(
                ([key, label, Icon], i) =>
                  (i < 3 ? internal : !internal || biro) && (
                    <div key={key}>
                      {(i === 0 || i === 3) && (
                        <div className="group">
                          {i ? "Informasi" : "Ruang kerja"}
                        </div>
                      )}
                      <button
                        aria-current={page === key ? "page" : undefined}
                        title={label}
                        aria-label={label}
                        className={"nav " + (key === page ? "on" : "")}
                        onClick={() => go(key)}
                      >
                        <Icon className="ic" size={17} />
                        <span className="longLabel">{label}</span>
                        <span className="shortLabel">
                          {
                            [
                              "Beranda",
                              "Penataan",
                              "Evaluasi",
                              "Direktori",
                              "Perda & Pergub",
                              "Pencarian",
                            ][i]
                          }
                        </span>
                      </button>
                    </div>
                  ),
              )}
            </aside>
          )}
          <main className="main">
            <div className="crumb">
              {user?.org} <ChevronRight size={14} />{" "}
              {menu.find((m) => m[0] === page)?.[1]}
            </div>
            {error && <p role="alert">{error}</p>}
            {page === "home" ? (
              <Home s={s} go={go} />
            ) : page === "tracking" ? (
              <Tracking s={s} focus={focus} archive={(id) => go("laws", id)} />
            ) : page === "eval" ? (
              <Evaluation s={s} />
            ) : (
              <Catalog key={page} s={s} page={page} focus={focus} />
            )}
          </main>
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
      {login && (
        <Modal title="Masuk SITAKEL" close={() => open(false)}>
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
  return value ? (
    <Shell s={value} />
  ) : (
    <p className="p-6">{error || "Memuat SITAKEL…"}</p>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
