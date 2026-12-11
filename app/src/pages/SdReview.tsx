import { t } from "../lib/i18n";
import { useMemo, useState } from "react";
import { recordReview } from "../lib/db";
import { href } from "../lib/router";
import type { Grade } from "../lib/srs";
import { TopBar } from "../components/Shell";
import { Button, Chip, Spinner } from "../components/ui";
import { useSd } from "../sd/data";
import { Drill } from "../sd/drills";
import { SD_FORMAT_LABEL, sdFormatsFor, sdId, sdOrder, type SdFormat, type SdKind } from "../sd/session";
import type { SdContent } from "../sd/types";

function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">{children}</main>
    </div>
  );
}

const titleOf = (sd: SdContent, kind: SdKind, id: string) => (kind === "concept" ? sd.concepts[id]?.title : sd.cases[id]?.title);

/** One system design review from the daily queue. Saving moves its schedule and returns to Today. */
export function SdReviewPage({ kind, id, format }: { kind: string; id: string; format: string }) {
  const sd = useSd();
  const seed = useMemo(() => Math.floor(Date.now() / 86400000), []);
  if (!sd) return <Shell><p className="flex items-center gap-2 text-sm text-muted"><Spinner /> {t("Loading system design…")}</p></Shell>;
  const k = kind as SdKind;
  const title = (k === "concept" || k === "case") ? titleOf(sd, k, id) : undefined;
  if (!title || !sdFormatsFor(sd, k, id).includes(format as SdFormat)) {
    return <Shell><p>{t("Nothing to review here.")} <a className="underline" href={href.today()}>{t("Back to today")}</a></p></Shell>;
  }
  const done = async (grade: Grade) => {
    await recordReview(sdId(k, id), format, grade);
    location.hash = href.today();
  };
  return (
    <Shell>
      <div className="flex flex-wrap items-center gap-2">
        <Chip tone="accent">{SD_FORMAT_LABEL[format as SdFormat]}</Chip>
        <h1 className="text-lg font-semibold">{title}</h1>
        <Chip>{k === "concept" ? t("concept") : t("case study")}</Chip>
      </div>
      <Drill sd={sd} kind={k} id={id} format={format as SdFormat} seed={seed} onDone={done} />
    </Shell>
  );
}

/** Practice: random drills across every concept and case study. Nothing here moves the review schedule. */
export function SdPracticePage() {
  const sd = useSd();
  return <Shell>{sd ? <Practice sd={sd} /> : <p className="flex items-center gap-2 text-sm text-muted"><Spinner /> {t("Loading system design…")}</p>}</Shell>;
}

function Practice({ sd }: { sd: SdContent }) {
  const pool = useMemo(() => sdOrder(sd).flatMap((x) => sdFormatsFor(sd, x.kind, x.id).map((format) => ({ ...x, format }))), [sd]);
  const [n, setN] = useState(() => Math.floor(Math.random() * 1e6));
  const [score, setScore] = useState({ right: 0, total: 0 });
  const item = pool[n % pool.length];
  const next = (grade: Grade) => {
    setScore({ right: score.right + (grade >= 3 ? 1 : 0), total: score.total + 1 });
    setN(n + 1 + Math.floor(Math.random() * Math.max(1, pool.length - 1)));
  };
  return (
    <>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h1 className="text-xl font-semibold">{t("System design practice")}</h1>
        <span className="text-sm text-muted">{t("{r} / {n} good", { r: score.right, n: score.total })}</span>
      </div>
      <p className="text-sm text-muted">{t("Mixed drills from every concept and case study. Practice doesn't change your review schedule.")}</p>
      <div className="flex flex-wrap items-center gap-2">
        <Chip tone="accent">{SD_FORMAT_LABEL[item.format]}</Chip>
        <a className="font-semibold hover:underline" href={item.kind === "concept" ? href.concept(item.id) : href.caseStudy(item.id)}>{titleOf(sd, item.kind, item.id)}</a>
      </div>
      <Drill key={n} sd={sd} kind={item.kind} id={item.id} format={item.format} seed={n} onDone={next} />
      <Button className="self-start" onClick={() => setN(n + 1)}>{t("Skip")}</Button>
    </>
  );
}
