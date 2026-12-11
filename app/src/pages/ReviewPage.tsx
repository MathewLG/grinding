import { t } from "../lib/i18n";
import { getProblem } from "../content";
import { recordReview } from "../lib/db";
import { href } from "../lib/router";
import { FORMAT_LABEL, type Format } from "../lib/session";
import type { Grade } from "../lib/srs";
import { TopBar } from "../components/Shell";
import { ApproachRecall, ComplexityQuiz, Parsons, SpotBug, VisualRecall } from "../components/review/formats";
import { Chip, DifficultyBadge } from "../components/ui";

/** One review in a fast format (SPEC §9.1). Saving moves the problem's schedule and returns to Today. */
export function ReviewPage({ id, format }: { id: string; format: string }) {
  const problem = getProblem(id);
  if (!problem || !(format in FORMAT_LABEL)) {
    return <div><TopBar /><p className="p-6">{t("Nothing to review here.")} <a className="underline" href={href.today()}>{t("Back to today")}</a></p></div>;
  }
  const done = async (grade: Grade) => {
    await recordReview(id, format, grade);
    location.hash = href.today();
  };
  const Body = { approach: ApproachRecall, parsons: Parsons, "spot-bug": SpotBug, complexity: ComplexityQuiz, visual: VisualRecall }[format as Format];
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">
        <div className="flex flex-wrap items-center gap-2">
          <Chip tone="accent">{FORMAT_LABEL[format as Format]}</Chip>
          <h1 className="text-lg font-semibold">{problem.title}</h1>
          <DifficultyBadge d={problem.difficulty} />
        </div>
        {Body ? <Body problem={problem} onDone={done} /> : null}
      </main>
    </div>
  );
}
