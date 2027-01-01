import { useState, useEffect, type ReactNode, type FormEvent } from "react";
import { Preview } from "./Experience";
import * as D from "@radix-ui/react-dialog";
import { X } from "lucide-react";
export type Session = {
  user: null | {
    org: string;
    login: string;
    role: "biro" | "opd";
    manage_accounts?: boolean;
    must_change?: boolean;
    profile_id?: number;
  };
  csrf: string;
  today: string;
};
export type RecordItem = {
  id: number;
  kind: string;
  title: string;
  public: number;
  pdf?: number;
  cid?: number;
  number?: string;
  year?: number;
  parent?: string;
  parent_id?: number;
  address?: string;
  basis?: string;
  law_ids?: number[];
  duties?: string;
};
export type Case = {
  internal: boolean;
  source?: "BIRO" | "OPD";
  subject_name?: string;
  profile_id?: number;
  created_by?: string;
  applicant_profile_id?: number;
  approved?: number;
  id: number;
  org: string;
  title: string;
  kind: string;
  status: string;
  summary: string;
  rev: number;
  step: number;
  flow: string;
  result: number;
  created: string;
};
export type Queue = {
  progress?: { accepted: number; flagged: number; total: number };
  org: string;
  owner: string;
  status: string;
};
export type List = {
  rows: Case[];
  targets: { id: number; title: string; kind: string }[];
  flows: Record<string, Record<string, string[]>>;
};
export async function api<T>(url: string, body?: FormData): Promise<T> {
  let r: Response;
  try {
    r = await fetch(
      "/api/" + url,
      body ? { method: "POST", body } : { cache: "no-store" },
    );
  } catch {
    throw Error(
      "Koneksi terputus. Periksa jaringan dan data terakhir sebelum mencoba lagi.",
    );
  }
  const data = await r
    .json()
    .catch(() => ({ error: "Server tidak merespons dengan benar." }));
  if (!r.ok || data.error) throw Error(data.error || "Permintaan gagal.");
  return data;
}
export function useData<T>(path: string) {
  const [state, set] = useState<{ path: string; value?: T; error?: string }>({
    path: "",
  });
  useEffect(() => {
    let live = true;
    api<T>(path)
      .then((value) => live && set({ path, value }))
      .catch((e) => live && set({ path, error: e.message }));
    return () => {
      live = false;
    };
  }, [path]);
  if (state.path !== path) return { value: undefined, error: "" };
  return state;
}
export function Head({
  title,
  children,
}: {
  title: string;
  children?: ReactNode;
}) {
  return (
    <div className="head">
      <h1>{title}</h1>
      {children}
    </div>
  );
}
export function Badge({ s }: { s: string }) {
  return (
    <span
      className={
        "badge " +
        (/Terbit|Selesai|Lengkap|Terverifikasi|Tercatat/.test(s)
          ? "green"
          : /perbaikan|koreksi|Tidak dilanjutkan/.test(s)
            ? "redbg"
            : /Menunggu|berikutnya/.test(s)
              ? "amber"
              : "blue")
      }
    >
      {s}
    </span>
  );
}
export function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
}) {
  return (
    <D.Root open onOpenChange={(v) => !v && close()}>
      <D.Portal>
        <D.Overlay className="fixed inset-0 z-10 bg-slate-950/45" />
        <D.Content
          aria-describedby={undefined}
          className="modal fixed left-1/2 top-1/2 z-20 -translate-x-1/2 -translate-y-1/2"
        >
          <div className="row between">
            <D.Title>{title}</D.Title>
            <D.Close className="btn" aria-label="Tutup">
              <X size={16} />
            </D.Close>
          </div>
          {children}
        </D.Content>
      </D.Portal>
    </D.Root>
  );
}
export function Form({
  url,
  csrf,
  submit,
  children,
  done,
}: {
  url: string;
  csrf: string;
  submit: string;
  children: ReactNode;
  done: (id: number) => void;
}) {
  const [error, set] = useState(""),
    [busy, wait] = useState(false);
  async function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (busy) return;
    wait(true);
    const data = new FormData(e.currentTarget);
    data.set("csrf", csrf);
    try {
      const r = await api<{ id: number }>(url, data);
      if (url !== "masuk" && url !== "password")
        notify(
          url === "accounts"
            ? "Akun berhasil diperbarui."
            : url === "arsip" || url === "profiles"
              ? data.get("visibility") === "Terbit"
                ? "Tersimpan dan tersedia untuk pengunjung."
                : "Draf tersimpan. Hanya Biro yang dapat melihatnya."
              : "Pengajuan berhasil diperbarui.",
        );
      done(r.id);
    } catch (e) {
      set((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <form onSubmit={save}>
      {children}
      {error && <p role="alert">{error}</p>}
      <button disabled={busy} className="btn primary">
        {busy ? "Menyimpan…" : submit}
      </button>
    </form>
  );
}
export function Field({
  label,
  name,
  type = "text",
  value = "",
  required = true,
  options,
}: {
  label: string;
  name: string;
  type?: string;
  value?: string | number;
  required?: boolean;
  options?: string[];
}) {
  const props = { name, required, defaultValue: value };
  return (
    <label className="field">
      {label}
      {options ? (
        <select {...props}>
          {options.map((o) => (
            <option key={o} value={o}>
              {o || "Pilih status publikasi"}
            </option>
          ))}
        </select>
      ) : type === "textarea" ? (
        <textarea {...props} />
      ) : (
        <input
          type={type}
          {...props}
          autoComplete={
            name === "login"
              ? "username"
              : name === "password"
                ? "current-password"
                : undefined
          }
          accept={type === "file" ? ".pdf" : undefined}
        />
      )}
      {type === "file" && (
        <small className="muted">PDF hingga 10 MB per berkas</small>
      )}
    </label>
  );
}
export function Pdf({ id, label }: { id: number; label: string }) {
  return (
    <>
      <Preview
        id={id}
        title={label}
        caption={
          "Pratinjau " +
          label.replace(/^Buka dan cetak |^Buka |^Periksa /, "").toLowerCase()
        }
      />
      <a
        className="btn link"
        target="_blank"
        rel="noopener"
        href={"/pdf/" + id}
      >
        {label} ↗
      </a>
    </>
  );
}
export const code = (c: Case) =>
  "ORG-" + c.created.slice(0, 4) + "-" + String(c.id).padStart(3, "0");
export const matches = (q: string, ...fields: unknown[]) =>
  q
    .toLowerCase()
    .trim()
    .split(/\s+/)
    .every((w) => fields.join(" ").toLowerCase().includes(w));
export function notify(message: string) {
  window.dispatchEvent(new CustomEvent("sitakel-notice", { detail: message }));
}
export function Notifications() {
  const [message, set] = useState("");
  useEffect(() => {
    let timer: number;
    function show(e: Event) {
      set((e as CustomEvent<string>).detail);
      window.clearTimeout(timer);
      timer = window.setTimeout(() => set(""), 4200);
    }
    window.addEventListener("sitakel-notice", show);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener("sitakel-notice", show);
    };
  }, []);
  return (
    <div role="status" className={"toast " + (message ? "show" : "")}>
      {message}
    </div>
  );
}
export function canLeave() {
  return (
    !document.querySelector('[data-unsaved="true"]') ||
    window.confirm("Perubahan evaluasi belum tersimpan. Tinggalkan halaman?")
  );
}
