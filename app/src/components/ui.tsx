import { t } from "../lib/i18n";
import type { ButtonHTMLAttributes, ReactNode } from "react";
import type { Difficulty } from "../types";
import type { Status } from "../lib/db";

export function cx(...parts: (string | false | null | undefined)[]) {
  return parts.filter(Boolean).join(" ");
}

const DIFF_STYLE: Record<Difficulty, string> = {
  easy: "text-easy border-easy/40 bg-easy/10",
  medium: "text-medium border-medium/40 bg-medium/10",
  hard: "text-hard border-hard/40 bg-hard/10",
};

export function DifficultyBadge({ d }: { d: Difficulty }) {
  return (
    <span className={cx("inline-flex items-center rounded-md border px-1.5 py-0.5 text-[11px] font-medium capitalize", DIFF_STYLE[d])}>
      {t(d)}
    </span>
  );
}

export function Chip({ children, tone = "default", title }: { children: ReactNode; tone?: "default" | "accent" | "ok" | "bad" | "warn"; title?: string }) {
  const tones = {
    default: "border-line text-muted bg-raised",
    accent: "border-accent/40 text-accent bg-accent/10",
    ok: "border-ok/40 text-ok bg-ok/10",
    bad: "border-bad/40 text-bad bg-bad/10",
    warn: "border-warn/40 text-warn bg-warn/10",
  };
  return (
    <span title={title} className={cx("inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium", tones[tone])}>
      {children}
    </span>
  );
}

type Variant = "primary" | "secondary" | "ghost" | "ok";
export function Button({ variant = "secondary", className, children, ...rest }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant }) {
  const styles: Record<Variant, string> = {
    primary: "bg-accent text-accent-ink hover:bg-sky-300 font-semibold",
    ok: "bg-ok text-[#04130a] hover:brightness-110 font-semibold",
    secondary: "bg-raised text-ink border border-line hover:border-line-strong hover:bg-[#232b39]",
    ghost: "text-muted hover:text-ink hover:bg-raised",
  };
  return (
    <button
      {...rest}
      className={cx(
        "inline-flex items-center justify-center gap-1.5 rounded-lg px-3 py-1.5 text-sm transition-[color,background-color,border-color,transform,filter] duration-150 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50 disabled:active:scale-100",
        styles[variant],
        className,
      )}
    >
      {children}
    </button>
  );
}

export function Tabs<T extends string>({ tabs, value, onChange, className }: {
  tabs: { id: T; label: string; badge?: ReactNode; locked?: boolean }[];
  value: T;
  onChange: (id: T) => void;
  className?: string;
}) {
  return (
    <div role="tablist" className={cx("flex gap-1 overflow-x-auto scrollbar-thin", className)}>
      {tabs.map((t) => (
        <button
          key={t.id}
          role="tab"
          aria-selected={value === t.id}
          onClick={() => onChange(t.id)}
          className={cx(
            "relative shrink-0 rounded-md px-3 py-1.5 text-sm transition-colors duration-150",
            value === t.id ? "bg-raised text-ink" : "text-muted hover:text-ink",
          )}
        >
          <span className="inline-flex items-center gap-1.5">
            {t.locked && <LockIcon />}
            {t.label}
            {t.badge}
          </span>
        </button>
      ))}
    </div>
  );
}

export function LockIcon({ className = "h-3 w-3" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true" fill="currentColor">
      <path d="M4 7V5a4 4 0 1 1 8 0v2h.5A1.5 1.5 0 0 1 14 8.5v5a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 2 13.5v-5A1.5 1.5 0 0 1 3.5 7H4Zm1.5 0h5V5a2.5 2.5 0 0 0-5 0v2Z" />
    </svg>
  );
}

export const STATUS_META: Record<Status, { label: string; color: string; ring: string }> = {
  new: { label: t("Not started"), color: "text-faint", ring: "border-line-strong" },
  attempted: { label: t("Attempted"), color: "text-warn", ring: "border-warn" },
  learned: { label: t("Learned with help: retry unaided"), color: "text-accent", ring: "border-accent" },
  solved: { label: t("Solved"), color: "text-ok", ring: "border-ok" },
  mastered: { label: t("Mastered"), color: "text-ok", ring: "border-ok" },
};

export function StatusDot({ status }: { status: Status }) {
  const m = STATUS_META[status];
  const filled = status === "solved" || status === "mastered";
  return (
    <span role="img" title={m.label} aria-label={m.label} className={cx("inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-full border-2", m.ring, filled && "bg-ok")}>
      {status === "mastered" && <span className="text-[9px] font-bold leading-none text-[#04130a]">★</span>}
      {status === "learned" && <span className="h-1.5 w-1.5 rounded-full bg-accent" />}
      {status === "attempted" && <span className="h-1.5 w-1.5 rounded-full bg-warn" />}
    </span>
  );
}

export function Kbd({ children }: { children: ReactNode }) {
  return <kbd className="rounded border border-line bg-raised px-1.5 py-0.5 font-mono text-[10px] text-muted">{children}</kbd>;
}

export function SectionTitle({ children, hint }: { children: ReactNode; hint?: ReactNode }) {
  return (
    <div className="mb-2 flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-muted">{children}</h3>
      {hint}
    </div>
  );
}

export function Spinner({ className = "h-4 w-4" }: { className?: string }) {
  return (
    <svg className={cx("animate-spin", className)} viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <circle cx="12" cy="12" r="9" stroke="currentColor" strokeOpacity="0.25" strokeWidth="3" />
      <path d="M21 12a9 9 0 0 0-9-9" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}
