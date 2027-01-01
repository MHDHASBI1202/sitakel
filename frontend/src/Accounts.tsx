import { useState } from "react";
import { Form, Modal, useData, type Session } from "./ui";

type User = {
  login: string;
  role: "biro" | "opd";
  org: string;
  active: boolean;
  manage_accounts: boolean;
  must_change: boolean;
  account_rev: number;
};
type Directory = { rows: User[]; profiles: { id: number; title: string }[] };
type Action = "create" | "reset" | "activate" | "deactivate";
const actions = {
  create: "Tambah akun",
  reset: "Atur ulang sandi",
  activate: "Aktifkan",
  deactivate: "Nonaktifkan",
};

function Passwords({ temporary = false }: { temporary?: boolean }) {
  return (
    <>
      <label className="field">
        {temporary ? "Kata sandi sementara" : "Kata sandi baru"}
        <input
          name="new_password"
          type="password"
          minLength={12}
          maxLength={128}
          autoComplete="new-password"
          required
        />
        <small>Minimal 12 karakter. Hindari spasi di awal dan akhir.</small>
      </label>
      <label className="field">
        Ulangi kata sandi
        <input
          name="confirm_password"
          type="password"
          minLength={12}
          maxLength={128}
          autoComplete="new-password"
          required
        />
      </label>
    </>
  );
}

export function PasswordForm({ s }: { s: Session }) {
  if (s.csrf === "demo") return (
    <Form url="password" csrf={s.csrf} submit="Simulasikan ganti sandi"
      done={() => location.replace(location.pathname)}>
      <p>Demo tanpa sandi asli. Setelah simulasi, pilih kembali akun {s.user?.login} di menu Masuk.</p>
    </Form>
  );
  return (
    <Form
      url="password"
      csrf={s.csrf}
      submit="Ganti kata sandi"
      done={() => {
        location.replace(location.pathname);
      }}
    >
      <p>
        Setelah sandi diganti, masuk kembali dengan kata sandi baru. Semua sesi
        lama akan berakhir.
      </p>
      <label className="field">
        Kata sandi saat ini
        <input
          name="current_password"
          type="password"
          autoComplete="current-password"
          required
        />
      </label>
      <Passwords />
    </Form>
  );
}

function DirectoryPanel({ s }: { s: Session }) {
  const [version, refresh] = useState(0);
  const { value, error } = useData<Directory>("accounts?v=" + version);
  const [q, search] = useState("");
  const [role, setRole] = useState("opd");
  const [task, select] = useState<{ action: Action; user?: User }>();
  if (!value) return <p role="status">{error || "Memuat akun…"}</p>;
  if (task) {
    const { action, user } = task;
    return (
      <>
        <button className="btn" onClick={() => select(undefined)}>
          ← Daftar akun
        </button>
        <h3>
          {actions[action]} {user?.login}
        </h3>
        <Form
          url="accounts"
          csrf={s.csrf}
          submit={actions[action]}
          done={() => {
            select(undefined);
            search("");
            refresh((n) => n + 1);
          }}
        >
          <input type="hidden" name="action" value={action} />
          {user ? (
            <>
              <input type="hidden" name="login" value={user.login} />
              <input type="hidden" name="rev" value={user.account_rev} />
              <p>
                {user.org} ·{" "}
                {action === "activate"
                  ? "Pengguna dapat masuk kembali."
                  : "Sesi aktif pengguna akan berakhir. Riwayat tetap tersimpan."}
              </p>
            </>
          ) : (
            <>
              <label className="field">
                Nama akun
                <input
                  name="login"
                  required
                  minLength={3}
                  maxLength={40}
                  autoComplete="off"
                  placeholder="Contoh: opd.kehutanan"
                />
              </label>
              <label className="field">
                Peran
                <select
                  name="role"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                >
                  <option value="opd">Operator OPD</option>
                  <option value="biro">Staf Biro Organisasi</option>
                </select>
              </label>
              {role === "opd" ? (
                <label className="field">
                  Perangkat daerah
                  <select required name="profile_id" defaultValue="">
                    <option value="">Pilih OPD</option>
                    {value.profiles.map((x) => (
                      <option key={x.id} value={x.id}>
                        {x.title}
                      </option>
                    ))}
                  </select>
                  <small>
                    Hanya OPD tanpa operator aktif. Untuk mengganti operator, nonaktifkan akun lama terlebih dahulu. Tambahkan profil melalui Data
                    kelembagaan jika belum tersedia.
                  </small>
                </label>
              ) : (
                <p>
                  Staf dapat menjalankan fungsi Biro tanpa hak pengelolaan akun.
                </p>
              )}
            </>
          )}
          {(action === "create" || action === "reset") && (
            <>
              {s.csrf === "demo" ? <p>Demo tanpa sandi asli. Pilih akun melalui menu Masuk.</p> : <Passwords temporary />}
              <small>
                Pengguna wajib mengganti sandi sementara saat masuk.
              </small>
            </>
          )}
        </Form>
      </>
    );
  }
  const rows = value.rows.filter((u) =>
    (u.login + " " + u.org + " " + u.role)
      .toLowerCase()
      .includes(q.trim().toLowerCase()),
  );
  return (
    <>
      <div className="row between">
        <input
          className="accountFilter"
          aria-label="Cari akun"
          placeholder="Cari akun atau instansi"
          value={q}
          onChange={(e) => search(e.target.value)}
        />
        <button
          className="btn primary"
          onClick={() => select({ action: "create" })}
        >
          Tambah akun
        </button>
      </div>
      {rows.length === 0 && <p>Akun tidak ditemukan.</p>}
      {rows.map((u) => (
        <section key={u.login} className="accountLine">
          <strong>
            {u.login} ·{" "}
            {u.manage_accounts
              ? "Administrator"
              : u.role === "biro"
                ? "Staf Biro"
                : "Operator OPD"}
          </strong>
          <p>
            {u.org} · {u.active ? "Aktif" : "Nonaktif"}
            {u.must_change ? " · Sandi sementara" : ""}
          </p>
          {!u.manage_accounts && u.login !== s.user?.login && (
            <div className="row">
              <button
                className="btn"
                onClick={() => select({ action: "reset", user: u })}
              >
                Atur ulang sandi
              </button>
              <button
                className="btn"
                onClick={() =>
                  select({
                    action: u.active ? "deactivate" : "activate",
                    user: u,
                  })
                }
              >
                {u.active ? "Nonaktifkan" : "Aktifkan"}
              </button>
            </div>
          )}
        </section>
      ))}
    </>
  );
}

export function Accounts({ s, close }: { s: Session; close: () => void }) {
  const admin = s.user?.manage_accounts;
  const [manage, setManage] = useState(!!admin);
  return (
    <Modal title={"Akun · " + s.user?.login} close={close}>
      {admin && (
        <div className="row">
          <button
            className={"btn " + (manage ? "primary" : "")}
            onClick={() => setManage(true)}
          >
            Kelola akun
          </button>
          <button
            className={"btn " + (!manage ? "primary" : "")}
            onClick={() => setManage(false)}
          >
            Sandi saya
          </button>
        </div>
      )}
      {admin && manage ? <DirectoryPanel s={s} /> : <PasswordForm s={s} />}
    </Modal>
  );
}
