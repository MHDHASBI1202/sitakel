import { useState, useRef, useEffect } from "react";
import { MessagesSquare, Send, ArrowUpRight, Sparkles } from "lucide-react";
import { api, type RecordItem } from "./ui";
import { Preview } from "./Experience";
type Reply = { message: string; engine: string; items: RecordItem[] };
export function Chat({
  csrf,
  open,
  onSearch,
}: {
  csrf: string;
  open: (v: RecordItem) => void;
  onSearch: () => void;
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
      onSearch();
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
          <div className="chatWelcome">
            <Sparkles size={26} />
            <h3>Apa yang ingin Anda cari?</h3>
            <p>
              Jawaban mengacu pada peraturan dan profil dalam katalog publik.
            </p>
          </div>
          <div className="row promptChoices">
            {[
              "Daftar Pergub",
              "Di mana alamat Dinas Kehutanan?",
              "Daftar UPTD",
            ].map((x) => (
              <button key={x} className="btn" onClick={() => send(x)}>
                {x}
                <ArrowUpRight size={16} />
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
                        <div className="chatSource" key={x.id}>
                          <Preview id={x.pdf} title={x.title} />
                          <a
                            href={"/pdf/" + x.pdf}
                            target="_blank"
                            rel="noopener noreferrer"
                          >
                            {x.kind} {x.number}/{x.year} · {x.title} ↗
                          </a>
                        </div>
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
                  <span className="typing">
                    Mencari sumber <i />
                    <i />
                    <i />
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
      {turns.length > 0 && !busy && (
        <div className="follow">
          {["Daftar Perda", "Daftar Pergub", "Daftar UPTD"].map((x) => (
            <button key={x} onClick={() => send(x)}>
              {x}
            </button>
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
