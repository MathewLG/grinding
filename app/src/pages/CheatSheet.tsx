import { useMemo, useState } from "react";
import { db, useAllProgress } from "../lib/db";
import { cheatSheet, download, solutionFiles, zip } from "../lib/exporters";
import { TopBar } from "../components/Shell";
import { Markdown } from "../components/Markdown";
import { Button, Chip } from "../components/ui";

/** Your cheat sheet (key takeaways + templates per pattern), printable, and exports of it and your solutions. */
export function CheatSheetPage() {
  const progress = useAllProgress();
  const [all, setAll] = useState(false);
  const [msg, setMsg] = useState<string>();
  const md = useMemo(() => cheatSheet(progress, all), [progress, all]);
  const empty = !all && !md.includes("\n## ");
  const date = new Date().toISOString().slice(0, 10);

  const exportSolutions = async () => {
    const files = solutionFiles(await db.code.toArray(), progress);
    if (files.length === 1) { setMsg("No saved code yet: write something in a problem first."); return; }
    download(`grinding-solutions-${date}.zip`, zip(files.map((f) => ({ ...f, path: `grinding-solutions/${f.path}` }))) as BlobPart, "application/zip");
    setMsg(`Exported ${files.length - 1} solutions. Unzip the folder and run git init there to keep them in a repo.`);
  };

  return (
    <div className="min-h-full">
      <div className="print:hidden"><TopBar /></div>
      <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">
        <div className="flex flex-col gap-3 print:hidden">
          <h1 className="text-2xl font-semibold">Cheat sheet &amp; exports</h1>
          <p className="text-sm text-muted">
            The pattern templates plus the key points of every problem you've solved, on one page. Print it (or save it as a PDF from the
            print dialog), download it as Markdown, or export your own code as a folder you can keep in Git.
          </p>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={all} onChange={(e) => setAll(e.target.checked)} />
            Include problems I haven't solved yet
          </label>
          <div className="flex flex-wrap gap-2">
            <Button variant="primary" onClick={() => window.print()} disabled={empty}>Print or save as PDF</Button>
            <Button onClick={() => download(`grinding-cheat-sheet-${date}.md`, md, "text/markdown")} disabled={empty}>Download Markdown</Button>
            <Button onClick={() => void exportSolutions()}>Export my solutions (.zip)</Button>
          </div>
          {msg && <div><Chip tone="ok">{msg}</Chip></div>}
        </div>
        {empty
          ? <p className="text-sm text-muted">Nothing here yet: solve a problem and its key points join the sheet, or include unsolved problems above.</p>
          : <article className="cheatsheet rounded-xl border border-line bg-surface p-5 print:border-0 print:p-0"><Markdown text={md} /></article>}
      </main>
    </div>
  );
}
