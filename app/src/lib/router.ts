import { useEffect, useState } from "react";

export type Route =
  | { name: "home" }
  | { name: "pattern"; id: string }
  | { name: "problem"; id: string }
  | { name: "settings" };

export function parse(hash: string): Route {
  const parts = hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
  if (parts[0] === "pattern" && parts[1]) return { name: "pattern", id: parts[1] };
  if (parts[0] === "problem" && parts[1]) return { name: "problem", id: parts[1] };
  if (parts[0] === "settings") return { name: "settings" };
  return { name: "home" };
}

export const href = {
  home: () => "#/",
  pattern: (id: string) => `#/pattern/${encodeURIComponent(id)}`,
  problem: (id: string) => `#/problem/${encodeURIComponent(id)}`,
  settings: () => "#/settings",
};

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parse(location.hash));
  useEffect(() => {
    const onChange = () => {
      setRoute(parse(location.hash));
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return route;
}
