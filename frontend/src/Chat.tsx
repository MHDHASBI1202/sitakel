import { useState, useRef, useEffect } from "react";
import { MessagesSquare, Send } from "lucide-react";
import { api, type RecordItem } from "./ui";
type Reply = { message: string; engine: string; items: RecordItem[] };
export function Chat({
  csrf,
  open,
  count,
}: {
  csrf: string;
  open: (v: RecordItem) => void;
  count: (id: number) => void;
}) {
  const [turns, setTurns] = useState<{ q: string; answer?: Reply }[]>([]),
    [q, setQ] = useState(""),
    [busy, setBusy] = useState(false);
  const log = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (log.current) log.current.scrollTop = log.current.scrollHeight;
  }, [turns]);
  async function send(text: string) {
    const question = text.trim();
    if (!question || busy) return;
    setBusy(true);
    setQ("");
    setTurns([...turns, { q: question }]);
    const f = new FormData();
    f.set("csrf", csrf);
    f.set("q", question);
    let answer: Reply;
    try {
      answer = await api<Reply>("chat", f);
    } catch (e) {
      answer = {
        engine: "Gagal mengirim",
        message: (e as Error).message,
        items: [],
      };
      setQ(question);
    }
    setTurns([...turns.slice(-19), { q: question, answer }]);
    setBusy(false);
  }
  return (
    <section className="card tanya">
      <div className="row">
        <MessagesSquare />
        <h2>Tanya SITAKEL</h2>
        {turns.length > 0 && (
          <button
            className="btn"
            disabled={busy}
            onClick={() => {
              setTurns([]);
              setQ("");
            }}
          >
            Bersihkan
          </button>
        )}
      </div>
      {!turns.length ? (
        <>
          <p>
            Tanyakan nomor peraturan, alamat kantor, tugas, atau induk UPTD.
            Jawaban mengacu pada katalog publik.
          </p>
          <div className="row">
            {[
              "Daftar Pergub",
              "Di mana alamat Dinas Kehutanan?",
              "Daftar UPTD",
            ].map((x) => (
              <button key={x} className="btn" onClick={() => send(x)}>
                {x}
              </button>
            ))}
          </div>
        </>
      ) : (
        <div ref={log} role="log" aria-label="Percakapan" className="tanya-log">
          {turns.map(({ q, answer: a }, i) => (
            <div key={i}>
              <div className="tanya-q">{q}</div>
              <div className="tanya-a">
                {a ? (
                  <>
                    <small>{a.engine}</small>
                    {a.message}
                    {a.items.map((x) =>
                      x.pdf ? (
                        <a
                          key={x.id}
                          href={"/pdf/" + x.pdf}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={() => count(x.id)}
                        >
                          {x.kind} {x.number}/{x.year} · {x.title} ↗
                        </a>
                      ) : (
                        <button
                          key={x.id}
                          className="btn"
                          onClick={() => open(x)}
                        >
                          Buka profil · {x.title}
                        </button>
                      ),
                    )}
                  </>
                ) : (
                  "Mencari sumber…"
                )}
              </div>
            </div>
          ))}
        </div>
      )}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void send(q);
        }}
      >
        <input
          required
          maxLength={350}
          aria-label="Pertanyaan"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Tulis pertanyaan…"
          disabled={busy}
        />
        <button className="btn primary" disabled={busy || !q.trim()}>
          <Send size={16} /> Kirim
        </button>
      </form>
    </section>
  );
}
