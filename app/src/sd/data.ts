import { t } from "../lib/i18n";
import { useEffect, useState } from "react";
import type { SdContent } from "./types";

// The system design content is its own chunk: the coding pages never download it.
let cache: SdContent | null = null;
let pending: Promise<SdContent> | null = null;

export function loadSd(): Promise<SdContent> {
  if (cache) return Promise.resolve(cache);
  pending ??= import("../generated/sd.json").then((m) => (cache = m.default as unknown as SdContent));
  return pending;
}

export function useSd(): SdContent | null {
  const [sd, setSd] = useState<SdContent | null>(cache);
  useEffect(() => { if (!sd) void loadSd().then(setSd); }, [sd]);
  return sd;
}

export const AREA_TITLES: Record<string, string> = {
  basics: t("Basics"), traffic: t("Traffic"), caching: t("Caching"), data: t("Data"), distributed: t("Distributed systems"),
  async: t("Async"), storage: t("Storage & search"), communication: t("Communication"), architecture: t("Architecture"),
  operations: t("Operations"),
};
