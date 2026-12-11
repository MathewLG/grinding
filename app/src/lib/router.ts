import { useEffect, useState } from "react";
import { flushSync } from "react-dom";

export type Route =
  | { name: "home"; track?: "design" }
  | { name: "sd-concept"; id: string }
  | { name: "sd-case"; id: string }
  | { name: "sd-review"; kind: string; id: string; format: string }
  | { name: "sd-practice" }
  | { name: "sd-worksheet"; id: string }
  | { name: "sd-mock"; id: string }
  | { name: "pattern"; id: string }
  | { name: "problem"; id: string }
  | { name: "settings" }
  | { name: "today" }
  | { name: "mock-picker" }
  | { name: "stats" }
  | { name: "mock"; id: string; minutes: number }
  | { name: "review"; id: string; format: string }
  | { name: "drill"; pattern?: string }
  | { name: "inbox" }
  | { name: "mixed" }
  | { name: "cheatsheet" };

export function parse(hash: string): Route {
  const parts = hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
  if (parts[0] === "pattern" && parts[1]) return { name: "pattern", id: parts[1] };
  if (parts[0] === "problem" && parts[1]) return { name: "problem", id: parts[1] };
  if (parts[0] === "settings") return { name: "settings" };
  if (parts[0] === "today") return { name: "today" };
  if (parts[0] === "mock" && parts[1]) return { name: "mock", id: parts[1], minutes: Number(parts[2]) > 0 ? Number(parts[2]) : 45 };
  if (parts[0] === "mock") return { name: "mock-picker" };
  if (parts[0] === "stats") return { name: "stats" };
  if (parts[0] === "review" && parts[1] && parts[2]) return { name: "review", id: parts[1], format: parts[2] };
  if (parts[0] === "drill") return { name: "drill", pattern: parts[1] };
  if (parts[0] === "inbox") return { name: "inbox" };
  if (parts[0] === "mixed") return { name: "mixed" };
  if (parts[0] === "cheatsheet") return { name: "cheatsheet" };
  if (parts[0] === "design" && parts[1] === "concept" && parts[2]) return { name: "sd-concept", id: parts[2] };
  if (parts[0] === "design" && parts[1] === "case" && parts[2]) return { name: "sd-case", id: parts[2] };
  if (parts[0] === "design" && parts[1] === "review" && parts[2] && parts[3] && parts[4]) return { name: "sd-review", kind: parts[2], id: parts[3], format: parts[4] };
  if (parts[0] === "design" && parts[1] === "practice") return { name: "sd-practice" };
  if (parts[0] === "design" && parts[1] === "worksheet" && parts[2]) return { name: "sd-worksheet", id: parts[2] };
  if (parts[0] === "design" && parts[1] === "mock" && parts[2]) return { name: "sd-mock", id: parts[2] };
  if (parts[0] === "design") return { name: "home", track: "design" };
  return { name: "home" };
}

export const href = {
  home: () => "#/",
  pattern: (id: string) => `#/pattern/${encodeURIComponent(id)}`,
  problem: (id: string) => `#/problem/${encodeURIComponent(id)}`,
  settings: () => "#/settings",
  today: () => "#/today",
  review: (id: string, format: string) => `#/review/${encodeURIComponent(id)}/${format}`,
  drill: (pattern?: string) => (pattern ? `#/drill/${encodeURIComponent(pattern)}` : "#/drill"),
  inbox: () => "#/inbox",
  mixed: () => "#/mixed",
  cheatsheet: () => "#/cheatsheet",
  design: () => "#/design",
  concept: (id: string) => `#/design/concept/${encodeURIComponent(id)}`,
  caseStudy: (id: string) => `#/design/case/${encodeURIComponent(id)}`,
  sdReview: (kind: string, id: string, format: string) => `#/design/review/${kind}/${encodeURIComponent(id)}/${format}`,
  sdPractice: () => "#/design/practice",
  worksheet: (id: string) => `#/design/worksheet/${encodeURIComponent(id)}`,
  mock: (id: string) => `#/design/mock/${encodeURIComponent(id)}`,
  codingMockPicker: () => "#/mock",
  stats: () => "#/stats",
  codingMock: (id: string, minutes = 45) => `#/mock/${encodeURIComponent(id)}/${minutes}`,
};

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parse(location.hash));
  useEffect(() => {
    const onChange = () => {
      const swap = () => {
        flushSync(() => setRoute(parse(location.hash)));
        window.scrollTo(0, 0);
      };
      // A short cross-fade between pages where the browser supports it; instant otherwise or with reduced motion.
      const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
      if (!reduce && typeof document.startViewTransition === "function" && document.visibilityState === "visible") {
        document.startViewTransition(swap);
      } else swap();
    };
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return route;
}
