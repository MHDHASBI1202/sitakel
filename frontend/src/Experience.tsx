import { useEffect, useState, lazy, Suspense } from "react";
import { Command } from "cmdk";
import { motion, useReducedMotion } from "motion/react";
import {
  Search,
  ArrowUpRight,
  Eye,
  Network,
  CornerDownRight,
  Building2,
  ChevronRight,
} from "lucide-react";
import {
  Modal,
  code,
  useData,
  type List,
  type RecordItem,
  type Session,
} from "./ui";
const Reader = lazy(() => import("./Reader"));
export function Preview({
  id,
  title,
  caption = "Pratinjau",
}: {
  id: number;
  title: string;
  caption?: string;
}) {
  const [open, set] = useState(false);
  return (
    <>
      <button
        type="button"
        className="btn peek"
        title="Pratinjau PDF"
        aria-label={"Pratinjau PDF · " + title}
        onClick={() => {
          set(true);
        }}
      >
        <Eye size={16} />
        {caption}
      </button>
      {open && (
        <Modal title="Pratinjau PDF" close={() => set(false)}>
          <div className="reader">
            <div className="row between">
              <strong>{title}</strong>
              <a
                className="btn link"
                href={"/pdf/" + id}
                target="_blank"
                rel="noopener"
              >
                Buka PDF <ArrowUpRight size={16} />
              </a>
            </div>
            <Suspense fallback={<p>Menyiapkan dokumen…</p>}>
              <Reader id={id} />
            </Suspense>
          </div>
        </Modal>
      )}
    </>
  );
}
export function Meter({ value, total }: { value: number; total: number }) {
  const reduce = useReducedMotion();
  return (
    <div className="flowMeter" aria-hidden>
      <motion.div
        initial={false}
        animate={{ width: (value / total) * 100 + "%" }}
        transition={{ duration: reduce ? 0 : 0.42 }}
      />
    </div>
  );
}
export function Branches({
  items,
  show,
}: {
  items: RecordItem[];
  show: (x: RecordItem) => void;
}) {
  const [key, choose] = useState(0);
  const groups = items
    .filter((x) => x.kind === "Perangkat daerah")
    .map((x) => ({
      x,
      kids: items.filter((k) => k.kind === "UPTD" && k.parent_id === x.id),
    }))
    .filter((g) => g.kids.length);
  if (!groups.length) return null;
  const { x, kids } = groups.find((g) => g.x.id === key) || groups[0];
  return (
    <details className="branches">
      <summary>
        <Network size={17} />
        Struktur perangkat daerah dan UPTD
        <ChevronRight size={16} />
      </summary>
      <label>
        Pilih induk
        <select value={x.id} onChange={(e) => choose(Number(e.target.value))}>
          {groups.map((g) => (
            <option key={g.x.id} value={g.x.id}>
              {g.x.title} ({g.kids.length})
            </option>
          ))}
        </select>
      </label>
      <div className="tree" key={x.id}>
        <button onClick={() => show(x)}>
          <Building2 size={18} />
          {x.title}
        </button>
        <div>
          {kids.map((k) => (
            <button key={k.id} onClick={() => show(k)}>
              <CornerDownRight size={16} />
              {k.title}
            </button>
          ))}
        </div>
      </div>
    </details>
  );
}
function Lookup({
  s,
  nav,
  pick,
}: {
  s: Session;
  nav: readonly (readonly [string, string, unknown])[];
  pick: (key: string, id?: number) => void;
}) {
  const [query, set] = useState("");
  return (
    <Command label="Akses cepat" loop>
      <div className="cmdInput">
        <Search size={18} />
        <Command.Input
          autoFocus
          value={query}
          onValueChange={set}
          placeholder="Cari menu atau data…"
        />
      </div>
      <Command.List>
        <Command.Empty>Belum ada yang cocok.</Command.Empty>
        <Command.Group heading="Menu">
          {nav.map(([k, n]) => (
            <Command.Item key={k} value={n} onSelect={() => pick(k)}>
              {n}
              <ArrowUpRight size={15} />
            </Command.Item>
          ))}
        </Command.Group>
        {s.user && <Cases pick={pick} />}
        {s.user?.role !== "opd" && (
          <>
            <Records
              path="profiles"
              page="profiles"
              label="Direktori"
              pick={pick}
            />
            <Records
              path="arsip"
              page="laws"
              label="Perda & Pergub"
              pick={pick}
            />
          </>
        )}
      </Command.List>
    </Command>
  );
}
type Pick = { pick: (k: string, id: number) => void };
function Cases({ pick }: Pick) {
  const { value } = useData<List>("penataan");
  return (
    <Command.Group heading="Pengajuan">
      {value?.rows.map((c) => (
        <Command.Item
          key={c.id}
          value={code(c) + " " + c.title + " " + c.org}
          onSelect={() => pick("tracking", c.id)}
        >
          {c.title}
          <small>{code(c)}</small>
        </Command.Item>
      ))}
    </Command.Group>
  );
}
function Records({
  path,
  page,
  label,
  pick,
}: Pick & { path: string; page: string; label: string }) {
  const { value } = useData<RecordItem[]>(path);
  return (
    <Command.Group heading={label}>
      {value?.map((x) => (
        <Command.Item
          key={x.id}
          value={[x.kind, x.number, x.year, x.title, x.id].join(" ")}
          onSelect={() => pick(page, x.id)}
        >
          {x.title}
          <small>
            {x.kind} {x.pdf ? x.number + "/" + x.year : ""}
          </small>
        </Command.Item>
      ))}
    </Command.Group>
  );
}
export function Quick(props: Parameters<typeof Lookup>[0]) {
  const [open, set] = useState(false);
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (
        (e.ctrlKey || e.metaKey) &&
        e.key.toLowerCase() === "k" &&
        !document.querySelector("[role=dialog]")
      ) {
        e.preventDefault();
        set(true);
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, []);
  return (
    <>
      <button
        className="quick"
        aria-label="Akses cepat"
        title="Akses cepat (Ctrl + K)"
        onClick={() => set(true)}
      >
        <Search size={17} />
        <kbd>Ctrl K</kbd>
      </button>
      {open && (
        <Modal title="Akses cepat" close={() => set(false)}>
          <Lookup
            {...props}
            pick={(k, id) => {
              set(false);
              props.pick(k, id);
            }}
          />
        </Modal>
      )}
    </>
  );
}
