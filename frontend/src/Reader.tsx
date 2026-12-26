import { useEffect, useRef, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import { ChevronLeft, ChevronRight, ZoomIn, ZoomOut } from "lucide-react";
pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  "pdfjs-dist/build/pdf.worker.min.mjs",
  import.meta.url,
).toString();
export default function Reader({ id }: { id: number }) {
  const [pages, total] = useState(0),
    [page, go] = useState(1),
    [zoom, scale] = useState(1),
    [width, size] = useState(0);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const ob = new ResizeObserver(([entry]) =>
      size(Math.floor(entry.contentRect.width)),
    );
    ob.observe(ref.current!);
    return () => ob.disconnect();
  }, []);
  useEffect(() => {
    ref.current?.scrollTo(0, 0);
  }, [page]);
  return (
    <>
      <div className="tools">
        <button
          aria-label="Halaman sebelumnya"
          disabled={page === 1}
          onClick={() => go(page - 1)}
        >
          <ChevronLeft />
        </button>
        <span aria-live="polite">
          {page} / {pages || "…"}
        </span>
        <button
          aria-label="Halaman berikutnya"
          disabled={page >= pages}
          onClick={() => go(page + 1)}
        >
          <ChevronRight />
        </button>
        <button
          aria-label="Perkecil"
          disabled={zoom <= 0.75}
          onClick={() => scale(zoom - 0.25)}
        >
          <ZoomOut />
        </button>
        {zoom * 100}%
        <button
          aria-label="Perbesar"
          disabled={zoom >= 2}
          onClick={() => scale(zoom + 0.25)}
        >
          <ZoomIn />
        </button>
      </div>
      <div ref={ref} className="paper">
        <Document
          file={"/pdf/" + id}
          loading="Memuat PDF…"
          error="Pratinjau tidak tersedia. Gunakan Buka PDF."
          onLoadSuccess={(doc) => total(doc.numPages)}
        >
          {width > 0 && (
            <Page
              pageNumber={page}
              width={width}
              scale={zoom}
              renderAnnotationLayer={false}
              renderTextLayer={false}
              loading="Memuat halaman…"
            />
          )}
        </Document>
      </div>
    </>
  );
}
