import { useState } from "react";
import { api, Badge, notify, type Session, useData } from "./ui";
import { Meter } from "./Experience";
type Score = { score: number; category: string; level: string; stage: number };
const roman = ["", "I", "II", "III", "IV", "V"];
type Results = {
  periods: number[];
  pending_rules?: boolean;
  can_calculate?: boolean;
  version?: string;
  aggregate?: { average: string; total: number; count: number };
  opened: boolean;
  reason?: string;
  progress?: {
    org: string;
    status: string;
    result?: Score & {
      limited: boolean;
      lowest: number[];
      engine?: string;
      decision_id?: number;
      recommendation?: string[];
    };
  }[];
  scores: (Score & { org: string; rank: number })[];
  year: number;
};
export function ResultsPanel({ s }: { s: Session }) {
  const [year, selectYear] = useState(s.today.slice(0, 4));
  const [version, set] = useState(0),
    [busy, wait] = useState(false),
    [error, fail] = useState("");
  const { value: r, error: err } = useData<Results>(
    "results?year=" + year + "&v=" + version,
  );
  if (!r) return <p>{err || "Memuat rekap…"}</p>;
  const biro = s.user?.role === "biro";
  async function change(open: boolean | "calculate") {
    const form = new FormData();
    form.set("csrf", s.csrf);
    form.set("action", open === "calculate" ? "calculate" : open ? "open" : "close");
    wait(true);
    fail("");
    try {
      await api("results?year=" + year, form);
      set(version + 1);
      notify(open === "calculate" ? "Nilai tersimpan. Akses peringkat tetap terpisah." : open ? "Peringkat dibuka untuk OPD." : "Akses peringkat ditutup.");
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <div className="row between">
        <h2>Rekap penilaian · {r.year}</h2>
        <label className="field">
          Periode
          <select
            value={year}
            disabled={busy}
            onChange={(e) => {
              fail("");
              selectYear(e.target.value);
            }}
          >
            {r.periods.map((y) => (
              <option key={y}>{y}</option>
            ))}
          </select>
        </label>
      </div>
      {year !== s.today.slice(0, 4) && (
        <p>
          Arsip pengumuman periode {year}. Akses arsip yang sudah ditutup tidak
          dapat dibuka ulang dari halaman ini.
        </p>
      )}
      {biro && (
        <>
          <div className="ruleBox">
            <div className="eyebrow">
              {r.scores.length
                ? "Hasil terverifikasi"
                : "Pratinjau internal Biro"}
            </div>
            <h3>Kematangan organisasi daerah</h3>
            {r.pending_rules && <p>Perhitungan baru menunggu pengesahan aturan. Hasil yang sudah tersimpan tetap dapat ditinjau.</p>}
            {r.can_calculate && (
              <button className="btn primary" disabled={busy} onClick={() => change("calculate")}>
                Hitung nilai terverifikasi
              </button>
            )}
            {r.aggregate ? (
              <p>
                <strong>{r.aggregate.average.replace(".", ",")} / 55</strong> ·{" "}
                {r.aggregate.total} poin ÷ {r.aggregate.count} OPD terdaftar
              </p>
            ) : (
              <p>
                {r.progress?.filter((p) => p.result).length} dari{" "}
                {r.progress?.length} OPD memiliki hasil. Rata-rata menunggu
                seluruh peserta memiliki nilai.
              </p>
            )}
            <details>
              <summary>Dasar perhitungan</summary>
              <p>
                Setiap variabel menyumbang 1–5 poin. Jumlah 11 variabel
                menentukan kategori skor. Level organisasi mengikuti tingkat
                terendah yang dipenuhi seluruh variabel.
              </p>
              <p>
                Skor bulat 11–19 sangat rendah, 20–28 rendah, 29–37 sedang,
                38–46 tinggi, dan 47–55 sangat tinggi.
              </p>
              <a
                href="https://peraturan.bpk.go.id/Download/284222/Permendagri%20Nomor%2099%20Tahun%202018.pdf#page=20"
                target="_blank"
                rel="noreferrer"
              >
                {r.version} ↗
              </a>
            </details>
          </div>
          {r.progress?.map(({ org, status, result }) => (
            <div key={org} className="item">
              <div className="row between">
                <b>{org}</b>
                <Badge s={status} />
              </div>
              {result ? (
                <>
                  <div className="scorePair">
                    <div>
                      Kategori skor
                      <strong>
                        {result.score}/55 · {result.category}
                      </strong>
                    </div>
                    <div>
                      Level kematangan
                      <strong>
                        {roman[result.stage]} · {result.level}
                      </strong>
                    </div>
                  </div>
                  <Meter value={result.score} total={55} />
                  {result.engine && (
                    <details>
                      <summary>Rincian hasil tersimpan</summary>
                      <p>
                        Keputusan #{result.decision_id} · {result.engine}
                      </p>
                      <p>
                        {result.recommendation?.length
                          ? "Prioritas perbaikan berdasarkan tingkat terendah: " +
                            result.recommendation.join(", ") +
                            "."
                          : "Semua variabel mencapai tingkat V."}
                      </p>
                    </details>
                  )}
                  {result.limited && (
                    <div className="warn">
                      Level tertahan di tingkat {roman[result.stage]}. Periksa
                      variabel {result.lowest.join(", ")}.
                    </div>
                  )}
                </>
              ) : (
                status === "Terverifikasi" && (
                  <p>{r.pending_rules ? "Menunggu pengesahan aturan hitung." : r.can_calculate ? "Menunggu perhitungan." : "Periksa kelengkapan dan versi aturan."}</p>
                )
              )}
            </div>
          ))}
        </>
      )}
      <div className="line" />
      <h3>Pemeringkatan OPD</h3>
      <p>
        {r.opened
          ? "Peringkat sudah dibuka untuk OPD."
          : "Akses peringkat untuk OPD masih tertutup."}
      </p>
      {biro && <p className="muted">{r.reason}</p>}
      {r.scores.map((row) => (
        <div key={row.org} className="item row between">
          <b>
            {row.rank}. {row.org}
          </b>
          <span>
            {row.score}/55 · {row.category} · Level {roman[row.stage]} (
            {row.level})
          </span>
        </div>
      ))}
      {biro && (
        <button
          className="btn primary"
          disabled={
            busy ||
            (!r.opened && (!r.scores.length || year !== s.today.slice(0, 4)))
          }
          onClick={() => change(!r.opened)}
        >
          {r.opened ? "Tutup akses peringkat" : "Buka akses peringkat"}
        </button>
      )}
      {error && <p role="alert">{error}</p>}
    </>
  );
}
