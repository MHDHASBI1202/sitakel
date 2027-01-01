import { Chat } from "./Chat";
import "./tanya.css";
import { Landscape } from "./Landscape";
import {
  Building2,
  FileText,
  FolderSearch,
  Search,
  X,
  List,
  LayoutGrid,
  ArrowUpRight,
  ChevronRight,
  MapPin,
  Landmark,
  Layers3,
  ArrowDownAZ,
  ArrowUpDown,
} from "lucide-react";
import { useEffect, useState, useRef } from "react";
import { api, notify } from "./ui";
import {
  type RecordItem,
  type Case,
  type Session,
  Field,
  Head,
  Modal,
  Form,
  Pdf,
  Badge,
  matches,
  useData,
} from "./ui";
function lawLabel(l: RecordItem) {
  return l.kind + " No. " + l.number + " Tahun " + l.year + " · " + l.title;
}

export function Edit({
  s,
  item,
  law,
  origin,
  parents = [],
  regulations,
  close,
  done,
}: {
  s: Session;
  item?: RecordItem;
  law: boolean;
  origin?: Case;
  parents?: RecordItem[];
  regulations?: RecordItem[];
  close: () => void;
  done: (id: number) => void;
}) {
  const [lawFilter, setLawFilter] = useState("");
  const [kind, setKind] = useState(
    item?.kind || (law ? "Perda" : "Perangkat daerah"),
  );
  return (
    <Modal
      title={
        origin
          ? "Arsipkan ke Perda/Pergub"
          : (item ? "Kelola " : "Tambah ") + (law ? "dokumen" : "profil")
      }
      close={close}
    >
      <Form
        url={law ? "arsip" : "profiles"}
        csrf={s.csrf}
        submit="Simpan"
        done={done}
      >
        {item && <input type="hidden" name="id" value={item.id} />}
        {origin && <input type="hidden" name="cid" value={origin.id} />}
        <label className="field">
          Jenis
          <select
            name="kind"
            value={kind}
            onChange={(e) => setKind(e.target.value)}
          >
            {(law ? ["Perda", "Pergub"] : ["Perangkat daerah", "UPTD"]).map(
              (k) => (
                <option key={k}>{k}</option>
              ),
            )}
          </select>
        </label>
        {law && (
          <div className="grid">
            <div className="s6">
              <Field name="number" label="Nomor" value={item?.number} />
            </div>
            <div className="s6">
              <Field
                type="number"
                name="year"
                label="Tahun"
                value={item?.year || s.today.slice(0, 4)}
              />
            </div>
          </div>
        )}
        <Field
          name="title"
          label={law ? "Judul" : "Nama perangkat daerah atau UPTD"}
          value={item?.title || origin?.title}
        />
        {law ? (
          origin || item?.cid ? (
            <Pdf id={origin?.result || item!.pdf!} label="Berkas hasil" />
          ) : (
            <Field
              type="file"
              name="pdf"
              label={item ? "Ganti PDF (opsional)" : "Berkas PDF"}
              required={!item}
            />
          )
        ) : (
          <>
            {kind === "UPTD" && (
              <label className="field">
                Perangkat daerah induk
                <select
                  required
                  name="parent_id"
                  defaultValue={item?.parent_id || ""}
                >
                  <option value="">Pilih perangkat daerah</option>
                  {parents
                    .filter((p) => p.id !== item?.id)
                    .map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.title}
                        {p.public ? "" : " · Draf"}
                      </option>
                    ))}
                </select>
                <small className="muted">
                  {parents.length
                    ? "Induk harus terbit sebelum UPTD dapat diterbitkan."
                    : "Tambahkan profil perangkat daerah terlebih dahulu."}
                </small>
              </label>
            )}
            <Field name="address" label="Alamat" value={item?.address} />
            <Field
              name="duties"
              type="textarea"
              label="Tugas dan fungsi"
              value={item?.duties}
              required={false}
            />
            {regulations?.length ? (
              <fieldset className="lawPicker">
                <legend>Dasar hukum dari arsip</legend>
                <input type="hidden" name="sync_laws" value="1" />
                <input
                  type="search"
                  aria-label="Cari dasar hukum"
                  placeholder="Cari nomor, tahun, atau judul"
                  value={lawFilter}
                  onChange={(e) => setLawFilter(e.target.value)}
                />
                <div>
                  {regulations.map((l) => {
                    const name = lawLabel(l);
                    return (
                      <label
                        key={l.id}
                        hidden={
                          !name
                            .toLowerCase()
                            .includes(lawFilter.trim().toLowerCase())
                        }
                      >
                        <input
                          type="checkbox"
                          name="law_ids"
                          value={l.id}
                          defaultChecked={item?.law_ids?.includes(l.id)}
                        />
                        <span>
                          {name}
                          {!l.public && <small> · Draf internal</small>}
                        </span>
                      </label>
                    );
                  })}
                  {!regulations.some((l) =>
                    lawLabel(l)
                      .toLowerCase()
                      .includes(lawFilter.trim().toLowerCase()),
                  ) && <small>Tidak ada regulasi yang cocok.</small>}
                </div>
                <small>
                  Pilih satu atau beberapa regulasi. Pengunjung hanya melihat
                  dokumen terbit.
                </small>
              </fieldset>
            ) : (
              <small>
                {regulations
                  ? "Belum ada regulasi di arsip."
                  : "Pilihan arsip belum tersedia. Tautan lama tetap disimpan."}
              </small>
            )}
            <Field
              name="basis"
              label={
                item
                  ? "Dasar tertulis (wajib saat ganti nama jika arsip belum dipilih)"
                  : "Dasar peraturan lainnya"
              }
              value={item?.basis}
              required={false}
            />
          </>
        )}
        <Field
          name="visibility"
          label="Publikasi"
          options={["", "Draf", "Terbit"]}
          value={item ? (item.public ? "Terbit" : "Draf") : ""}
        />
      </Form>
    </Modal>
  );
}
import { Preview, Branches } from "./Experience";
export function Catalog({
  s,
  page,
  focus,
}: {
  s: Session;
  page: string;
  focus: number;
}) {
  const [tiles, setTiles] = useState(!s.user && page === "profiles");
  const [year, setYear] = useState("");
  const [alpha, setAlpha] = useState(false);
  const results = useRef<HTMLDivElement>(null);
  const search = page === "search",
    law = page === "laws",
    manage = s.user?.role === "biro" && !search;
  const [q, setQ] = useState(""),
    [kind, setKind] = useState(""),
    [term, setTerm] = useState(""),
    [edit, setEdit] = useState<RecordItem | null>(),
    [view, setView] = useState<RecordItem>(),
    [saved, save] = useState(focus),
    [version, bump] = useState(0);
  const suffix = "?v=" + version + (search ? "&public=1" : "");
  const [found, setFound] = useState<RecordItem[]>([]),
    [problem, setProblem] = useState(""),
    [loading, setLoading] = useState(false);
  const detailRequest = useRef(0);
  const [relations, setRelations] = useState<RecordItem[]>([]);
  async function show(item?: RecordItem) {
    const serial = ++detailRequest.current;
    setView(undefined);
    if (!item) return;
    try {
      const current = await api<RecordItem[]>(
        manage ? "profiles" : "profiles?public=1",
      );
      if (serial !== detailRequest.current) return;
      const fresh = current.find((x) => x.id === item.id);
      if (!fresh) {
        setFound((old) => old.filter((x) => x.pdf || x.id !== item.id));
        bump((v) => v + 1);
        notify("Profil sudah tidak tersedia. Silakan ulangi pencarian.");
        return;
      }
      setRelations(current);
      setView(fresh);
    } catch (e) {
      if (serial === detailRequest.current) notify((e as Error).message);
    }
  }
  const sequence = useRef(0);
  const [hits, updateHits] = useState(0);
  const popular = useData<(RecordItem & { total: number })[]>(
    "popular?v=" + version + "&hits=" + hits,
  );
  async function ask() {
    const id = ++sequence.current;
    const f = new FormData();
    f.set("csrf", s.csrf);
    f.set("q", q.trim());
    setLoading(true);
    setProblem("");
    setTerm(q.trim());
    setFound([]);
    try {
      const data = await api<RecordItem[]>("search", f);
      if (sequence.current === id) setFound(data);
      refreshPopular();
    } catch (e) {
      if (sequence.current === id) setProblem((e as Error).message);
    } finally {
      if (sequence.current === id) setLoading(false);
    }
  }
  function refreshPopular() {
    if (!s.user) updateHits((n) => n + 1);
  }
  const laws = useData<RecordItem[]>("arsip" + suffix),
    profiles = useData<RecordItem[]>("profiles" + suffix);
  const items = search ? found : law ? laws.value : profiles.value;
  const scrolled = useRef(false);
  useEffect(() => {
    if (focus && items && !scrolled.current) {
      scrolled.current = true;
      results.current
        ?.querySelector<HTMLElement>(".bg-teal-50")
        ?.scrollIntoView({ block: "center" });
    }
  }, [items, focus]);
  const filter = search
    ? term.replace(
        /\b(cari|apa|tentang|yang|mengatur|di|dan|bagaimana|mana)\b/gi,
        " ",
      )
    : q;
  const rows = (items || [])
    .filter(
      (x) =>
        search ||
        ((!kind || x.kind === kind) &&
          (!year || String(x.year) === year) &&
          matches(
            filter,
            x.title,
            x.kind,
            x.number,
            x.year,
            x.parent,
            x.address,
            x.duties,
            x.basis,
          )),
    )
    .sort(
      (a, b) =>
        Number(b.id === saved) - Number(a.id === saved) ||
        (alpha ? a.title.localeCompare(b.title, "id") : 0),
    );
  const types = law ? ["Perda", "Pergub"] : ["Perangkat daerah", "UPTD"];
  const directorySearch = (
    <form
      className="directorySearch"
      role="search"
      onSubmit={(e) => {
        e.preventDefault();
        results.current?.focus({ preventScroll: true });
        results.current?.scrollIntoView({ block: "nearest" });
      }}
    >
      <Search size={20} />
      <input
        type="search"
        aria-label="Cari"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder={
          law
            ? "Judul, nomor, atau tahun peraturan"
            : "Cari perangkat daerah atau UPTD"
        }
      />
      {q && (
        <button
          aria-label="Hapus pencarian"
          type="button"
          onClick={() => setQ("")}
        >
          <X size={16} />
        </button>
      )}
      <button className="btn primary">Cari</button>
    </form>
  );
  return (
    <>
      {!s.user ? (
        <header
          className={"portalIntro " + (law || search ? "simpleIntro" : "")}
        >
          {!law && !search && (
            <div className="panorama">
              <Landscape />
            </div>
          )}
          <div className="portalCopy">
            <small>Provinsi Sumatera Barat</small>
            <h1>
              {search ? (
                "Asisten Kelembagaan"
              ) : law ? (
                "Perda & Pergub"
              ) : (
                <>
                  Direktori <em>Kelembagaan</em>
                </>
              )}
            </h1>
            <p>
              {search
                ? "Tanya lewat percakapan atau cari langsung di katalog publik."
                : law
                  ? "Temukan dan unduh produk hukum yang telah diterbitkan."
                  : "Temukan profil, tugas, dan alamat perangkat daerah serta UPTD di Sumatera Barat."}
            </p>
            {!search && directorySearch}
          </div>
        </header>
      ) : (
        <Head
          title={
            search
              ? "Pencarian informasi kelembagaan"
              : law
                ? "Perda & Pergub"
                : "Data kelembagaan"
          }
        >
          {manage && (
            <button className="btn primary" onClick={() => setEdit(null)}>
              {law ? "Tambah dokumen" : "Tambah profil"}
            </button>
          )}
        </Head>
      )}
      <div className={search ? "searchLayout" : ""}>
        {search && <Chat csrf={s.csrf} open={show} onSearch={refreshPopular} />}
        <div className="card catalog" tabIndex={-1} ref={results}>
          {!search && (
            <>
              <div className="catalogHead">
                <h2>{law ? "Daftar peraturan" : "Daftar instansi"}</h2>
                <span className="count" role="status">
                  {items ? rows.length : "…"}
                </span>
                <div className="catalogActions">
                  {law && (
                    <select
                      className="yearFilter"
                      value={year}
                      onChange={(e) => setYear(e.target.value)}
                      aria-label="Tahun peraturan"
                    >
                      <option value="">Semua tahun</option>
                      {Array.from(
                        new Set(items?.map((x) => x.year).filter(Boolean)),
                      )
                        .sort()
                        .reverse()
                        .map((y) => (
                          <option key={y} value={y}>
                            {y}
                          </option>
                        ))}
                    </select>
                  )}
                  <button
                    className="sortBtn"
                    aria-label="Urutkan A–Z"
                    aria-pressed={alpha}
                    onClick={() => setAlpha(!alpha)}
                    title="Urutkan berdasarkan nama"
                  >
                    {alpha ? (
                      <ArrowDownAZ size={17} />
                    ) : (
                      <ArrowUpDown size={16} />
                    )}{" "}
                    {alpha ? "A–Z" : "Urutkan A–Z"}
                  </button>
                  <div className="views">
                    {[List, LayoutGrid].map((Icon, i) => (
                      <button
                        key={i}
                        aria-label={i ? "Tampilan kartu" : "Tampilan daftar"}
                        aria-pressed={tiles === !!i}
                        onClick={() => setTiles(!!i)}
                      >
                        <Icon size={17} />
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              {s.user && directorySearch}

              <div className="types" aria-label="Filter jenis">
                {["", ...types].map((t, i) => {
                  const Icon = [
                    Layers3,
                    law ? FileText : Landmark,
                    law ? FileText : Building2,
                  ][i];
                  return (
                    <button
                      key={t}
                      onClick={() => setKind(t)}
                      aria-pressed={kind === t}
                    >
                      <Icon size={16} />
                      {t || "Semua"}
                      {items && (
                        <span>
                          {items.filter((x) => !t || x.kind === t).length}
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
              {!law && items && <Branches items={items} show={show} />}
            </>
          )}
          {search && <h2>Pencarian kata kunci</h2>}
          {search && (
            <form
              className="search"
              onSubmit={(e) => {
                e.preventDefault();
                if (q.trim()) void ask();
              }}
            >
              <input
                aria-label="Cari"
                required
                value={q}
                onChange={(e) => {
                  setQ(e.target.value);
                  if (search) {
                    sequence.current++;
                    setTerm("");
                    setLoading(false);
                    setProblem("");
                  }
                }}
                placeholder="Cari profil atau peraturan"
              />
              <button className="btn primary">
                <Search size={16} />
                Cari
              </button>
              {(q || kind || year) && (
                <button
                  className="btn"
                  type="button"
                  onClick={() => {
                    setQ("");
                    setTerm("");
                    sequence.current++;
                    setLoading(false);
                    setProblem("");
                    setKind("");
                    setYear("");
                  }}
                >
                  Reset
                </button>
              )}
            </form>
          )}
          {problem ||
            (loading ? "Mencari…" : "") ||
            laws.error ||
            profiles.error ||
            (!items ? (
              "Memuat…"
            ) : search && !term ? (
              <div className="emptyState">
                <FolderSearch size={36} />
                <b>Cari di seluruh katalog publik</b>
                <p>Masukkan kata kunci, misalnya Kehutanan atau Pergub 2026.</p>
              </div>
            ) : (
              <>
                {search && (
                  <p className="small muted">
                    {rows.length} hasil untuk “{term}”
                  </p>
                )}
                <div className={tiles ? "tileList" : "lineList"}>
                  {rows.map((x) => (
                    <div
                      key={x.kind + x.id}
                      className={
                        "item row between " +
                        (x.id === saved ? "bg-teal-50" : "")
                      }
                    >
                      <div>
                        {x.pdf && (
                          <small className="regLabel">
                            {x.kind} • {x.year}
                          </small>
                        )}
                        <span className="entryIcon" data-kind={x.kind}>
                          {x.pdf ? (
                            <FileText size={21} />
                          ) : x.kind === "UPTD" ? (
                            <Building2 size={21} />
                          ) : (
                            <Landmark size={21} />
                          )}
                        </span>
                        <b>
                          {x.pdf
                            ? x.kind +
                              " No. " +
                              x.number +
                              " Tahun " +
                              x.year +
                              " · "
                            : ""}
                          {x.title}
                        </b>
                        <div className="small muted">
                          {x.pdf ? (
                            x.cid ? (
                              "Arsip pengajuan #" + x.cid
                            ) : (
                              "Dokumen PDF"
                            )
                          ) : (
                            <>
                              <span className="entryKind">{x.kind}</span>
                              {x.parent && (
                                <span className="parentName">
                                  {" "}
                                  · {x.parent}{" "}
                                </span>
                              )}{" "}
                              <MapPin size={13} aria-hidden="true" />{" "}
                              {x.address}
                            </>
                          )}
                        </div>
                      </div>
                      <div className="row">
                        {manage && (
                          <>
                            <Badge s={x.public ? "Terbit" : "Draf"} />
                            <button className="btn" onClick={() => setEdit(x)}>
                              Kelola
                            </button>
                          </>
                        )}
                        {x.pdf ? (
                          <>
                            <Preview id={x.pdf} title={x.title} />
                            <a
                              className="btn link"
                              href={"/pdf/" + x.pdf}
                              target="_blank"
                              rel="noopener"
                            >
                              Lihat dokumen <ArrowUpRight size={16} />
                            </a>
                          </>
                        ) : (
                          <button className="btn" onClick={() => show(x)}>
                            Lihat profil <ChevronRight size={15} />
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
                {!rows.length && (
                  <div className="emptyState">
                    <div className="emptyArt">
                      <div />
                      <div />
                      {law ? <FileText size={36} /> : <Landmark size={36} />}
                      <Search size={25} />
                    </div>
                    <b>
                      {q || kind || year
                        ? "Tidak ada hasil yang cocok"
                        : law
                          ? "Belum ada peraturan"
                          : manage
                            ? "Belum ada profil"
                            : "Belum ada profil yang diterbitkan"}
                    </b>
                    <p>
                      {q || kind || year
                        ? "Coba kata kunci lain atau hapus filter."
                        : manage
                          ? "Gunakan tombol tambah di atas untuk membuat entri pertama."
                          : law
                            ? "Perda dan Pergub yang diterbitkan Biro Organisasi akan tampil di sini."
                            : "Profil perangkat daerah dan UPTD akan tampil di sini setelah diterbitkan."}
                    </p>
                    {(q || kind || year) && (
                      <button
                        className="btn"
                        onClick={() => {
                          setQ("");
                          setKind("");
                          setYear("");
                        }}
                      >
                        Hapus filter
                      </button>
                    )}
                  </div>
                )}
              </>
            ))}
        </div>
        {search && (
          <section className="card mt-4">
            <h2>Dokumen paling sering dicari</h2>
            <p>
              Setiap pencarian pengunjung melalui kata kunci atau chatbot yang
              menghasilkan satu dokumen dihitung sekali. Total sejak pencatatan
              dimulai.
            </p>
            {popular.value?.map((x) => (
              <div className="item row between" key={x.pdf}>
                <b>
                  {x.kind} {x.number}/{x.year} · {x.title}
                </b>
                <span>{Number(x.total).toLocaleString("id-ID")} pencarian</span>
                <Pdf id={x.pdf!} label="Lihat dokumen" />
              </div>
            ))}
            {popular.error ||
              (!popular.value?.length && (
                <p>Belum ada pencarian yang mengarah ke satu dokumen.</p>
              ))}
          </section>
        )}
      </div>
      {edit !== undefined && (
        <Edit
          s={s}
          law={law}
          item={edit || undefined}
          regulations={laws.value}
          parents={profiles.value?.filter((p) => p.kind === "Perangkat daerah")}
          close={() => setEdit(undefined)}
          done={(id) => {
            save(id);
            setEdit(undefined);
            setQ("");
            setKind("");
            setYear("");
            bump(version + 1);
          }}
        />
      )}
      {view && (
        <Modal close={() => show(undefined)} title={view.title}>
          <p>{view.kind}</p>
          {view.parent && (
            <p>
              <b>Perangkat daerah induk</b>
              <br />
              <button
                className="btn"
                onClick={() =>
                  show(relations?.find((x) => x.id === view.parent_id))
                }
              >
                {view.parent}
              </button>
            </p>
          )}
          {view.kind === "Perangkat daerah" &&
            relations?.some((x) => x.parent_id === view.id) && (
              <>
                <b>UPTD di bawah perangkat daerah ini</b>
                <div className="row">
                  {relations
                    .filter((x) => x.parent_id === view.id)
                    .map((x) => (
                      <button
                        key={x.id}
                        className="btn"
                        onClick={() => show(x)}
                      >
                        {x.title}
                      </button>
                    ))}
                </div>
              </>
            )}
          <b>Alamat</b>
          <p>{view.address}</p>
          <b>Tugas dan fungsi</b>
          <p>{view.duties || "—"}</p>
          <b>Dasar peraturan</b>
          {view.basis && <p>{view.basis}</p>}
          {view.law_ids?.length ? (
            <div className="profileLaws">
              {laws.error && <p role="status">{laws.error}</p>}
              {laws.value
                ?.filter(
                  (l) => view.law_ids?.includes(l.id) && (manage || l.public),
                )
                .map((l) => (
                  <a
                    key={l.id}
                    href={"/pdf/" + l.pdf}
                    target="_blank"
                    rel="noopener"
                  >
                    {lawLabel(l)}
                    {l.public ? " ↗" : " · Draf internal ↗"}
                  </a>
                ))}
            </div>
          ) : (
            !view.basis && <p>—</p>
          )}
        </Modal>
      )}
    </>
  );
}
